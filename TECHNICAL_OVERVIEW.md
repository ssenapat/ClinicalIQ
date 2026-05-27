# ClinicalIQ — Technical Overview

## Table of Contents
1. [Technology Stack](#1-technology-stack)
2. [System Architecture](#2-system-architecture)
3. [Repository Structure](#3-repository-structure)
4. [Authentication & Access Control](#4-authentication--access-control)
5. [Multi-Agent Orchestration](#5-multi-agent-orchestration)
6. [Data Flow](#6-data-flow)
7. [Backend Deep Dive](#7-backend-deep-dive)
8. [Frontend Deep Dive](#8-frontend-deep-dive)
9. [Infrastructure & Deployment](#9-infrastructure--deployment)
10. [AI Models & Providers](#10-ai-models--providers)
11. [Observability](#11-observability)
12. [Key Design Decisions](#12-key-design-decisions)
13. [Local Development](#13-local-development)

---

## 1. Technology Stack

### Backend

| Layer | Technology | Version |
|---|---|---|
| API Framework | FastAPI | 0.115.5 |
| ASGI Server | Uvicorn | 0.32.1 |
| Data Validation | Pydantic v2 | 2.10.3 |
| Settings Management | pydantic-settings | 2.6.1 |
| Agent Orchestration | LangGraph | >=0.2.56, <1.0 |
| LLM Abstraction | LangChain | >=0.3.13, <0.4 |
| Anthropic SDK | langchain-anthropic | >=0.3.3, <0.4 |
| OpenAI SDK | langchain-openai | >=0.2.14, <0.3 |
| Vector Database | ChromaDB Cloud | >=0.6.4 |
| Knowledge Graph | NetworkX | 3.4.2 |
| JWT Auth | python-jose[cryptography] | 3.3.0 |
| Password Hashing | bcrypt | 4.x (via chromadb) |
| Observability | Langfuse | 2.57.6 |
| Lambda Adapter | Mangum | 0.19.0 |
| HTTP Client | httpx | 0.27.2 |
| Retry Logic | tenacity | 9.0.0 |
| Structured Logging | structlog | 24.4.0 |
| PDF Parsing | PyPDF2 | 3.0.1 |
| DOCX Parsing | python-docx | 1.1.2 |
| Runtime | Python | 3.12 |

### Frontend

| Layer | Technology | Version |
|---|---|---|
| UI Framework | React | 18.3.1 |
| Build Tool | Vite | 6.0.3 |
| State Management | Redux Toolkit | 2.3.0 |
| HTTP Client | Axios | Latest |
| Markdown Rendering | react-markdown | Latest |
| CSS Framework | TailwindCSS | 3.4.16 |
| PostCSS | postcss + autoprefixer | Latest |
| Linting | ESLint | 9.16.0 |
| Node Runtime | Node | 20 (Alpine) |

### Infrastructure

| Layer | Technology |
|---|---|
| IaC | Terraform ~> 5.0 |
| Compute | AWS Lambda (container image) |
| Container Registry | AWS ECR |
| Frontend Hosting | AWS S3 + CloudFront |
| CDN | AWS CloudFront |
| Networking | Lambda Function URL (no API Gateway) |

---

## 2. System Architecture

### High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        USER BROWSER                             │
│                React 18 + Redux + TailwindCSS                   │
│                        Port 6153                                │
└───────────────────────────┬─────────────────────────────────────┘
                            │ POST /api/v1/auth/login
                            │ POST /api/v1/clinical/query  (+ JWT)
                            │ GET  /api/v1/clinical/patients
                            │ GET/POST /api/v1/clinical/notes
┌───────────────────────────▼─────────────────────────────────────┐
│                      FASTAPI BACKEND                            │
│                       Port 12000                                │
│  ┌──────────────────┐                                           │
│  │  Auth Layer      │  JWT decode → TokenData                   │
│  │  (HTTPBearer)    │  patient_id validation (403 if denied)    │
│  └────────┬─────────┘                                           │
│           │                                                     │
│  ┌────────▼────────────────────────────────────────────────┐   │
│  │              LANGGRAPH MULTI-AGENT SYSTEM               │   │
│  │                                                         │   │
│  │  ┌──────────┐   ┌───────────┐   ┌───────────────────┐  │   │
│  │  │  Route   │──▶│  Retrieve │──▶│  Specialist Agents│  │   │
│  │  │  Query   │   │  Context  │   │  (patient-scoped) │  │   │
│  │  └──────────┘   │ (patient_ │   │ ┌───────────────┐ │  │   │
│  │                 │  scoped)  │   │ │Lab Interpreter│ │  │   │
│  │                 └───────────┘   │ └───────────────┘ │  │   │
│  │                                 │ ┌───────────────┐ │  │   │
│  │                                 │ │Radiology Agent│ │  │   │
│  │                                 │ └───────────────┘ │  │   │
│  │                                 │ ┌───────────────┐ │  │   │
│  │                                 │ │Allergy Safety │ │  │   │
│  │                                 │ └───────────────┘ │  │   │
│  │                                 └────────┬──────────┘  │   │
│  │                                 ┌────────▼──────────┐  │   │
│  │                                 │  Format Response  │  │   │
│  │                                 │  (Role-Tailored)  │  │   │
│  │                                 └───────────────────┘  │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  ┌───────────┐  ┌─────────────────────┐  ┌──────────────────┐  │
│  │  Claude   │  │  ChromaDB Cloud     │  │   NetworkX       │  │
│  │  GPT-4o   │  │  (RAG — category    │  │   Knowledge      │  │
│  │  (LLM)    │  │   + patient_id)     │  │   Graph          │  │
│  └───────────┘  └─────────────────────┘  └──────────────────┘  │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Notes Store  (notes_data.json — Docker volume mount)    │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                            │
                 ┌──────────▼──────────┐
                 │      Langfuse       │
                 │   (Observability)   │
                 │   Trace / Audit     │
                 └─────────────────────┘
```

### Production Deployment (AWS)

```
                   ┌──────────────────────────┐
                   │         Browser          │
                   └────────────┬─────────────┘
                                │ HTTPS
                   ┌────────────▼─────────────┐
                   │       CloudFront          │
                   │  (*.cloudfront.net CDN)   │
                   └─────┬──────────┬──────────┘
                         │          │
              /api/*      │          │  /* (default)
     ┌───────────────────▼┐    ┌────▼──────────────────┐
     │  Lambda Function   │    │     S3 Bucket          │
     │  URL (no APIGW)    │    │  (React SPA assets)    │
     │                    │    │  index.html fallback   │
     │  FastAPI + Mangum  │    └────────────────────────┘
     │  Docker (ECR)      │
     └────────────────────┘
```

---

## 3. Repository Structure

```
clinicaliq/
├── backend/
│   ├── app/
│   │   ├── main.py                  # FastAPI app, CORS, lifespan, router registration
│   │   ├── config.py                # Pydantic Settings (env vars + JWT config)
│   │   ├── auth/
│   │   │   ├── __init__.py
│   │   │   ├── models.py            # TokenData, UserInDB Pydantic models
│   │   │   ├── users_store.py       # 17 in-memory users (bcrypt-hashed), PATIENTS_INFO dict
│   │   │   ├── jwt_handler.py       # create_access_token / decode_access_token
│   │   │   └── dependencies.py      # get_current_user (HTTPBearer), require_patient_access
│   │   ├── agents/
│   │   │   ├── state.py             # ClinicalState TypedDict
│   │   │   ├── orchestrator.py      # LangGraph graph builder + patient-scoped runner
│   │   │   ├── lab_interpreter.py   # Lab analysis agent
│   │   │   ├── radiology_analyzer.py # Radiology analysis agent
│   │   │   └── allergy_safety.py    # Allergy & drug safety agent
│   │   ├── api/routes/
│   │   │   ├── auth.py              # POST /api/v1/auth/login
│   │   │   ├── clinical.py          # POST /clinical/query, GET /clinical/patients
│   │   │   ├── notes.py             # POST /clinical/notes, GET /clinical/notes/{patient_id}
│   │   │   └── health.py            # GET /health
│   │   ├── models/
│   │   │   └── schemas.py           # Pydantic request/response models
│   │   ├── vectorstore/
│   │   │   └── chromadb_client.py   # ChromaDB Cloud wrapper, compound $and filter search
│   │   ├── knowledge_graph/
│   │   │   └── medical_ontology.py  # NetworkX medical knowledge graph
│   │   ├── data/
│   │   │   ├── ingestion.py         # Incremental document loader → ChromaDB
│   │   │   ├── synthetic_generator.py # 66 synthetic clinical documents (10 patients)
│   │   │   ├── notes_store.py       # add_note / get_notes (JSON file persistence)
│   │   │   └── notes_data.json      # Persisted clinical notes (volume-mounted)
│   │   └── observability/
│   │       └── langfuse_client.py   # Tracing & audit logging
│   ├── lambda_handler.py            # Mangum ASGI adapter (AWS Lambda)
│   ├── Dockerfile                   # Production Lambda image
│   ├── Dockerfile.dev               # Local dev image (with reload)
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx                  # Root — auth gate: LoginPage or main app
│   │   ├── main.jsx                 # React DOM entry + Redux Provider
│   │   ├── pages/
│   │   │   └── LoginPage.jsx        # Full-screen login form with role hint buttons
│   │   ├── components/
│   │   │   ├── ClinicalQuery.jsx    # Query input + PatientSelector + result display
│   │   │   ├── PatientSelector.jsx  # Dropdown (clinical roles) or read-only (patient)
│   │   │   ├── ResponseDisplay.jsx  # Rich response panels
│   │   │   ├── SafetyAlerts.jsx     # Alert banners (critical / warning / info)
│   │   │   ├── ClinicalNotes.jsx    # Note list + add-note form
│   │   │   └── layout/Header.jsx    # User info, role badge, Sign Out
│   │   ├── store/
│   │   │   ├── store.js             # Redux store config (auth + clinical slices)
│   │   │   └── slices/
│   │   │       ├── authSlice.js     # Login thunk, logout, localStorage persistence
│   │   │       └── clinicalSlice.js # Query results + history
│   │   └── services/
│   │       └── api.js               # Axios — auth interceptor (Bearer), 401 auto-logout
│   ├── vite.config.js               # Vite dev server + proxy
│   ├── tailwind.config.js           # Custom clinical color palette
│   └── package.json
├── terraform/
│   ├── main.tf                      # Provider + locals
│   ├── lambda.tf                    # Lambda + Function URL
│   ├── s3.tf                        # S3 bucket for SPA
│   ├── ecr.tf                       # ECR repository
│   ├── cloudfront.tf                # CDN + routing behaviors
│   ├── iam.tf                       # IAM roles & policies
│   ├── variables.tf                 # Input variables (sensitive)
│   └── outputs.tf                   # Exported values
├── docker-compose.yml
├── .env.example
├── TEST_CREDENTIALS.md              # 17 user accounts + 6 test scenarios
├── FUNCTIONAL_OVERVIEW.md
├── TECHNICAL_OVERVIEW.md
└── README.md
```

---

## 4. Authentication & Access Control

### Overview

All endpoints (except `/health`) require a valid JWT. The auth flow is:

```
POST /api/v1/auth/login
  Body: { username, password }
  → bcrypt.checkpw(password, user.hashed_password)
  → jwt.encode({ sub, user_id, full_name, role, patient_id,
                 authorized_patient_ids, exp })
  → { access_token, token_type, user }
```

The issued token is stored in `localStorage` and attached to every subsequent request via an Axios request interceptor.

### JWT Payload

```python
{
  "sub": "dr.mitchell",                    # username
  "user_id": "usr-dr-001",
  "full_name": "Dr. Sarah Mitchell",
  "role": "clinician",
  "patient_id": null,                      # set only for patient role
  "authorized_patient_ids": ["PT-1001", "PT-1002", "PT-1003"],
  "exp": 1777900389                        # 8-hour expiry
}
```

### Dependency Chain

```python
# Every protected endpoint uses:
current_user: TokenData = Depends(get_current_user)

# get_current_user extracts and decodes the Bearer token:
def get_current_user(credentials: HTTPAuthorizationCredentials
                     = Depends(HTTPBearer())) -> TokenData:
    return decode_access_token(credentials.credentials)
    # raises HTTP 401 on invalid/expired token

# Patient access guard (called in clinical/notes routes):
def require_patient_access(patient_id: str, user: TokenData) -> None:
    if patient_id not in user.authorized_patient_ids:
        raise HTTPException(status_code=403,
            detail=f"Access denied: not authorised to access records for {patient_id}")
```

### User Store (In-Memory, Module Load)

17 users are seeded at process start with bcrypt-hashed passwords. Passwords are hashed once at module load (four shared hashes re-used per role group):

```python
import bcrypt

_PATIENT_PW = bcrypt.hashpw("Patient@2024".encode(), bcrypt.gensalt()).decode()
_DOCTOR_PW  = bcrypt.hashpw("Doctor@2024".encode(),  bcrypt.gensalt()).decode()
_RADIOL_PW  = bcrypt.hashpw("Radiol@2024".encode(),  bcrypt.gensalt()).decode()
_COORD_PW   = bcrypt.hashpw("Coord@2024".encode(),   bcrypt.gensalt()).decode()
```

**bcrypt note**: `passlib` is intentionally absent from `requirements.txt`. ChromaDB requires `bcrypt>=4.0.1`, which is incompatible with passlib 1.7.4. The `bcrypt` library is called directly using `bcrypt.hashpw` / `bcrypt.checkpw`.

### User Accounts

| Username | Role | Authorised Patients |
|---|---|---|
| patient.james … patient.george | patient | Own record only (PT-1001 … PT-1010) |
| dr.mitchell | clinician | PT-1001, PT-1002, PT-1003 |
| dr.chen | clinician | PT-1004, PT-1005, PT-1006 |
| dr.park | clinician | PT-1007, PT-1008, PT-1009, PT-1010 |
| rad.reed | radiologist | PT-1001, PT-1003, PT-1005, PT-1007, PT-1009 |
| rad.patel | radiologist | PT-1002, PT-1004, PT-1006, PT-1008, PT-1010 |
| coord.chen | coordinator | PT-1001 … PT-1005 |
| coord.davis | coordinator | PT-1006 … PT-1010 |

---

## 5. Multi-Agent Orchestration

### LangGraph State Machine

The core of ClinicalIQ is a **LangGraph StateGraph** — a directed graph where each node is a Python function that reads from and writes to a shared `ClinicalState` TypedDict.

```
                    ┌─────────────────┐
              START │  route_query    │  Classifies query type
                    │  _node          │  lab / radiology / allergy
                    └────────┬────────┘  / mixed / general
                             │
                    ┌────────▼────────┐
                    │  retrieve_      │  Semantic search ChromaDB
                    │  context_node   │  filtered by category AND
                    └────────┬────────┘  patient_id ($and compound)
                             │           + always fetches allergy docs
                    ┌────────▼────────┐
                    │  lab_           │  IF query_type in
                    │  interpreter    │  {lab, mixed, general}
                    │  _node          │
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  radiology_     │  IF query_type in
                    │  analyzer_node  │  {radiology, mixed}
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  allergy_       │  ALWAYS runs
                    │  safety_node    │  (safety-critical)
                    └────────┬────────┘
                             │
                    ┌────────▼────────┐
                    │  format_        │  Synthesizes all analyses
                    │  response_node  │  with role-specific prompts
                    └────────┬────────┘
                             │
                           END
```

### ClinicalState (Shared State)

```python
class ClinicalState(TypedDict):
    user_role: str                    # patient / clinician / radiologist / coordinator
    query: str                        # user's question
    patient_id: str                   # required — validated against JWT before graph runs
    query_type: str                   # routed: lab / radiology / allergy / mixed / general
    retrieved_context: list[str]      # RAG results from ChromaDB (patient-scoped)
    lab_analysis: Optional[dict]      # output from lab_interpreter
    radiology_analysis: Optional[dict]# output from radiology_analyzer
    allergy_analysis: Optional[dict]  # output from allergy_safety
    safety_alerts: list[dict]         # aggregated critical/warning/info alerts
    sources_used: list[str]           # metadata references
    response: str                     # final formatted answer
    trace_id: str                     # Langfuse correlation ID
    error: Optional[str]              # error message if any node fails
```

### Patient-Scoped ChromaDB Search

`retrieve_context_node` passes `patient_id` into every ChromaDB query using a compound `$and` filter:

```python
def search_by_category(query, category, n_results=3, patient_id=None):
    if patient_id:
        where = {"$and": [
            {"category": {"$eq": category}},
            {"patient_id": {"$eq": patient_id}},
        ]}
    else:
        where = {"category": category}
    return semantic_search(query, n_results=n_results, where=where)
```

This guarantees that even if two patients have the same clinical category (e.g., "allergy"), only the target patient's documents are retrieved.

### Conditional Edge Logic

```python
# Lab runs if type is lab, mixed, or general
graph.add_conditional_edges("retrieve_context", route_to_lab,
    {"lab_interpreter": "lab_interpreter", "skip_lab": "radiology_analyzer"})

# Radiology runs if type is radiology or mixed
graph.add_conditional_edges("lab_interpreter", route_to_radiology,
    {"radiology_analyzer": "radiology_analyzer", "skip_radiology": "allergy_safety"})

# Allergy always runs (safety-critical)
graph.add_edge("radiology_analyzer", "allergy_safety")
graph.add_edge("allergy_safety", "format_response")
```

### Agent Descriptions

| Agent Node | Role | Input | Output |
|---|---|---|---|
| `route_query_node` | LLM-based classifier | query text | query_type |
| `retrieve_context_node` | ChromaDB semantic search (patient-scoped) | query + query_type + patient_id | retrieved_context[] |
| `lab_interpreter_node` | CBC/LFT/KFT/thyroid analysis | context + query | lab_analysis dict |
| `radiology_analyzer_node` | X-Ray/CT/MRI/echo interpretation | context + query | radiology_analysis dict |
| `allergy_safety_node` | Allergy + drug safety | context + knowledge graph | allergy_analysis + safety_alerts[] |
| `format_response_node` | Role-tailored synthesis | all analyses + role | final response string |

---

## 6. Data Flow

### Request Lifecycle

```
1. User enters username + password (LoginPage)
   │
   ▼
2. POST /api/v1/auth/login
   → bcrypt.checkpw validates password
   → JWT issued with role + authorized_patient_ids
   → Token stored in localStorage
   │
   ▼
3. User selects patient from authorised dropdown (PatientSelector)
   → GET /api/v1/clinical/patients (Bearer token attached)
   → Returns PatientInfo list filtered to authorized_patient_ids
   │
   ▼
4. User types query → Submit
   → Redux thunk dispatches POST /api/v1/clinical/query
   Body: { query, patient_id }
   Header: Authorization: Bearer <token>
   │
   ▼
5. FastAPI auth dependency decodes JWT → TokenData
   → require_patient_access(request.patient_id, current_user)
   → HTTP 403 if patient_id not in authorized_patient_ids
   │
   ▼
6. orchestrator.run_clinical_query() initialises ClinicalState
   (role from token, patient_id from request)
   │
   ▼
7. LangGraph node: route_query_node
   → LLM classifies: lab | radiology | allergy | mixed | general
   │
   ▼
8. LangGraph node: retrieve_context_node
   → ChromaDB $and filter: category=<type> AND patient_id=<id>
   → Allergy documents for that patient ALWAYS fetched (safety)
   → Returns top 3–5 semantically similar chunks for that patient only
   │
   ▼
9. Conditional: lab_interpreter_node (if lab/mixed/general)
   → LLM analyses lab values with patient context
   → { summary, abnormal_values[], clinical_significance, recommendations[] }
   │
   ▼
10. Conditional: radiology_analyzer_node (if radiology/mixed)
    → LLM interprets radiology report text
    → { findings, impression, differential_diagnoses[], follow_up_recommendations[] }
    │
    ▼
11. Always: allergy_safety_node
    → Extracts drug mentions from query text
    → Looks up cross_reactivities and contraindications in NetworkX graph
    → LLM allergy safety analysis enriched with knowledge graph data
    → allergy_analysis dict + safety_alerts[]
    │
    ▼
12. format_response_node
    → Role-specific system prompt (patient / clinician / radiologist / coordinator)
    → LLM synthesises all analysis outputs into coherent response
    │
    ▼
13. API returns ClinicalQueryResponse:
    { response, query_type, role, patient_id, lab_analysis,
      radiology_analysis, allergy_analysis, safety_alerts[], sources_used[], trace_id }
    │
    ▼
14. Frontend Redux state updated, UI renders:
    → SafetyAlerts (critical first)
    → Main response (ReactMarkdown)
    → Lab panel (abnormal values table)
    → Radiology panel (differential diagnoses list)
    → Allergy panel (contraindications + alternatives)
    → Sources footer
    → ClinicalNotes panel (always shown when patient selected)
```

---

## 7. Backend Deep Dive

### Configuration (`config.py`)

```python
class Settings(BaseSettings):
    # AI Provider
    ai_provider: str = "openai"
    ai_model: str = "gpt-4o"
    anthropic_api_key: str = ""
    openai_api_key: str = ""

    # ChromaDB Cloud
    chroma_api_key: str = ""
    chroma_tenant: str = ""
    chroma_database: str = ""
    chroma_collection_name: str = "clinical_documents"

    # JWT Auth
    jwt_secret: str = "clinicaliq-dev-secret-change-in-production"
    jwt_expire_minutes: int = 480   # 8 hours

    # Server
    app_port: int = 12000
    allowed_origins: str = "http://localhost:6153,http://localhost:3000"

    # Langfuse (optional)
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
```

### LLM Factory

```python
def get_llm():
    s = get_settings()
    if s.ai_provider == "openai":
        return ChatOpenAI(model=s.ai_model, api_key=s.openai_api_key, temperature=0)
    return ChatAnthropic(model=s.ai_model, api_key=s.anthropic_api_key, temperature=0)
```

### Vector Store (`chromadb_client.py`)

- **Remote ChromaDB Cloud** — requires `CHROMA_API_KEY`, `CHROMA_TENANT`, `CHROMA_DATABASE`
- **Embedding function**: `OpenAIEmbeddingFunction` (text-embedding-3-small) when OpenAI key is set; `DefaultEmbeddingFunction` otherwise
- **Collection metadata**: `{"hnsw:space": "cosine"}` — cosine similarity for semantic matching
- **search_by_category()**: compound `$and` filter on `category` + `patient_id` metadata fields
- **Fault tolerance**: If collection init fails (e.g., version mismatch), deletes and recreates the collection

### Synthetic Data (`synthetic_generator.py`)

66 clinical documents across 10 patients (PT-1001 to PT-1010):

| Category | Documents | Notes |
|---|---|---|
| `clinician` | 10 | Per-patient lab results, clinical history |
| `patient_record` | 10 | Patient summaries, medication lists |
| `allergy` | 10 | One per patient — severity from mild to anaphylaxis |
| `radiology` | 8 | Echocardiograms, chest X-rays, ultrasounds, thyroid scans |
| (pre-existing) | 28 | Original demo docs (PT-3001..PT-7007 range) |

All new documents carry `patient_id` metadata (e.g., `"PT-1001"`) enabling the `$and` compound filter.

### Incremental Ingestion (`ingestion.py`)

Ingestion compares expected document IDs against IDs already present in ChromaDB and only upserts the delta — so adding new patient documents to a running system does not trigger a full re-ingest:

```python
existing_result = collection.get(ids=all_expected_ids, include=[])
existing_ids = set(existing_result["ids"])
missing_docs = [doc for doc in docs if doc["id"] not in existing_ids]
if missing_docs:
    collection.upsert(...)
```

### Clinical Notes (`notes_store.py`)

```python
# Storage: backend/app/data/notes_data.json (Docker volume mount)
def add_note(patient_id, author_id, author_name, author_role,
             content, note_type, query_context=None) -> Note:
    note = Note(note_id=str(uuid4()), patient_id=patient_id,
                author_id=author_id, author_name=author_name,
                author_role=author_role, content=content,
                note_type=note_type, query_context=query_context,
                created_at=datetime.now(timezone.utc).isoformat())
    # append to JSON file
    return note

def get_notes(patient_id: str) -> list[Note]:
    # reads JSON file, filters by patient_id, returns sorted desc
```

Notes are append-only — no update or delete operations exist.

### API Endpoints

| Method | Path | Auth | Description |
|---|---|---|---|
| GET | `/health` | None | Health check + model info |
| GET | `/` | None | Root — links to docs |
| POST | `/api/v1/auth/login` | None | Login — returns JWT + user info |
| GET | `/api/v1/clinical/patients` | JWT | List authorised patients for current user |
| POST | `/api/v1/clinical/query` | JWT + patient check | Main query endpoint |
| GET | `/api/v1/clinical/notes/{patient_id}` | JWT + patient check | Get notes for patient |
| POST | `/api/v1/clinical/notes` | JWT + patient check | Add a note for patient |
| GET | `/docs` | None | Swagger UI |
| GET | `/redoc` | None | ReDoc UI |

### Pydantic Models

```
LoginRequest
  ├── username: str
  └── password: str

LoginResponse
  ├── access_token: str
  ├── token_type: str ("bearer")
  └── user: dict { user_id, username, full_name, role, patient_id, authorized_patient_ids }

PatientInfo
  ├── patient_id: str
  ├── patient_name: str
  ├── dob: str
  └── mrn: str

ClinicalQueryRequest
  ├── query: str (5–2000 chars)
  └── patient_id: str (required — validated against JWT)
  # role is NOT in the request — taken from JWT

ClinicalQueryResponse
  ├── response: str
  ├── query_type: str
  ├── role: str
  ├── patient_id: str
  ├── lab_analysis: Optional[LabAnalysis]
  ├── radiology_analysis: Optional[RadiologyAnalysis]
  ├── allergy_analysis: Optional[AllergyAnalysis]
  ├── safety_alerts: list[SafetyAlert]
  ├── sources_used: list[str]
  └── trace_id: str

NoteCreateRequest
  ├── patient_id: str
  ├── content: str (5–5000 chars)
  ├── note_type: str (observation|addendum|follow_up|care_plan|override)
  └── query_context: Optional[str]

Note (response)
  ├── note_id: str (UUID)
  ├── patient_id: str
  ├── author_id: str
  ├── author_name: str
  ├── author_role: str
  ├── content: str
  ├── note_type: str
  ├── query_context: Optional[str]
  └── created_at: str (ISO 8601 UTC)
```

---

## 8. Frontend Deep Dive

### Component Tree

```
App.jsx
├── LoginPage.jsx             (if not authenticated)
│   ├── username/password form
│   ├── role hint quick-fill buttons
│   └── dispatches loginThunk → stores token + user in Redux + localStorage
└── (if authenticated)
    ├── Header.jsx
    │   ├── full_name + username display
    │   ├── role badge with icon
    │   └── Sign Out button (clears token + Redux state)
    └── ClinicalQuery.jsx
        ├── PatientSelector.jsx
        │   ├── patient role: read-only display (patient_id from token)
        │   └── clinical roles: dropdown fetched from GET /clinical/patients
        ├── query textarea
        ├── example query buttons (role-specific)
        ├── Submit button (disabled until patient selected + query non-empty)
        ├── ResponseDisplay.jsx   (on success)
        │   ├── SafetyAlerts.jsx  (critical → warning → info order)
        │   ├── main response (ReactMarkdown)
        │   ├── Lab Panel        (if lab_analysis present)
        │   ├── Radiology Panel  (if radiology_analysis present)
        │   ├── Allergy Panel    (if allergy_analysis present)
        │   └── Sources footer + Export JSON button
        └── ClinicalNotes.jsx     (always shown when patient selected)
            ├── existing notes list (reverse chronological)
            │   ├── author name + role badge
            │   ├── note type badge
            │   ├── timestamp
            │   └── query context (collapsible <details>)
            └── add-note form
                ├── note type selector (5 types)
                └── content textarea + Submit
```

### Redux State Shape

```javascript
{
  auth: {
    isAuthenticated: false,            // hydrated from localStorage on load
    user: null,                        // { user_id, username, full_name, role,
                                       //   patient_id, authorized_patient_ids }
    token: null,                       // JWT string
    loading: false,
    error: null
  },
  clinical: {
    loading: false,
    error: null,
    result: null,                      // ClinicalQueryResponse
    history: []                        // last 20 results
  }
}
```

### Auth Persistence

```javascript
// authSlice.js — initial state hydrated from localStorage
const token = localStorage.getItem('clinicaliq_token')
const user  = JSON.parse(localStorage.getItem('clinicaliq_user') || 'null')

// Axios interceptor adds token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('clinicaliq_token')
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

// Axios interceptor auto-clears on 401
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('clinicaliq_token')
      localStorage.removeItem('clinicaliq_user')
      window.location.reload()
    }
    return Promise.reject(error)
  }
)
```

### Vite Proxy Configuration

```javascript
// vite.config.js
const backendUrl = process.env.VITE_BACKEND_URL || 'http://localhost:12000'
proxy: {
  '/api': { target: backendUrl, changeOrigin: true },
  '/health': { target: backendUrl, changeOrigin: true },
}
```

In Docker Compose, `VITE_BACKEND_URL=http://backend:12000` uses Docker's internal DNS.

### Role-Specific UI

| Role | Badge | Patient Selector | Example Queries |
|---|---|---|---|
| Patient | Blue | Read-only (own ID) | "What do my blood test results mean?" |
| Clinician | Green | Dropdown (assigned team) | "Interpret CBC with differential" |
| Radiologist | Purple | Dropdown (worklist) | "Analyse chest X-ray report findings" |
| Coordinator | Amber | Dropdown (assigned panel) | "Summarise patient's pending actions" |

---

## 9. Infrastructure & Deployment

### AWS Architecture (Terraform)

```
┌─────────────────────────────────────────────────────────────┐
│                        AWS Account                           │
│                                                              │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                    CloudFront                         │   │
│  │  ┌────────────────────┐  ┌──────────────────────┐   │   │
│  │  │  Origin 1: S3      │  │  Origin 2: Lambda URL │   │   │
│  │  │  (/* default)      │  │  (/api/* behavior)    │   │   │
│  │  │  Cache: 1hr-24hr   │  │  No-cache, all methods│   │   │
│  │  └────────────────────┘  └──────────────────────┘   │   │
│  │  SPA fallback: 403/404 → index.html                   │   │
│  └──────────────────────────────────────────────────────┘   │
│                                                              │
│  ┌────────────────────┐  ┌──────────────────────────────┐   │
│  │    S3 Bucket       │  │      Lambda Function          │   │
│  │  clinicaliq-prod-  │  │  clinicaliq-prod-backend      │   │
│  │  frontend-{acct}   │  │  Memory: 1024 MB              │   │
│  │  OAC (no public)   │  │  Timeout: 120s                │   │
│  │  index.html        │  │  Image: ECR repo              │   │
│  │  dist/ assets      │  │  Runtime: Docker (Python 3.12)│   │
│  └────────────────────┘  └──────────────────────────────┘   │
│                                                              │
│  ┌────────────────────┐  ┌──────────────────────────────┐   │
│  │    ECR Repository  │  │      IAM Role                 │   │
│  │  clinicaliq-prod-  │  │  Lambda Execution Role        │   │
│  │  backend           │  │  AWSLambdaBasicExecutionRole  │   │
│  │  Scan on push: ✓   │  │  (CloudWatch logs)            │   │
│  └────────────────────┘  └──────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### CloudFront Routing Behaviors

| Path Pattern | Origin | Cache | Methods |
|---|---|---|---|
| `/api/*` | Lambda URL | No cache | GET, POST, HEAD, OPTIONS |
| `/health` | Lambda URL | 30s min, 60s max | GET, HEAD |
| `/*` (default) | S3 bucket | 1hr min, 24hr max | GET, HEAD |

### Terraform Variables

| Variable | Default | Description |
|---|---|---|
| `aws_region` | us-east-1 | AWS region |
| `project_name` | clinicaliq | Project prefix |
| `environment` | prod | Deployment environment |
| `ai_provider` | openai | LLM provider |
| `ai_model` | gpt-4o | Model ID |
| `lambda_memory` | 1024 | MB |
| `lambda_timeout` | 120 | Seconds |
| `anthropic_api_key` | (sensitive) | API key |
| `openai_api_key` | (sensitive) | API key |
| `chroma_api_key` | (sensitive) | ChromaDB key |
| `langfuse_public_key` | (sensitive) | Langfuse key |
| `jwt_secret` | (sensitive) | JWT signing secret |

---

## 10. AI Models & Providers

### Supported Models

| Provider | Model | Notes |
|---|---|---|
| OpenAI | `gpt-4o` | Current default |
| OpenAI | `gpt-4o-mini` | Faster/cheaper option |
| Anthropic | `claude-sonnet-4-6` | High quality option |
| Anthropic | `claude-haiku-4-5-20251001` | Fast, cost-effective |

### Switching Providers

```bash
# .env
AI_PROVIDER=openai
AI_MODEL=gpt-4o
OPENAI_API_KEY=sk-...

# or
AI_PROVIDER=anthropic
AI_MODEL=claude-sonnet-4-6
ANTHROPIC_API_KEY=sk-ant-...
```

### Embedding Models

| Condition | Model | Provider |
|---|---|---|
| OpenAI key present | `text-embedding-3-small` | OpenAI |
| No OpenAI key | `DefaultEmbeddingFunction` | ChromaDB built-in |

All agents use `temperature=0` for deterministic, reproducible clinical outputs.

---

## 11. Observability

### Langfuse Integration

- Optional (enabled when `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY` are set)
- Each LangGraph node passes a `LangfuseCallbackHandler` to LangChain
- Traces are correlated by `trace_id` (UUID generated per request)
- Every query logs: event type, user role, query preview, model used, timestamp, safety alerts generated

```python
log_clinical_event(
    trace_id=trace_id,
    event_type="clinical_query",
    user_role=role,
    query_preview=query[:100],
    metadata={"query_type": ..., "model": ..., "safety_alerts": ...}
)
```

### Structured Logging

Uses `structlog` for JSON-formatted, machine-readable server logs. Startup log includes model and provider:

```
2026-05-04 05:12:43 [info] startup  model=gpt-4o  provider=openai
```

---

## 12. Key Design Decisions

| Decision | Choice | Rationale |
|---|---|---|
| Agent framework | LangGraph | Deterministic routing vs. LangChain Agents (non-deterministic). State machine maps directly to clinical workflows. |
| Vector database | ChromaDB Cloud | Managed, no self-hosted overhead. Supports compound `$and` metadata filtering. |
| Patient scope in RAG | ChromaDB `$and` filter | Enforces data isolation at the database layer — not just UI. A misconfigured route cannot leak cross-patient data. |
| JWT auth | python-jose | Lightweight; carries role + authorized_patient_ids eliminating per-request DB lookups. |
| bcrypt without passlib | bcrypt directly | chromadb requires bcrypt>=4.0.1; passlib 1.7.4 is incompatible with bcrypt 4.x. Using `bcrypt.hashpw` / `bcrypt.checkpw` directly avoids the conflict. |
| Role from JWT not request | JWT claims only | Prevents role spoofing — a client cannot change their role by modifying the request body. |
| Notes as append-only JSON | File + no deletes | Provides an immutable audit trail without requiring a database. Docker volume mount ensures persistence across container restarts. |
| Incremental ingestion | ID set diff + upsert delta | Allows new patient documents to be added to a running system without re-ingesting existing documents. |
| Knowledge graph | NetworkX in-memory | Lightweight, no external service dependency. Medical rules are static and fit entirely in RAM. |
| Compute | Lambda + Docker | Pay-per-use for sporadic clinical query load. Container image supports all Python 3.12 dependencies. |
| CDN routing | CloudFront behavior rules | No API Gateway needed — Lambda Function URLs with CloudFront behaviors provide same routing at lower cost. |
| Frontend state | Redux Toolkit | Query history, loading/error states, and auth state need cross-component sharing. |
| LLM temperature | 0 | Clinical outputs must be reproducible; no creative variation. |
| Safety first | Allergy node always runs | Skipping safety checks is never acceptable in a clinical context. |
| Role tailoring | Prompt-level, not model-level | Same models, different system prompts per role — cheaper and consistent. |

---

## 13. Local Development

### Prerequisites

- Docker + Docker Compose
- `.env` file with real API keys

### Ports

| Service | URL |
|---|---|
| Frontend | http://localhost:6153 |
| Backend API | http://localhost:12000 |
| Backend Docs | http://localhost:12000/docs |
| Backend Health | http://localhost:12000/health |

### Start

```bash
docker compose up --build
```

### Hot Reload

- **Backend**: uvicorn `--reload` watches `/app` volume mount — Python changes apply instantly
- **Frontend**: Vite HMR — React changes apply instantly via mounted `/app` volume

### Environment Variables (`.env`)

```bash
# AI Provider
AI_PROVIDER=openai
AI_MODEL=gpt-4o
OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...   # optional

# ChromaDB Cloud
CHROMA_API_KEY=...
CHROMA_TENANT=...
CHROMA_DATABASE=...
CHROMA_COLLECTION_NAME=clinical_documents

# JWT Auth
JWT_SECRET=your-production-secret-here   # change from default in production
JWT_EXPIRE_MINUTES=480

# Langfuse (optional)
LANGFUSE_PUBLIC_KEY=...
LANGFUSE_SECRET_KEY=...

# Server
APP_PORT=12000
ALLOWED_ORIGINS=http://localhost:6153,http://localhost:3000
```

### Test Credentials

See `TEST_CREDENTIALS.md` for the full list of 17 user accounts across 4 roles, with passwords, authorised patient lists, and 6 ready-to-run test scenarios covering allergy safety alerts, lab interpretation, radiology analysis, care coordination, patient self-queries, and access-denied cases.

### Quick Smoke Tests

```bash
# Health check
curl http://localhost:12000/health

# Login
curl -X POST http://localhost:12000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"dr.mitchell","password":"Doctor@2024"}'

# Get authorised patients (paste token from above)
curl http://localhost:12000/api/v1/clinical/patients \
  -H "Authorization: Bearer <token>"

# Access denied test (expects 403)
curl -X POST http://localhost:12000/api/v1/clinical/query \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"query":"test","patient_id":"PT-1007"}'
```
