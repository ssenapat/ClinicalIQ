 How to Run Srinivasa_Senapathi_ClinicalIQ.ipynb
  
  Prerequisites (already in place)

  - Python 3.12 virtual environment at .venv/
  - JupyterLab installed in the venv
  - .env file with API keys already configured

  ---
  Step 1 — Open a terminal and navigate to the project

  cd
  <project-root>

  Step 2 — Activate the virtual environment

  source .venv/bin/activate

  You should see (.venv) in your prompt.

  Step 3 — Install dependencies (first time only)

  The notebook has a commented-out install line. Run it once:

  pip install -r backend/requirements.txt

  Also install the notebook-only extras (pandas, matplotlib, nest_asyncio):

  pip install pandas matplotlib nest_asyncio

  Step 4 — Launch JupyterLab

  jupyter lab

  This opens a browser tab at http://localhost:8888. If it doesn't open automatically, copy
   the URL with token from the terminal output.

  Step 5 — Open the notebook

  In the JupyterLab file browser (left sidebar), click:
  Srinivasa_Senapathi_ClinicalIQ.ipynb

  Step 6 — Run the notebook

  Two options:

  Option A — Run all cells at once:
  Menu → Run → Run All Cells

  Option B — Run section by section (recommended):
  Click each cell and press Shift + Enter to run it and advance to the next.

  ---
  Section order and what each does

  ┌─────────┬──────────────────────────────────────────────────────────────────┐
  │ Section │                           What it does                           │
  ├─────────┼──────────────────────────────────────────────────────────────────┤
  │ 1       │ Imports libraries, adds backend/ to Python path                  │
  ├─────────┼──────────────────────────────────────────────────────────────────┤
  │ 2       │ Loads config from .env, prints non-secret settings               │
  ├─────────┼──────────────────────────────────────────────────────────────────┤
  │ 3       │ Generates synthetic patient docs, chunks + ingests into ChromaDB │
  ├─────────┼───────────────────────────────────────────────────────────────────┤
  │ 4       │ Runs semantic search against ChromaDB                             │
  ├─────────┼───────────────────────────────────────────────────────────────────┤
  │ 5       │ Runs NER extraction via the LLM, plots entity types               │
  ├─────────┼───────────────────────────────────────────────────────────────────┤
  │ 6       │ Runs individual agents (lab, allergy) in isolation                │
  ├─────────┼───────────────────────────────────────────────────────────────────┤
  │ 7       │ Runs the full LangGraph multi-agent pipeline end-to-end           │
  ├─────────┼───────────────────────────────────────────────────────────────────┤
  │ 8       │ Demonstrates HITL triggering with a high-risk allergy query       │
  ├─────────┼───────────────────────────────────────────────────────────────────┤
  │ 9       │ Shows per-agent cost/token usage chart, confirms Langfuse tracing │
  ├─────────┼───────────────────────────────────────────────────────────────────┤
  │ 10      │ Runs the 5-scenario golden evaluation suite, prints pass rate     │
  ├─────────┼───────────────────────────────────────────────────────────────────┤
  │ 11      │ Tests the FastAPI health and login endpoints                      │
  ├─────────┼───────────────────────────────────────────────────────────────────┤
  │ 12      │ Lists all frontend components                                     │
  ├─────────┼───────────────────────────────────────────────────────────────────┤
  │ 13      │ Builds the medical knowledge graph, visualises it                 │
  └─────────┴───────────────────────────────────────────────────────────────────┘

  ---
  Troubleshooting

  - ModuleNotFoundError: No module named 'pandas' — You're using the wrong kernel. In
  JupyterLab go to Kernel → Change Kernel → select the .venv Python 3.12 kernel. If it
  doesn't appear, run: python -m ipykernel install --user --name clinicaliq
  - ChromaDB errors — The .env already has CHROMA_API_KEY set; make sure you're connected
  to the internet.
  - Asyncio errors — The notebook applies nest_asyncio.apply() automatically in Section 1;
  just run Section 1 first before any async cells.
  - Sections run independently — Sections 4–13 depend on variables set in earlier sections
  (e.g. SAMPLE_REPORT, pipeline_result). Always run from the top down.