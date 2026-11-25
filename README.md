# ClinicalIQ

AI-Driven Multi-Role Clinical Intelligence System powered by LangGraph agents, a local ChromaDB store, and Claude/OpenAI models.

In addition to the features below, this repo showcases how agent performance metrics (success rate, latency, cost and per-step model-call timings) can be generated from a LangGraph application. See [Performance Telemetry](#performance-telemetry).

## Overview

ClinicalIQ adapts clinical responses based on the user's role — Patient, Clinician, Radiologist, or Care Coordinator. It uses a multi-agent LangGraph orchestrator that routes queries to specialized agents (lab interpreter, radiology analyzer, allergy safety checker) and retrieves context from a ChromaDB vector store.

**Tech Stack**

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite, Redux Toolkit, TailwindCSS |
| Backend | FastAPI, LangGraph, LangChain, Python 3.12 |
| AI Providers | Anthropic Claude / OpenAI GPT (switchable) |
| Vector Store | ChromaDB (local, on-disk) |
| Observability | Langfuse |
| AWS Infra | Lambda (container), ECR, S3, CloudFront, Terraform |

---

## Local Development

### Prerequisites

- Python 3.12+
- Node.js 20+
- Docker & Docker Compose (optional, for container-based setup)
- Anthropic API key (or OpenAI API key)
- Langfuse account (optional — app runs without it)

### 1. Clone and configure environment

```bash
git clone <repo-url>
cd clinicaliq
cp .env.example .env
```

Edit `.env` and fill in your credentials:

```env
# Required: choose one provider
AI_PROVIDER=anthropic          # or openai
AI_MODEL=claude-haiku-4-5-20251001

ANTHROPIC_API_KEY=sk-ant-...   # if using Anthropic
OPENAI_API_KEY=sk-...          # if using OpenAI

# ChromaDB (local, on-disk; no account needed)
CHROMA_PERSIST_DIR=data/chroma        # relative paths resolve under backend/
CHROMA_COLLECTION_NAME=clinical_documents

# Langfuse (optional)
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_BASE_URL=https://us.cloud.langfuse.com
```

---

### Option A: Docker Compose (recommended)

Starts both backend and frontend with hot reload.

```bash
docker compose up --build
```

| Service | URL |
|---|---|
| Frontend | http://localhost:6153 |
| Backend API | http://localhost:12000 |
| API Docs (Swagger) | http://localhost:12000/docs |
| Health check | http://localhost:12000/health |

To stop:

```bash
docker compose down
```

---

### Option B: Manual Setup

**Backend**

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Run from project root so .env is found automatically
cd ..
uvicorn backend.app.main:app --host 0.0.0.0 --port 12000 --reload
```

**Frontend** (in a separate terminal)

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:6153 in your browser.

---

### Seed / Ingest Sample Data

The backend auto-ingests documents on startup. To manually trigger ingestion:

```bash
cd backend
python scripts/generate_data.py
```

This generates synthetic clinical documents into `data/synthetic/clinical_documents.json`.

To load the documents into the local ChromaDB store (`backend/data/chroma`):

```bash
cd backend
python -m app.data.ingestion
```

Ingestion is idempotent: chunks already stored are skipped. To rebuild from scratch (for example after adding or removing `OPENAI_API_KEY`, which changes the embedding model), run `python -c "from app.data.ingestion import ingest_documents; ingest_documents(reset=True)"`.

---

### Performance Telemetry

Every request to `/api/v1/clinical/query` writes JSON-line events (executions, model calls, tool calls, cost, latency) to `backend/logs/telemetry.jsonl`. It is on by default. With Docker Compose the `./backend` folder is mounted, so the file appears on your host machine.

#### Quick start: check the metrics of this app

1. Start the app: `docker compose up -d --build`
2. Open http://localhost:6153, sign in and ask 5-10 questions.
3. Read the log the app wrote (one JSON event per line):

   ```bash
   tail -n 3 backend/logs/telemetry.jsonl
   ```

4. Turn the log into metrics:

   ```bash
   cd backend
   python3 scripts/summarize_telemetry.py
   ```

5. Look at the table it prints (success rate, p50/p95 latency, cost, per-step timings). An example is shown below.

#### Add metrics to your own app (simple version)

The idea is three steps: **record** one JSON line per step, **save** it to a file, **read** the file and calculate numbers. No extra service is needed. Here is a tiny, runnable example (Python 3, no packages).

**Step 1. Record and save.** Create `metrics.py`. Put `@tracked("step_name")` above any function you want to measure (an LLM call, a database lookup, a tool call):

```python
import json, time, functools
from pathlib import Path

LOG = Path("logs/metrics.jsonl")
LOG.parent.mkdir(exist_ok=True)

def tracked(step):
    """Decorator: log duration and success/failure of a function call."""
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            start, status = time.perf_counter(), "success"
            try:
                return fn(*args, **kwargs)
            except Exception:
                status = "failed"
                raise
            finally:
                event = {"step": step, "status": status,
                         "duration_ms": round((time.perf_counter() - start) * 1000, 1)}
                with LOG.open("a") as f:
                    f.write(json.dumps(event) + "\n")
        return wrapper
    return deco
```

**Step 2. Use it in your app.** Create `app.py` (replace the fake functions with your real ones):

```python
import random, time
from metrics import tracked

@tracked("retrieve")
def retrieve(q):
    time.sleep(random.uniform(0.01, 0.05))

@tracked("answer")
def answer(q):
    time.sleep(random.uniform(0.05, 0.2))
    if random.random() < 0.1:
        raise RuntimeError("model error")

for i in range(20):
    try:
        retrieve("q"); answer("q")
    except RuntimeError:
        pass
```

Run it with `python3 app.py`. This creates `logs/metrics.jsonl` with one line per call, for example:

```json
{"step": "answer", "status": "success", "duration_ms": 124.1}
```

**Step 3. Read the log and show the metrics.** Create `summarize.py`:

```python
import json, statistics
from collections import defaultdict
from pathlib import Path

events = [json.loads(l) for l in Path("logs/metrics.jsonl").read_text().splitlines() if l]
by_step = defaultdict(list)
for e in events:
    by_step[e["step"]].append(e)

def pct(values, p):
    values = sorted(values)
    return values[min(len(values) - 1, int(len(values) * p / 100))]

print(f"{'step':<12}{'calls':>6}{'success':>9}{'p50 ms':>9}{'p95 ms':>9}")
for step, evs in by_step.items():
    ms = [e["duration_ms"] for e in evs]
    ok = sum(e["status"] == "success" for e in evs) / len(evs)
    print(f"{step:<12}{len(evs):>6}{ok:>9.0%}{pct(ms, 50):>9.1f}{pct(ms, 95):>9.1f}")
```

Run `python3 summarize.py`. Example output:

```text
step         calls  success   p50 ms   p95 ms
retrieve        20     100%     39.1     55.1
answer          20      95%    124.1    196.0
```

Numbers will differ each run. **Next steps for a real app:**

- For LLM calls, also log `input_tokens` and `output_tokens` (from the response metadata) and multiply by your model's price to get cost per call.
- Add a `request_id` to every event so you can group all steps of one request and compute end-to-end latency and success rate per request.
- Run `summarize.py` before and after a change to see if latency, cost or failures moved.
- This repo's `backend/app/observability/telemetry.py` and `backend/scripts/summarize_telemetry.py` are the full version of the same idea (see "How the metrics are implemented" below).

#### How to generate the metrics on your local machine

1. **Start the app** (see [Local Development](#local-development)). If you use AWS Bedrock, run `./scripts/aws-creds.sh` first so the backend has credentials.

   ```bash
   docker compose up -d --build
   ```

2. **(Optional) Start from a clean baseline.** Move the old log aside; the app recreates it on the next request.

   ```bash
   mv backend/logs/telemetry.jsonl backend/logs/old.jsonl
   ```

3. **Send some queries.** Open http://localhost:6153, sign in (see `TEST_CREDENTIALS.md`) and run a handful of questions, ideally a mix of lab, allergy and radiology ones. Each query appends events to `backend/logs/telemetry.jsonl`.

4. **Run the summary script** from `backend/`. It reads the file only (no network, no extra packages):

   ```bash
   cd backend
   python3 scripts/summarize_telemetry.py                 # default file
   python3 scripts/summarize_telemetry.py path/to/file    # another file
   ```

5. **Read the output.** Compare runs by saving the output before and after a change.

#### Example output

Running the script after 26 executions on a local machine printed:

```text
executions        : 26
success rate      : 73.1%
degraded runs     : 5
timeouts / budget : 0 / 0
latency ms p50/p95: 11235.1 / 17411.0
cost per run mean : $0.0089   total: $0.1691
tool failures: none
```

| Metric | Value |
|---|---|
| Executions | 26 |
| Success rate | 73.1% |
| Degraded runs | 5 |
| Timeouts / budget breaches | 0 / 0 |
| End-to-end latency p50 / p95 | 11,235 ms / 17,411 ms |
| Cost per run (mean) | $0.0089 |
| Total cost | $0.1691 |
| Tool failures | none |

Model-call latency by step:

| Step | Calls | p50 (ms) | p95 (ms) |
|---|---|---|---|
| `agent.allergy` | 19 | 4,841.9 | 5,392.8 |
| `agent.lab` | 8 | 4,257.3 | 5,031.3 |
| `agent.radiology` | 1 | 3,865.3 | 3,865.3 |
| `format_response` | 19 | 3,071.1 | 3,915.2 |
| `ner_extraction` | 19 | 1,348.4 | 1,518.2 |
| `route_query` | 19 | 642.5 | 1,421.9 |

Your numbers will differ with the model, region, query mix and prompt size. "Degraded" means a run finished with a fallback (for example an agent failed and the app returned a partial answer).

#### How the metrics are implemented

The code lives in `backend/app/observability/telemetry.py`. To add the same to another LangGraph app:

1. **Wrap each request in an execution context.** Create an `execution` with a unique `execution_id`, `thread_id` and `trace_id`. Emit `execution.started`, then `execution.completed` or `execution.failed`, with status and total duration.
2. **Wrap every graph node** with a `traced_node` decorator that emits `node.attempt.started` and `node.attempt.completed` or `node.attempt.failed`, with `duration_ms`, so each step is timed.
3. **Record every model call** (`model_call.completed` / `model_call.failed`) with the agent name, model id, input and output tokens and latency. Take token counts from the LLM response metadata.
4. **Record every tool call** (retrieval, search) the same way (`tool_call.completed`) so tool failures and slow lookups show up.
5. **Estimate cost per call** from a versioned price table (`PRICE_TABLE_VERSION`) keyed by model id. Normalise Bedrock ids (region prefix and version suffix) before lookup. Unknown models use a conservative fallback and are flagged as `price_known: false`.
6. **Mark degraded runs.** When a node swallows an error and returns a fallback, call `mark_degraded(...)` so the run is counted as degraded rather than a clean success.
7. **Enforce guards.** `ExecutionTimeout` (`EXECUTION_TIMEOUT_SECONDS`) and `BudgetExceeded` (`MAX_COST_PER_REQUEST_USD`, `MAX_COST_PER_DAY_USD`) stop runaway runs and are counted in the summary.
8. **Write events as JSON lines** to `TELEMETRY_LOG_FILE` (stdout on AWS Lambda, which goes to CloudWatch). Each event carries `schema_version`, `timestamp`, `environment`, `task_id` and `thread_id`.
9. **Summarise offline.** `scripts/summarize_telemetry.py` groups events by `execution_id` and computes success rate, p50/p95 latency, cost and per-step model-call latency. No services needed.
10. **(Optional) Send traces to Langfuse.** Set `LANGFUSE_PUBLIC_KEY` and `LANGFUSE_SECRET_KEY`; the app attaches a Langfuse callback handler to each agent so every LLM call appears as a nested span under one trace per request, with PHI masked.
11. **Make it repeatable.** The `evals` suite (below) runs fixed cases with faked retrieval and scores the captured telemetry, so you can compare metrics before and after a change.

Related settings (in `.env`): `TELEMETRY_ENABLED` (default `true`) and `TELEMETRY_LOG_FILE` (default `logs/telemetry.jsonl`, relative to `backend/`).

#### Repeatable benchmark (evals)

The eval suite runs fixed cases through the agent pipeline and scores them. Retrieval is faked, but model calls are real, so it needs working credentials and costs money (capped by `--max-total-cost`, default $1.00).

```bash
cd backend
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest tests -q                         # offline checks, free
.venv/bin/python -m evals.runner                            # all cases once
.venv/bin/python -m evals.runner --case lab-001 --repeat 5  # variability
.venv/bin/python -m evals.runner --out evals/reports/baseline.json
```

If you use Bedrock, run `./scripts/aws-creds.sh` first. See `backend/evals/README.md` and `docs/TELEMETRY.md` for details.

---

### API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/v1/clinical/query` | Submit a clinical query |

**Example query:**

```bash
curl -X POST http://localhost:12000/api/v1/clinical/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What do elevated troponin levels indicate?",
    "role": "clinician",
    "patient_id": "P001"
  }'
```

Supported roles: `patient`, `clinician`, `radiologist`, `coordinator`

---

## AWS Deployment

The infrastructure is fully managed by Terraform. The architecture is:

- **Backend**: Docker container image → ECR → Lambda (Function URL)
- **Frontend**: Vite build → S3 → CloudFront
- **CloudFront**: routes `/api/*` to Lambda, everything else to S3

### Prerequisites

- AWS CLI configured (`aws configure`)
- Terraform >= 1.6 installed
- Docker installed (for building the Lambda image)

---

### Step 1: Deploy Infrastructure with Terraform

```bash
cd terraform
terraform init
```

Create a `terraform.tfvars` file (do not commit this file):

```hcl
anthropic_api_key      = "sk-ant-..."
openai_api_key         = ""                          # leave empty if unused
langfuse_secret_key    = "sk-lf-..."
langfuse_public_key    = "pk-lf-..."
aws_region             = "us-east-1"
```

Apply the infrastructure:

```bash
terraform apply -var-file="terraform.tfvars"
```

Note the outputs — you will need them in the next steps:

```
cloudfront_url      = "https://xxxx.cloudfront.net"
ecr_repository_url  = "123456789.dkr.ecr.us-east-1.amazonaws.com/clinicaliq-prod-backend"
s3_bucket_name      = "clinicaliq-prod-frontend-123456789"
lambda_function_url = "https://xxxx.lambda-url.us-east-1.on.aws/"
```

---

### Step 2: Build and Push the Backend Docker Image

```bash
export AWS_REGION=us-east-1
export ECR_URL=<ecr_repository_url from terraform output>

# Authenticate Docker with ECR
aws ecr get-login-password --region $AWS_REGION | \
  docker login --username AWS --password-stdin $ECR_URL

# Build for Lambda (AMD64)
docker build --platform linux/amd64 -t clinicaliq-backend ./backend

# Tag and push
docker tag clinicaliq-backend:latest $ECR_URL:latest
docker push $ECR_URL:latest
```

After pushing, update the Lambda to use the new image:

```bash
aws lambda update-function-code \
  --function-name clinicaliq-prod-backend \
  --image-uri $ECR_URL:latest \
  --region $AWS_REGION
```

---

### Step 3: Build and Deploy the Frontend

```bash
export CLOUDFRONT_URL=<cloudfront_url from terraform output>
export S3_BUCKET=<s3_bucket_name from terraform output>

# Build with the production API base URL
cd frontend
VITE_API_BASE_URL=$CLOUDFRONT_URL npm run build

# Upload to S3
aws s3 sync dist/ s3://$S3_BUCKET --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation \
  --distribution-id <your-cloudfront-distribution-id> \
  --paths "/*"
```

The CloudFront distribution ID can be retrieved with:

```bash
cd ../terraform
terraform output cloudfront_url
# Then find the distribution ID:
aws cloudfront list-distributions --query \
  "DistributionList.Items[?DomainName=='<domain-from-output>'].Id" \
  --output text
```

---

### Step 4: Verify Deployment

```bash
# Health check
curl https://<cloudfront_url>/health

# Test a query
curl -X POST https://<cloudfront_url>/api/v1/clinical/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Explain CBC results", "role": "patient", "patient_id": "P001"}'
```

Open `https://<cloudfront_url>` in your browser to use the full application.

---

### Tear Down

To remove all AWS resources:

```bash
cd terraform
terraform destroy -var-file="terraform.tfvars"
```

> **Note:** This deletes the S3 bucket and all its contents (force_destroy = true), the ECR repository and all images, and the Lambda function.

---

## Project Structure

```
clinicaliq/
├── backend/
│   ├── app/
│   │   ├── agents/          # LangGraph agents (orchestrator, lab, radiology, allergy)
│   │   ├── api/routes/      # FastAPI route handlers
│   │   ├── data/            # Document ingestion pipeline
│   │   ├── knowledge_graph/ # Medical ontology graph
│   │   ├── models/          # Pydantic schemas
│   │   ├── observability/   # Langfuse client
│   │   ├── vectorstore/     # ChromaDB client (local PersistentClient)
│   │   ├── config.py
│   │   └── main.py
│   ├── scripts/
│   │   └── generate_data.py
│   ├── Dockerfile           # Production Lambda image
│   ├── Dockerfile.dev       # Local dev image
│   ├── lambda_handler.py    # Mangum ASGI adapter for Lambda
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── components/      # React UI components
│       ├── store/slices/    # Redux state (role, clinical)
│       └── services/api.js  # Axios API client
├── terraform/               # AWS infrastructure (Lambda, ECR, S3, CloudFront)
├── data/synthetic/          # Sample clinical documents
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Environment Variables Reference

| Variable | Required | Description |
|---|---|---|
| `AI_PROVIDER` | Yes | `anthropic` or `openai` |
| `AI_MODEL` | Yes | Model ID (e.g. `claude-haiku-4-5-20251001`) |
| `ANTHROPIC_API_KEY` | If using Anthropic | API key |
| `OPENAI_API_KEY` | If using OpenAI | API key |
| `CHROMA_PERSIST_DIR` | No | Local ChromaDB directory (default `data/chroma`, relative to `backend/`) |
| `CHROMA_COLLECTION_NAME` | No | Collection name (default `clinical_documents`) |
| `TELEMETRY_ENABLED` | No | Record performance telemetry events (default `true`) |
| `TELEMETRY_LOG_FILE` | No | JSON-lines telemetry file (default `logs/telemetry.jsonl`, relative to `backend/`; empty disables; skipped on AWS Lambda, where events go to CloudWatch) |
| `EXECUTION_TIMEOUT_SECONDS` | No | Max time for one query (default `60`) |
| `MAX_COST_PER_REQUEST_USD` | No | Per-request cost cap (default `0.10`) |
| `MAX_COST_PER_DAY_USD` | No | Daily cost cap (default `5.0`) |
| `LANGFUSE_SECRET_KEY` | Optional | Langfuse tracing |
| `LANGFUSE_PUBLIC_KEY` | Optional | Langfuse tracing |
| `LANGFUSE_BASE_URL` | Optional | Langfuse endpoint |
| `ALLOWED_ORIGINS` | Yes | Comma-separated CORS origins |
| `APP_ENV` | No | `development` or `production` |
| `APP_PORT` | No | Backend port (default: `12000`) |
