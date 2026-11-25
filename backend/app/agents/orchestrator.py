"""LangGraph multi-agent orchestrator with parallel execution and model tiering."""
import uuid
import asyncio
import structlog
from functools import lru_cache
from langchain_core.language_models import BaseChatModel
from langchain_core.prompts import ChatPromptTemplate
from langgraph.graph import StateGraph, END
from app.agents.state import ClinicalState
from app.agents.lab_interpreter import lab_interpreter_node
from app.agents.radiology_analyzer import radiology_analyzer_node
from app.agents.allergy_safety import allergy_safety_node
from app.vectorstore.chromadb_client import semantic_search, search_by_category
from app.agents.utils import (
    get_routing_llm, parse_json_response, extract_usage,
    filter_by_relevance, invoke_with_retry,
)
import time
from app.observability.langfuse_client import (
    get_langfuse_handler, log_quality_score, log_agent_cost, flush_langfuse,
    traced_request,
)
from app.observability.telemetry import (
    ExecutionTimeout, emit, execution, mark_degraded, node_attempt, tool_call, traced_node,
)
from app.config import get_settings

logger = structlog.get_logger()


def get_llm() -> BaseChatModel:
    """Factory: returns the analysis LLM from .env AI_PROVIDER / AI_MODEL."""
    s = get_settings()
    if s.ai_provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(
            model=s.ai_model,
            api_key=s.anthropic_api_key,
            max_tokens=s.ai_max_tokens,
            temperature=s.ai_temperature,
        )
    elif s.ai_provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(
            model=s.ai_model,
            api_key=s.openai_api_key,
            max_tokens=s.ai_max_tokens,
            temperature=s.ai_temperature,
        )
    elif s.ai_provider == "bedrock":
        from langchain_aws import ChatBedrockConverse
        return ChatBedrockConverse(
            model=s.ai_model,
            region_name=s.aws_region,
            max_tokens=s.ai_max_tokens,
            temperature=s.ai_temperature,
        )
    raise ValueError(f"Unsupported AI_PROVIDER: {s.ai_provider}. Use 'anthropic', 'openai' or 'bedrock'.")


# ── Node: Query Router (uses cheap routing model) ─────────────────────────────

ROUTER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """Classify the clinical query into exactly ONE category:
- "lab": questions about blood tests, CBC, LFT, KFT, thyroid, lipids, HbA1c, glucose, biomarkers
- "radiology": questions about X-Ray, CT, MRI, ultrasound, imaging, findings
- "allergy": questions about allergies, drug reactions, cross-reactivity, medications to avoid
- "mixed": query spans multiple categories
- "general": general clinical questions, care coordination, patient education

Respond with ONLY the category word, nothing else."""),
    ("human", "Query: {query}"),
])


def _lf_callbacks(state: ClinicalState) -> list:
    """Langfuse callback handler (if enabled) bound to this request's trace."""
    handler = get_langfuse_handler(trace_id=state.get("trace_id", ""))
    return [handler] if handler else []


@traced_node("route_query")
async def route_query_node(state: ClinicalState) -> dict:
    """Uses the lightweight routing model — fast and cheap."""
    llm = get_routing_llm()
    chain = ROUTER_PROMPT | llm
    result = await invoke_with_retry(
        chain, {"query": state["query"]}, agent_name="router",
        callbacks=_lf_callbacks(state),
    )
    query_type = result.content.strip().lower().strip('"\'')
    if query_type not in {"lab", "radiology", "allergy", "mixed", "general"}:
        query_type = "general"
    emit("routing.selected", f"route:{state.get('trace_id', '')}", routing_decision=query_type)
    return {"query_type": query_type}


# ── Node: Context Retriever with relevance filtering ─────────────────────────

CATEGORY_MAP = {
    "lab": ["clinician"],
    "radiology": ["radiology"],
    "allergy": ["allergy"],
    "mixed": ["clinician", "radiology", "allergy"],
    "general": ["clinician", "allergy", "patient_record"],
}


