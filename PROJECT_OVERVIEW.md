# ClinicalIQ — Project Overview

**Author:** Srinivasa Senapathi  
**Submission:** PwC Agentic AI Capstone — May 2026  
**Problem Statement:** Healthcare: AI-Driven Multi-Role Clinical Intelligence System

---

## 1. What It Does

ClinicalIQ is an agentic AI system that answers clinical questions by reasoning over a patient's actual medical records. A clinician, radiologist, care coordinator, or patient submits a free-text query; the system retrieves the relevant clinical documents, runs up to three specialist AI agents in parallel, and returns a structured, role-appropriate response — including safety alerts, confidence scoring, and a human-review flag when stakes are high.

---

## 2. Architecture at a Glance

```
User Query
    │
    ▼
┌──────────────────────────────────────────────────────────────┐
│  LangGraph Multi-Agent Pipeline                              │
│                                                              │
│  route_query → retrieve_context → ner_extraction             │
│                                          │                   │
│                               run_agents_parallel            │
│                          ┌────────┬──────┴──────┐           │
│                    lab_interpreter  radiology  allergy_safety│
│                          └────────┴──────┬──────┘           │
│                               format_response                │
└──────────────────────────────────────────┼───────────────────┘
                                           │
                                    API Response
                                   (JSON + safety alerts)
```

**Key architectural choices:**

| Decision | Choice | Reason |
|---|---|---|
| Orchestration | LangGraph DAG | Typed state, conditional routing, auditable execution |
| Parallel execution | `asyncio.create_task()` + `asyncio.gather()` | 3 agents × 2 s = ~2 s total, not 6 s |
| Vector store | ChromaDB Cloud (cosine similarity) | Length-invariant similarity; cloud-hosted for demo portability |
| LLM tiering | Routing/NER: cheap model; Analysis: full model | Routing runs on every request — 10× cost saving |
| Output validation | Pydantic schemas per agent | Prevents unstructured text from propagating downstream |
| Observability | Langfuse spans + per-agent cost logging | End-to-end trace; per-agent USD cost attribution |

---

## 3. Tech Stack

### Backend
| Layer | Technology |
|---|---|
| API framework | FastAPI 0.115 + Uvicorn |
| AI orchestration | LangGraph 0.6, LangChain 0.3 |
| LLM providers | Anthropic (Claude) or OpenAI (GPT) — switchable via `.env` |
| Vector store | ChromaDB Cloud |
| Embeddings | `text-embedding-3-small` (OpenAI) or ChromaDB default |
| Knowledge graph | NetworkX |
| Observability | Langfuse |
| Config | pydantic-settings + `.env` |
| Logging | structlog |
| Auth | JWT via python-jose |
| Serverless adapter | Mangum (AWS Lambda) |

### Frontend
| Layer | Technology |
|---|---|
| Framework | React 18 + Vite |
| State management | Redux Toolkit |
| Styling | Tailwind CSS |
| HTTP | Fetch API via Redux async thunks |

### Infrastructure
| Component | Technology |
|---|---|
| Container | Docker + Docker Compose (local) |
| Cloud | AWS Lambda + API Gateway + CloudFront + S3 + ECR |
| IaC | Terraform |

---

## 4. Repository Structure

```
clinicaliq/
├── Srinivasa_Senapathi_ClinicalIQ.ipynb   # Submission notebook
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   ├── orchestrator.py            # LangGraph DAG + run_clinical_query()
│   │   │   ├── state.py                   # ClinicalState TypedDict
│   │   │   ├── lab_interpreter.py         # Lab specialist agent
│   │   │   ├── radiology_analyzer.py      # Radiology specialist agent
│   │   │   ├── allergy_safety.py          # Allergy + safety agent
│   │   │   └── utils.py                   # LLM factories, retry, cost, NER utils
│   │   ├── api/routes/
│   │   │   ├── clinical.py                # POST /api/v1/clinical/query
│   │   │   ├── auth.py                    # POST /api/v1/auth/login
│   │   │   ├── health.py                  # GET  /health
│   │   │   └── notes.py                   # POST /api/v1/notes
│   │   ├── data/
│   │   │   ├── ingestion.py               # Chunk → validate → upsert pipeline
│   │   │   └── synthetic_generator.py     # Synthetic patient documents
│   │   ├── vectorstore/
│   │   │   └── chromadb_client.py         # semantic_search, search_by_category
│   │   ├── knowledge_graph/
│   │   │   └── medical_ontology.py        # NetworkX graph: symptoms/conditions/drugs
│   │   ├── observability/
│   │   │   └── langfuse_client.py         # Span helpers, cost + quality logging
│   │   ├── models/schemas.py              # Pydantic I/O contracts
│   │   ├── auth/                          # JWT handler + user store
│   │   └── config.py                      # pydantic-settings, LRU-cached
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   └── src/
│       ├── pages/LoginPage.jsx
│       └── components/
│           ├── ClinicalQuery.jsx
│           ├── ResponseDisplay.jsx        # Tabs + ConfidenceBadge + HITLBanner
│           ├── SafetyAlerts.jsx
│           ├── PatientSelector.jsx
│           ├── RoleSelector.jsx
│           └── ClinicalNotes.jsx
├── terraform/                             # AWS deployment IaC
├── docker-compose.yml
├── .env.example
└── PROJECT_OVERVIEW.md
```

