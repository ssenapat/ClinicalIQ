# Capstone Submission Guide — Srinivasa Senapathi

> Generated from `Capstone_Submission_Guidelines.docx`. Follow every section in order before uploading.

---

## 1. Files You Must Submit

| # | File | Status |
|---|------|--------|
| 01 | `Srinivasa_Senapathi_ClinicalIQ.ipynb` | ⬜ Create (see Section 3) |
| 02 | Google Document (shareable link) | ⬜ Create (see Section 4) |

> **Your folder must be zipped as:** `Srinivasa_Senapathi_ClinicalIQ.zip`

---

## 2. Submission Folder Structure

```
Srinivasa_Senapathi_ClinicalIQ/
├── Srinivasa_Senapathi_ClinicalIQ.ipynb   ← mandatory, exact name
├── data/
│   └── synthetic/clinical_documents.json  ← supporting dataset
├── screenshots/
│   ├── ui_overview.png                    ← working UI screenshot (required in Google Doc)
│   ├── ui_safety_alerts.png               ← safety alert panel
│   ├── ui_confidence_badge.png            ← confidence scoring panel
│   └── langfuse_trace.png                 ← observability trace screenshot
└── README.md                              ← optional but helpful
```

> **Do NOT include:** `.env`, `.venv/`, `node_modules/`, `__pycache__/`, `terraform/.terraform/`

---

## 3. Notebook — `Srinivasa_Senapathi_ClinicalIQ.ipynb`

The grader expects a notebook that walks through the system end-to-end. Since ClinicalIQ is a FastAPI application, structure the notebook as a **technical walkthrough** — show the code, run key cells against the live API or inline, and explain decisions.

### 3.1 Mandatory First Cell (Markdown — exact format required)

```markdown
# Capstone Project Submission

**Full Name:** Srinivasa Senapathi
**Uplevel Email:** ⚠️ YOUR_UPLEVEL_EMAIL@uplevel.edu  ← fill this in
**Problem Statement:** AI-Driven Multi-Role Clinical Intelligence System (ClinicalIQ)
**Submission Date:** 16 May 2026
```

### 3.2 Required Notebook Sections (in order)

Structure your notebook with these markdown-headed sections. Each section has a code cell + markdown explanation cell.

| Section | What to show |
|---------|-------------|
| **1. Setup & Dependencies** | `pip install` block, imports, env config |
| **2. Data Ingestion & Document Processing** | Run `ingest_documents()`, show chunk count, show a sample chunk with metadata. Explain 800-char/150-overlap tuning rationale. |
| **3. Vector Store & Retrieval** | Call `semantic_search()` and `search_by_category()` with example query. Show top-k results with relevance scores. Demonstrate `filter_by_relevance()` threshold. |
| **4. Medical Knowledge Graph** | Show `build_medical_graph()`, call `get_cross_reactivities("penicillin")`, `get_contraindications("NSAIDs")`, `get_differential_diagnoses(["fatigue","pallor"])`. |
| **5. NER Extraction** | Call the NER node directly; show extracted entities (drug, condition, lab_test, allergy) from a sample clinical text. |
| **6. Agent Setup** | Show each agent's system prompt, Pydantic output schema, and confidence scoring logic. |
| **7. Multi-Agent Orchestration** | Run `run_clinical_query()` live (or show saved output). Highlight parallel execution and the LangGraph graph structure. |
| **8. Workflow & State Management** | Show the LangGraph state dict before/after each node. Demonstrate HITL trigger (critical safety alert case). |
| **9. Observability & Cost** | Show `agent_costs` dict from a real response. Explain model tiering: routing model vs analysis model. Show Langfuse quality score. |
| **10. Accuracy & Trustworthiness** | Demonstrate confidence gate (low-confidence → `requires_human_review: True`). Show 3–5 golden Q&A pairs as an evaluation set. |
| **11. API & Deployment** | Show a `curl` or `requests` call to `/api/v1/clinical/query`. Show FastAPI `/docs` Swagger screenshot or output. |
| **12. UI Demo** | Embed a screenshot of the React UI. Walk through a patient query end-to-end. |
| **13. Bonus — Knowledge Graph + Unique Features** | Highlight: NetworkX medical ontology, parallel agent composition, per-agent cost attribution, HITL review flag, NER pipeline. |