@traced_node("retrieve_context")
async def retrieve_context_node(state: ClinicalState) -> dict:
    query = state["query"]
    query_type = state.get("query_type", "general")
    patient_id = state.get("patient_id")
    categories = CATEGORY_MAP.get(query_type, [])

    all_docs: list[dict] = []

    for cat in categories:
        try:
            with tool_call("chromadb.search_by_category", category=cat) as tc:
                docs = search_by_category(query, category=cat, n_results=3, patient_id=patient_id)
                tc["result_count"] = len(docs)
        except Exception as exc:  # bounded recovery: continue with less context
            logger.error("retrieval_failed", category=cat, error=str(exc)[:200])
            mark_degraded("retrieval")
            continue
        all_docs.extend(docs)

    if not all_docs and patient_id:
        try:
            with tool_call("chromadb.semantic_search", fallback=True) as tc:
                all_docs = semantic_search(query, n_results=5, where={"patient_id": {"$eq": patient_id}})
                tc["result_count"] = len(all_docs)
        except Exception as exc:
            logger.error("retrieval_failed", category="semantic_fallback", error=str(exc)[:200])
            mark_degraded("retrieval")

    # Always include allergy context for safety
    if query_type != "allergy":
        try:
            with tool_call("chromadb.search_by_category", category="allergy", purpose="safety") as tc:
                safety_docs = search_by_category(query, category="allergy", n_results=2, patient_id=patient_id)
                tc["result_count"] = len(safety_docs)
            all_docs.extend(safety_docs)
        except Exception as exc:
            logger.error("retrieval_failed", category="allergy_safety", error=str(exc)[:200])
            mark_degraded("retrieval")

    # Filter by relevance score threshold
    all_docs = filter_by_relevance(all_docs, threshold=0.30)

    # Deduplicate
    seen: set[str] = set()
    context_texts: list[str] = []
    sources: list[str] = []
    for doc in all_docs:
        doc_id = doc["content"][:100]
        if doc_id not in seen:
            seen.add(doc_id)
            context_texts.append(doc["content"])
            meta = doc.get("metadata", {})
            sources.append(meta.get("title", "Clinical Document"))

    return {
        "retrieved_context": context_texts[:6],
        "retrieved_docs": all_docs[:6],
        "sources_used": sources[:6],
    }


# ── Node: Medical NER Extraction (uses cheap routing model) ──────────────────

NER_SYSTEM = """You are a clinical NLP specialist. Extract medical entities from the clinical text.

Return a JSON array of entities:
[
  {{"text": "entity text", "entity_type": "drug|condition|lab_test|allergy|procedure|anatomy", "source_span": "short surrounding phrase"}}
]

Focus on:
- Drugs and medications (entity_type: "drug")
- Medical conditions and diagnoses (entity_type: "condition")
- Laboratory tests and values (entity_type: "lab_test")
- Allergies and intolerances (entity_type: "allergy")
- Procedures and interventions (entity_type: "procedure")

Return [] if no clinical entities found. Return only valid JSON, no prose."""

NER_HUMAN = """Extract medical entities from this clinical text:

Query: {query}

Context excerpt:
{context}"""

_NER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", NER_SYSTEM),
    ("human", NER_HUMAN),
])


@traced_node("ner_extraction")
async def ner_extraction_node(state: ClinicalState) -> dict:
    """Extracts domain-specific medical entities from context using the routing model."""
    llm = get_routing_llm()
    chain = _NER_PROMPT | llm

    context_preview = "\n".join(state.get("retrieved_context", [])[:2])[:1500]

    try:
        result = await invoke_with_retry(
            chain,
            {"query": state["query"], "context": context_preview or "No context available."},
            agent_name="ner_extraction",
            callbacks=_lf_callbacks(state),
        )
        entities = parse_json_response(result.content, [])
        if not isinstance(entities, list):
            entities = []
    except Exception:
        mark_degraded("ner_extraction")
        entities = []

    return {"extracted_entities": entities}


# ── Node: Parallel Clinical Analysis ─────────────────────────────────────────

@traced_node("run_agents_parallel")
async def _run_agent(label: str, coro):
    async with node_attempt(f"agent.{label}"):
        return await coro


async def run_agents_parallel_node(state: ClinicalState) -> dict:
    """
    Parallel agent composition: runs applicable specialist agents concurrently.
    Coordination pattern: parallel fan-out with merged state updates.
    """
    query_type = state.get("query_type", "general")

    run_lab = query_type in ("lab", "mixed", "general")
    run_radiology = query_type in ("radiology", "mixed")

    tasks = []
    labels = []

    if run_lab:
        tasks.append(lab_interpreter_node(state))
        labels.append("lab")

    if run_radiology:
        tasks.append(radiology_analyzer_node(state))
        labels.append("radiology")

    # Allergy always runs for patient safety
    tasks.append(allergy_safety_node(state))
    labels.append("allergy")

    # Each agent gets its own child span; the parent span stays wall-clock so
    # parallel work is not double-counted.
    task_objects = [
        asyncio.create_task(_run_agent(label, t)) for label, t in zip(labels, tasks)
    ]
    results = await asyncio.gather(*task_objects, return_exceptions=True)

    merged: dict = {
        "lab_analysis": None,
        "radiology_analysis": None,
        "allergy_analysis": None,
        "safety_alerts": [],
        "confidence_scores": {},
        "agent_costs": {},
        "requires_human_review": False,
        "extracted_entities": state.get("extracted_entities", []),
    }

    for label, result in zip(labels, results):
        if isinstance(result, Exception):
            logger.error("parallel_agent_failed", agent=label, error=str(result))
            mark_degraded(f"agent.{label}")
            continue
        if label == "lab" and result.get("lab_analysis"):
            merged["lab_analysis"] = result["lab_analysis"]
        if label == "radiology" and result.get("radiology_analysis"):
            merged["radiology_analysis"] = result["radiology_analysis"]
        if label == "allergy" and result.get("allergy_analysis"):
            merged["allergy_analysis"] = result["allergy_analysis"]
            merged["safety_alerts"] = result.get("safety_alerts", [])
            merged["requires_human_review"] = result.get("requires_human_review", False)

        merged["confidence_scores"].update(result.get("confidence_scores", {}))
        merged["agent_costs"].update(result.get("agent_costs", {}))

    return merged