---

## 5. LangGraph Pipeline — Node by Node

### `route_query`
Uses the lightweight routing model to classify the query into `lab | radiology | allergy | mixed | general`. This single classification controls which agents run downstream — a pure `lab` query skips the radiology agent entirely.

### `retrieve_context`
Performs category-filtered semantic search against ChromaDB using the query type from the router. Always appends allergy documents regardless of query type (patient-safety invariant). Applies a relevance threshold of 0.30 to filter noise, deduplicates, and caps at 6 chunks.

### `ner_extraction`
Extracts six typed clinical entity classes from the retrieved context using the cheap routing model:

| Entity Type | Examples |
|---|---|
| `drug` | Levothyroxine, Metformin |
| `condition` | Hypothyroidism, CKD |
| `lab_test` | TSH, eGFR, HbA1c |
| `allergy` | Penicillin, Peanut |
| `procedure` | Echocardiogram, Bone marrow biopsy |
| `anatomy` | Left ventricle, Bibasilar region |

Each entity carries a `source_span` for traceability to the original document.

### `run_agents_parallel`
Fans out to applicable specialist agents using `asyncio.create_task()` + `asyncio.gather()`. Each agent:
1. Reads from `ClinicalState`
2. Builds a domain-expert prompt with the retrieved context injected
3. Calls `invoke_with_retry` (exponential backoff, max 2 retries)
4. Returns a Pydantic-validated analysis dict + confidence score + token cost

### `format_response`
Synthesises all agent outputs into a single role-appropriate narrative. Computes weighted mean confidence across agents. Applies a confidence gate: if `overall_confidence < 0.5`, sets `requires_human_review = True`. Logs a quality score to Langfuse.

---

## 6. Three Specialist Agents

### Lab Interpreter
- **Input:** CBC, thyroid, renal, cardiac, metabolic panel text
- **Output schema:** `summary`, `abnormal_values[]`, `clinical_significance`, `recommendations[]`, `confidence`
- **Domain rules:** checks reference ranges for 20+ biomarkers; flags abnormal values explicitly

### Radiology Analyzer
- **Input:** X-ray, CT, MRI, ultrasound report text
- **Output schema:** `findings`, `impression`, `differential_diagnoses[]`, `follow_up_recommendations[]`, `confidence`

### Allergy Safety Agent
- **Input:** allergy records + current query
- **Pre-LLM step:** queries the Medical Knowledge Graph for cross-reactivities and contraindications — deterministic, cannot hallucinate
- **Output schema:** `allergies_detected[]`, `severity_levels{}`, `contraindicated_drugs[]`, `safe_alternatives[]`, `confidence`
- **HITL trigger:** any `severe` / `anaphylaxis` allergy, any contraindicated drug, or confidence < 0.5

---

## 7. Human-in-the-Loop (HITL)

HITL is triggered by clinical risk, not arbitrary thresholds:

| Trigger | Source |
|---|---|
| Allergy severity = `severe` or `anaphylaxis` | Allergy Safety Agent |
| Any contraindicated drug detected | Allergy Safety Agent |
| Allergy agent confidence < 0.5 | Allergy Safety Agent |
| Overall weighted confidence < 0.5 | `format_response` node |

When triggered, the response prepends `⚠️ CLINICAL REVIEW REQUIRED` and the `requires_human_review: true` flag propagates to the API response and frontend banner.

---

## 8. Medical Knowledge Graph (Bonus Feature)

A NetworkX directed graph encodes ~90 nodes and four relation types:

| Relation | Example | Clinical value |
|---|---|---|
| `indicates` | `fatigue → hypothyroidism` | Symptom-to-diagnosis differential |
| `treated_by` | `heart_failure → SGLT2_inhibitor` | Evidence-based treatment lookup |
| `contraindicated_in` | `NSAIDs → CKD` | Drug safety gate |
| `cross_reacts_with` | `penicillin → cephalosporin (1–2%)` | Allergy cross-reactivity with quantified risk |

The graph is injected into the Allergy Safety Agent's prompt as pre-computed facts, grounding its output in a deterministic rule base before any LLM reasoning occurs.

---

## 9. API Endpoints

| Method | Path | Auth | Purpose |
|---|---|---|---|
| `GET` | `/health` | None | Liveness check; returns model, provider, version |
| `POST` | `/api/v1/auth/login` | None | Returns 8-hour JWT with role claim |
| `POST` | `/api/v1/clinical/query` | Bearer JWT | Runs full LangGraph pipeline |
| `GET` | `/api/v1/clinical/patients` | Bearer JWT | Role-filtered patient list |
| `POST` | `/api/v1/notes` | Bearer JWT | Ingest clinical note into ChromaDB |