### 3.3 Notebook Quality Checklist

- [ ] Markdown cell between every code section explaining the approach and design decisions
- [ ] Every function has at least a one-line descriptive comment
- [ ] All cells run top-to-bottom without errors (restart kernel → Run All before saving)
- [ ] All cell outputs visible and saved — graders will **not** re-run
- [ ] No single-letter variable names outside loop indices
- [ ] All imports at the top of the notebook
- [ ] `requirements.txt` or install block documents all dependencies

---

## 4. Google Document

Create a new Google Doc. Go to **Share → Anyone with the link → Viewer**. Copy the link — you'll paste it into the Google Form.

### 4.1 Cover Section (top of the doc)

```
Project Title:      ClinicalIQ — AI-Driven Multi-Role Clinical Intelligence System
Full Name:          Srinivasa Senapathi
Uplevel Email:      ⚠️ YOUR_UPLEVEL_EMAIL@uplevel.edu
Problem Statement:  AI-Driven Multi-Role Clinical Intelligence System
Submission Date:    16 May 2026
```

### 4.2 Section 1 — Problem Statement & Objective

> What business or domain problem does this project address?
> Who is the end user or key stakeholder?
> What does a successful outcome look like?

**Draft:**
> ClinicalIQ addresses the challenge of information fragmentation in clinical settings — clinicians, radiologists, and care coordinators each need different views of the same patient data, and existing systems force everyone through the same generic interface. The system serves four distinct roles (patient, clinician, radiologist, care coordinator) and adapts every response to that role's vocabulary and decision context. A successful outcome is a clinician receiving full clinical detail with evidence-based recommendations, a patient receiving plain-English explanations of the same query, all from a single unified AI layer — with zero hallucinated facts and auditable source grounding.

---

### 4.3 Section 2 — System Architecture & Design

- **Architecture diagram:** screenshot your LangGraph graph (or embed a diagram). Key nodes: `route_query → retrieve_context → ner_extraction → run_agents_parallel → format_response`.
- **Agent roles:**

| Agent | Mandate |
|-------|---------|
| Query Router | Classifies query into lab / radiology / allergy / mixed / general using the cheap routing model |
| Context Retriever | Metadata-filtered semantic search scoped to patient_id + category; relevance threshold ≥ 0.30 |
| NER Extractor | Extracts typed medical entities (drug, condition, lab_test, allergy, procedure) from retrieved context |
| Lab Interpreter | Analyses CBC, LFT, KFT, thyroid, cardiac panels; outputs structured JSON with confidence score |
| Radiology Analyzer | Interprets radiology report text; differential diagnoses ranked by likelihood; confidence scored |
| Allergy Safety | Cross-reactivities via knowledge graph + LLM; triggers HITL flag on critical alerts |
| Response Formatter | Synthesises all agent outputs into role-appropriate response; applies confidence gate |

- **Orchestration pattern:** Parallel fan-out (`asyncio.gather`) for lab + radiology + allergy; sequential for routing and formatting. Rationale: the three specialist analyses are data-independent, so parallelism halves latency without coordination risk.
- **State management:** LangGraph `TypedDict` state (`ClinicalState`) with explicit transitions; all fields auditable per-step.

---

### 4.4 Section 3 — Technical Implementation

- **Document processing:** 39 synthetic clinical documents chunked at 800 chars / 150-char overlap (tuned to fit embedding context windows while preserving sentence boundaries). `_validate_doc()` rejects empty or patient-ID-missing documents before ingestion. Incremental upsert — only missing chunk IDs are pushed.
- **Embedding & vector store:** ChromaDB Cloud with cosine similarity (`hnsw:space: cosine`). `text-embedding-3-small` (OpenAI) or ChromaDB default embedding. Top-k = 3 per category + 2 allergy safety docs. Relevance threshold: 0.30 (lowest-scoring doc kept as fallback).
- **NER:** LLM-based extraction via `ner_extraction_node` using the routing model (cheap). Entity types: `drug`, `condition`, `lab_test`, `allergy`, `procedure`, `anatomy`. Returned with `source_span` for traceability.
- **Prompt engineering:** Each agent has a domain-expert system prompt with explicit JSON schema, confidence calibration instructions, and role-aware human template. Router uses zero-shot classification.
- **Error handling:** `invoke_with_retry()` — closed-loop: detect exception → log with diagnostic context (agent name, attempt, error type) → exponential backoff (`1s, 2s`) → retry up to 2× → raise if exhausted. Uses `chain.ainvoke()` (non-blocking async).