# ── Node: Response Formatter with confidence gates ────────────────────────────

ROLE_INSTRUCTIONS = {
    "patient": "Use simple, non-medical language. Avoid technical jargon. Be reassuring but accurate. Focus on what the patient needs to understand and do.",
    "clinician": "Provide full clinical details including reference ranges, differential diagnoses, evidence-based treatment recommendations, and clinical decision support.",
    "radiologist": "Focus on imaging findings, technical details, differential diagnoses, and imaging-based recommendations. Use radiology terminology.",
    "coordinator": "Summarize care status across all specialists. Highlight action items, follow-up needs, and coordination points between care team members.",
}

FORMAT_SYSTEM = """You are ClinicalIQ, an AI clinical intelligence system.
Synthesize the clinical analysis results into a coherent, role-appropriate response.
Role instructions: {role_instruction}

ALWAYS include any safety alerts prominently at the top if present.
If human review is required, add a clear disclaimer: "⚠️ CLINICAL REVIEW REQUIRED: This response has been flagged for human expert review before clinical action is taken."
Ground all statements in the retrieved clinical context — do not assert facts not supported by the provided data."""

FORMAT_HUMAN = """User Role: {role}
Original Query: {query}

Lab Analysis: {lab_analysis}
Radiology Analysis: {radiology_analysis}
Allergy Analysis: {allergy_analysis}
Safety Alerts: {safety_alerts}
Requires Human Review: {requires_human_review}
Overall Confidence: {overall_confidence:.0%}

Provide a comprehensive, role-appropriate clinical response."""


@traced_node("format_response")
async def format_response_node(state: ClinicalState) -> dict:
    """Synthesizes agent outputs with confidence gating and cost tracking."""
    s = get_settings()
    llm = get_llm()
    prompt = ChatPromptTemplate.from_messages([
        ("system", FORMAT_SYSTEM),
        ("human", FORMAT_HUMAN),
    ])
    chain = prompt | llm

    callbacks = []
    handler = get_langfuse_handler(trace_id=state.get("trace_id", ""))
    if handler:
        callbacks.append(handler)

    role = state["user_role"]
    role_instruction = ROLE_INSTRUCTIONS.get(role, ROLE_INSTRUCTIONS["clinician"])

    # Compute weighted overall confidence
    scores = state.get("confidence_scores", {})
    overall_confidence = (sum(scores.values()) / len(scores)) if scores else 1.0

    requires_human_review = state.get("requires_human_review", False)
    # Confidence gate: also require review if any agent is below threshold
    if overall_confidence < 0.5 and not requires_human_review:
        requires_human_review = True

    try:
        result = await invoke_with_retry(
            chain,
            {
                "role_instruction": role_instruction,
                "role": role,
                "query": state["query"],
                "lab_analysis": str(state.get("lab_analysis") or "Not performed"),
                "radiology_analysis": str(state.get("radiology_analysis") or "Not performed"),
                "allergy_analysis": str(state.get("allergy_analysis") or "Not performed"),
                "safety_alerts": str(state.get("safety_alerts") or []),
                "requires_human_review": requires_human_review,
                "overall_confidence": overall_confidence,
            },
            agent_name="format_response",
            callbacks=callbacks,
        )
        response_text = result.content
        usage = extract_usage(result, s.ai_model)
    except Exception as exc:
        mark_degraded("format_response")
        response_text = f"Response formatting failed: {exc}. Please retry."
        usage = {"model": s.ai_model, "input_tokens": 0, "output_tokens": 0, "total_tokens": 0, "cost_usd": 0.0}

    costs = {**state.get("agent_costs", {}), "format": usage}

    # Log quality score to Langfuse
    log_quality_score(
        trace_id=state.get("trace_id", ""),
        score_name="overall_confidence",
        value=overall_confidence,
        comment=f"Agents scored: {scores}",
    )

    return {
        "response": response_text,
        "overall_confidence": overall_confidence,
        "requires_human_review": requires_human_review,
        "agent_costs": costs,
    }


# ── Build LangGraph ───────────────────────────────────────────────────────────