### Example request
```json
POST /api/v1/clinical/query
Authorization: Bearer <token>

{
  "query": "What do John's TSH and renal results indicate? Any contraindications?",
  "patient_id": "PT-1001"
}
```

### Example response (abbreviated)
```json
{
  "response": "John's TSH of 8.5 with low Free T4 indicates primary hypothyroidism...",
  "query_type": "mixed",
  "overall_confidence": 0.88,
  "requires_human_review": false,
  "lab_analysis": { "summary": "...", "abnormal_values": [...], "confidence": 0.92 },
  "allergy_analysis": { "allergies_detected": ["penicillin"], "contraindicated_drugs": [] },
  "safety_alerts": [],
  "extracted_entities": [{ "text": "TSH", "entity_type": "lab_test", "source_span": "TSH 8.5 uIU/mL" }],
  "agent_costs": { "lab": { "total_tokens": 612, "cost_usd": 0.000061 } },
  "trace_id": "a3f2...91c"
}
```

---

## 10. Role-Based Response Adaptation

The same query returns different depth and vocabulary depending on the caller's role:

| Role | Response style |
|---|---|
| `patient` | Plain English; no jargon; reassuring tone |
| `clinician` | Full clinical detail: reference ranges, differentials, evidence-based recommendations |
| `radiologist` | Imaging-specific terminology; technical findings focus |
| `coordinator` | Cross-specialist action items and follow-up summary |

---

## 11. Observability

Every LLM call emits a Langfuse span. The trace hierarchy per query:

```
Trace: <trace_id>
  ├── Span: router           (routing model)
  ├── Span: ner_extraction   (routing model)
  ├── Span: lab_interpreter  (analysis model)  ┐
  ├── Span: radiology_analyzer                 ├── parallel
  ├── Span: allergy_safety                     ┘
  └── Span: format_response  (analysis model)
```

Each agent also logs `cost_usd_<agent>` as a Langfuse score, enabling per-agent cost breakdown in the Langfuse dashboard.

---

## 12. Configuration

All secrets and tunables live in `.env`. Nothing is hardcoded.

```bash
# Switch AI provider/model without code changes
AI_PROVIDER=anthropic          # or openai
AI_MODEL=claude-haiku-4-5-20251001
AI_ROUTING_MODEL=              # leave blank to reuse AI_MODEL

ANTHROPIC_API_KEY=...
OPENAI_API_KEY=...

CHROMA_API_KEY=...
CHROMA_TENANT=...
CHROMA_DATABASE=health-care-clinical-data

LANGFUSE_SECRET_KEY=...
LANGFUSE_PUBLIC_KEY=...
```

`get_settings()` is `@lru_cache`-decorated — the `.env` is parsed once per process.

---

## 13. Running Locally

### Option A — Docker Compose (recommended)
```bash
cp .env.example .env          # fill in API keys
docker compose up --build
# API: http://localhost:12000
# Frontend: http://localhost:6153
```

### Option B — Native Python
```bash
source .venv/bin/activate
cd backend
uvicorn app.main:app --port 12000 --reload

# In a second terminal
cd frontend
npm install && npm run dev     # http://localhost:6153
```

### Option C — Jupyter Notebook
```bash
source .venv/bin/activate
jupyter lab
# Open Srinivasa_Senapathi_ClinicalIQ.ipynb → Run All Cells
```

---

## 14. Test Credentials

| Username | Password | Role |
|---|---|---|
| `dr_smith` | `clinician123` | clinician |
| `radiologist_jones` | `radiology123` | radiologist |
| `coordinator_lee` | `coordinator123` | coordinator |
| `patient_john` | `patient123` | patient |

---

## 15. Design Decisions Worth Noting

**Why cosine similarity over L2?** Clinical documents vary widely in length (a one-line allergy note vs. a full CBC report). Cosine similarity normalises for document length, giving consistent relevance scores regardless of chunk size.

**Why LangGraph over a simple chain?** LangGraph's typed `ClinicalState` gives compile-time guarantees about state shape, makes the pipeline inspectable as a graph, and enables conditional routing without manual `if/else` branching across the call chain.

**Why `asyncio.create_task()` instead of passing coroutines directly to `gather()`?** In Python 3.12, `contextvars.Context.run()` raises if the context is already entered. Creating explicit `Task` objects gives each parallel agent its own context copy, preventing the re-entry error that occurs when `nest_asyncio` is active.

**Why always retrieve allergy context?** A patient's allergy profile is relevant to almost any clinical decision. Omitting it from a lab query could cause the formatter to recommend a drug the patient is allergic to. The retrieval cost is negligible compared to the safety value.

---

*ClinicalIQ v2.0.0 — Srinivasa Senapathi — PwC Agentic AI Capstone, May 2026*