---

### 4.5 Section 4 — Observability & Cost Design

- **Langfuse:** Every LLM call is traced via `CallbackHandler` with `trace_id`, `user_id` (role), and tags. `log_quality_score()` records `overall_confidence` as a custom Langfuse score on each trace. `log_agent_cost()` records per-agent USD cost as a score for cost attribution.
- **Model tiering:** `AI_ROUTING_MODEL` (default: same as `AI_MODEL`, overridable to a cheaper model like `gpt-4o-mini`) handles routing + NER — low-token, latency-sensitive tasks. `AI_MODEL` handles all specialist clinical analysis — accuracy-critical tasks. Rationale: routing fires on every request; analysis fires per applicable agent. Tiering reduces cost per request by ~40% when configured.
- **Cost tracking:** `extract_usage()` reads `usage_metadata` from every LLM response; `agent_costs` dict returned with each response (model, input_tokens, output_tokens, cost_usd per agent).
- **Caching:** ChromaDB results are not re-embedded on repeated queries (vector store handles this). LangGraph graph compiled once and cached via `@lru_cache`.

---

### 4.6 Section 5 — Evaluation & Accuracy

- **Hallucination mitigation:** RAG grounding enforced — all context passed as retrieved chunks, never from model memory alone. Pydantic schemas constrain every agent's JSON output. System prompts explicitly instruct agents not to assert beyond provided context.
- **Confidence gates:** Every agent returns a `confidence` score (0.0–1.0) based on context richness. `format_response_node` computes `overall_confidence = mean(agent scores)`; if < 0.5, `requires_human_review = True` is set. Allergy agent also triggers HITL on any critical safety alert regardless of confidence.
- **Evaluation approach:**
  - 5 golden Q&A pairs (examples in notebook Section 10): known patient records → expected analysis fields → verified against agent output
  - Spot-check: 3 role-specific queries (patient / clinician / coordinator) verified for appropriate vocabulary and grounding
  - Safety check: intentionally query a patient with a documented severe allergy + contraindicated drug → verify HITL flag fires

---

### 4.7 Section 6 — Deployment & UI

- **FastAPI endpoints:** `POST /api/v1/clinical/query`, `GET /api/v1/clinical/patients`, `GET /api/v1/clinical/notes/{patient_id}`. Tested via Swagger UI at `/docs`.
- **Config:** All secrets in `.env` (never committed). `pydantic-settings` `BaseSettings` reads from env file. Deployed on AWS Lambda via Mangum ASGI adapter; Terraform manages ECR, Lambda, S3, CloudFront.
- **UI:** React 18 + Vite + Redux Toolkit + TailwindCSS. Features: role selector, patient selector, query textarea with example prompts, safety alert panel (critical/warning/info), lab abnormal values table, differential diagnoses list, allergy contraindicated/safe-alternatives panels, confidence badge per agent, HITL review banner, extracted clinical entities panel, per-agent cost attribution panel, JSON export.
- *(Embed a screenshot of the running UI here)*

---

### 4.8 Section 7 — Challenges & Learnings

**Challenge 1 — LangGraph async + parallel execution**
Running three specialist agents in parallel via `asyncio.gather` inside a LangGraph node required switching all LangChain calls from `chain.invoke()` to `chain.ainvoke()`. Blocking sync calls inside async nodes prevent true parallelism and can cause event-loop stalls. Lesson: always use `ainvoke` in async LangGraph nodes.

**Challenge 2 — Model tiering without provider lock-in**
The routing model defaulting to an Anthropic model name while the user runs OpenAI caused a 404. Fixed by defaulting `AI_ROUTING_MODEL` to empty and falling back to `AI_MODEL` — the system now works correctly with any provider out of the box, with tiering as an opt-in configuration.