@lru_cache(maxsize=1)
def build_graph():
    graph = StateGraph(ClinicalState)

    graph.add_node("route_query", route_query_node)
    graph.add_node("retrieve_context", retrieve_context_node)
    graph.add_node("ner_extraction", ner_extraction_node)
    graph.add_node("run_agents_parallel", run_agents_parallel_node)
    graph.add_node("format_response", format_response_node)

    graph.set_entry_point("route_query")
    graph.add_edge("route_query", "retrieve_context")
    # NER and agents both read from retrieved context — run NER then agents
    graph.add_edge("retrieve_context", "ner_extraction")
    graph.add_edge("ner_extraction", "run_agents_parallel")
    graph.add_edge("run_agents_parallel", "format_response")
    graph.add_edge("format_response", END)

    return graph.compile()


async def run_clinical_query(
    query: str,
    user_role: str,
    patient_id: str | None = None,
    thread_id: str | None = None,
) -> dict:
    """Main entry point: runs the clinical query through the LangGraph pipeline."""
    trace_id = str(uuid.uuid4())
    try:
        with traced_request(
            trace_id, "clinical_query", user_role=user_role,
            session_id=thread_id, query=query,
        ) as span:
            result = await _run_clinical_query(query, user_role, patient_id, thread_id, trace_id)
            if span is not None:
                span.update(output={
                    "query_type": result.get("query_type"),
                    "overall_confidence": result.get("overall_confidence"),
                    "requires_human_review": result.get("requires_human_review"),
                })
            return result
    finally:
        # One flush per request, off the event loop, instead of one per Langfuse call.
        await flush_langfuse()


async def _run_clinical_query(
    query: str,
    user_role: str,
    patient_id: str | None,
    thread_id: str | None,
    trace_id: str,
) -> dict:

    initial_state: ClinicalState = {
        "user_role": user_role,
        "query": query,
        "patient_id": patient_id,
        "query_type": "general",
        "retrieved_context": [],
        "retrieved_docs": [],
        "lab_analysis": None,
        "radiology_analysis": None,
        "allergy_analysis": None,
        "safety_alerts": [],
        "sources_used": [],
        "response": "",
        "trace_id": trace_id,
        "error": None,
        "confidence_scores": {},
        "overall_confidence": 1.0,
        "requires_human_review": False,
        "extracted_entities": [],
        "agent_costs": {},
    }

    timeout = get_settings().execution_timeout_seconds
    async with execution(trace_id, thread_id=thread_id) as ex:
        graph = build_graph()
        try:
            final_state = await asyncio.wait_for(graph.ainvoke(initial_state), timeout=timeout)
        except asyncio.TimeoutError:
            raise ExecutionTimeout(f"execution exceeded {timeout}s")

        # Nodes swallow errors and return fallbacks, so a budget stop shows up as a flag.
        if ex.budget_exceeded is not None:
            raise ex.budget_exceeded

        ex.attributes.update(
            query_type=final_state.get("query_type"),
            requires_human_review=final_state.get("requires_human_review", False),
            overall_confidence=final_state.get("overall_confidence", 1.0),
        )

        # Cost attribution to Langfuse lives here (not in the API route) so every
        # caller of the pipeline gets it.
        for agent_name, cost in final_state.get("agent_costs", {}).items():
            log_agent_cost(
                trace_id=trace_id,
                agent_name=agent_name,
                model=cost.get("model", "unknown"),
                input_tokens=cost.get("input_tokens", 0),
                output_tokens=cost.get("output_tokens", 0),
                cost_usd=cost.get("cost_usd", 0.0),
            )
        log_quality_score(
            trace_id=trace_id,
            score_name="execution_duration_ms",
            value=round((time.perf_counter() - ex.started) * 1000, 1),
            comment=f"execution_id={ex.execution_id}",
        )
        log_quality_score(
            trace_id=trace_id,
            score_name="execution_cost_usd",
            value=round(ex.cost_usd, 6),
            comment=f"usage_unknown_calls={ex.usage_unknown_calls}",
        )

        return {
            "response": final_state["response"],
            "query_type": final_state["query_type"],
            "role": final_state["user_role"],
            "lab_analysis": final_state.get("lab_analysis"),
            "radiology_analysis": final_state.get("radiology_analysis"),
            "allergy_analysis": final_state.get("allergy_analysis"),
            "safety_alerts": final_state.get("safety_alerts", []),
            "sources_used": final_state.get("sources_used", []),
            "trace_id": trace_id,
            "execution_id": ex.execution_id,
            "task_id": ex.task_id,
            "thread_id": ex.thread_id,
            "overall_confidence": final_state.get("overall_confidence", 1.0),
            "requires_human_review": final_state.get("requires_human_review", False),
            "extracted_entities": final_state.get("extracted_entities", []),
            "agent_costs": final_state.get("agent_costs", {}),
            "confidence_scores": final_state.get("confidence_scores", {}),
        }