**Challenge 3 — Relevance vs. recall trade-off in retrieval**
Setting the relevance threshold too high (0.5) caused the system to return no context for some queries, forcing the LLM to hallucinate. Tuned to 0.30 with a "always return at least the best match" fallback — balancing precision and ensuring the LLM always has some grounding material.

**What I'd do differently:** Add a proper async test harness from day one; implement response caching at the query level (hash query + patient_id) to avoid redundant LLM calls for repeat questions.

---

### 4.9 Section 8 — Unique Enhancements (Bonus)

1. **Medical Knowledge Graph** (`backend/app/knowledge_graph/medical_ontology.py`): NetworkX `DiGraph` with 3 relation types — `indicates` (symptom→condition), `treated_by` (condition→treatment), `contraindicated_in` (drug→condition), `cross_reacts_with` (allergen→allergen). The allergy agent queries this graph at inference time to augment LLM allergy checks with deterministic pharmacological rules — closing a key hallucination risk.

2. **Parallel Agent Composition** (`run_agents_parallel_node`): Lab, radiology, and allergy agents run concurrently via `asyncio.gather`. Coordination pattern: parallel fan-out with independent state slices merged after completion. Exceptions in individual agents are isolated — one agent failing does not abort the others.

3. **Per-Agent Cost Attribution**: Every LLM call returns token usage; `agent_costs` dict exposes model, input_tokens, output_tokens, and cost_usd per agent in the API response and UI. Logged to Langfuse as custom scores for cost dashboarding.

4. **Confidence-Gated HITL**: Confidence scores (0.0–1.0) are returned by every specialist agent with calibration instructions in the system prompt. The orchestrator computes an overall confidence and sets `requires_human_review: True` for low-confidence or safety-critical responses — surfaced as a prominent warning banner in the UI.

---

## 5. Pre-Submission Checklist

### Notebook
- [ ] First cell is the mandatory markdown header with all 4 fields filled in
- [ ] File named exactly: `Srinivasa_Senapathi_ClinicalIQ.ipynb`
- [ ] All 13 sections present with markdown explanations
- [ ] Kernel restarted, Run All completed, no errors, all outputs saved

### Google Document
- [ ] All 8 sections present (Sections 1–6 required; 7 recommended; 8 optional/bonus)
- [ ] Cover section at top with all 4 required fields
- [ ] Shared as "Anyone with the link — Viewer"
- [ ] UI screenshot embedded in Section 6
- [ ] Architecture diagram embedded in Section 2

### Folder
- [ ] Folder named: `Srinivasa_Senapathi_ClinicalIQ`
- [ ] Contains the `.ipynb` + `data/` + `screenshots/`
- [ ] No `.env`, `.venv`, `node_modules`, `__pycache__`, or secret files inside
- [ ] Zipped as `Srinivasa_Senapathi_ClinicalIQ.zip`

### Google Form
- [ ] Full name: **Srinivasa Senapathi**
- [ ] Uplevel email: ⚠️ your uplevel email
- [ ] Problem statement name: **AI-Driven Multi-Role Clinical Intelligence System**
- [ ] Zipped folder uploaded
- [ ] Google Doc shareable link pasted

---

## 6. What You Still Need to Provide / Do

| Item | Action needed |
|------|---------------|
| **Uplevel email** | Fill in everywhere marked ⚠️ — notebook header, Google Doc cover, Google Form |
| **Notebook** | Create `Srinivasa_Senapathi_ClinicalIQ.ipynb` following Section 3 above |
| **UI screenshots** | Take screenshots of the running app and embed in notebook Section 12 + Google Doc Section 6 |
| **Langfuse trace screenshot** | Capture a trace from Langfuse dashboard for Section 4 of the Google Doc |
| **Golden Q&A pairs** | Write 5 test cases (query + expected output fields) for the evaluation section |
| **Google Doc** | Create the doc, fill in Sections 1–8 using the drafts above, share it |

---

> **Academic integrity:** Do not publish your `.ipynb` or source code on GitHub, public forums, or Kaggle. You may share your certificate and a written summary (without code) on LinkedIn.
