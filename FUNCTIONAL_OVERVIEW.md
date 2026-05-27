# ClinicalIQ — Functional Overview

## Table of Contents
1. [What is ClinicalIQ?](#1-what-is-clinicaliq)
2. [The Problem It Solves](#2-the-problem-it-solves)
3. [User Roles & Access Control](#3-user-roles--access-control)
4. [Core Features](#4-core-features)
5. [Feature Walkthrough by Role](#5-feature-walkthrough-by-role)
6. [System Capabilities](#6-system-capabilities)
7. [Safety & Compliance Design](#7-safety--compliance-design)
8. [End-to-End User Journey](#8-end-to-end-user-journey)
9. [Example Queries and Responses](#9-example-queries-and-responses)
10. [What ClinicalIQ Does NOT Do](#10-what-clinicaliq-does-not-do)
11. [Value Proposition Summary](#11-value-proposition-summary)

---

## 1. What is ClinicalIQ?

**ClinicalIQ** is an AI-powered clinical intelligence platform that allows healthcare stakeholders — patients, clinicians, radiologists, and care coordinators — to ask natural-language questions about clinical data and receive intelligent, role-appropriate answers.

At its core, ClinicalIQ connects:

- **Your question** (in plain English or clinical language)
- **Relevant clinical records** (lab reports, radiology reports, patient history stored in a vector database, scoped per patient)
- **Medical knowledge** (drug interactions, allergy cross-reactivities, contraindications from a medical ontology graph)
- **Specialist AI agents** (dedicated models for lab interpretation, radiology analysis, and allergy/drug safety)

...and synthesizes them into a single, coherent, role-tailored response — only for patients the user is authorised to access.

---

## 2. The Problem It Solves

### For Patients
Clinical reports are filled with medical jargon. A patient receiving a CBC report with "microcytic hypochromic anemia with low MCV" has no idea what that means or what to do next. ClinicalIQ translates complex clinical findings into plain language with clear next steps.

### For Clinicians
When managing complex patients with multiple conditions, checking drug interactions, cross-reactivities, and contraindications manually is time-consuming and error-prone. ClinicalIQ aggregates and surfaces safety-critical information instantly — for their assigned patient panel only.

### For Radiologists
Radiology reports need to be analyzed for key findings, ranked differential diagnoses, and follow-up protocols. ClinicalIQ structures and augments this process, restricted to the radiologist's worklist.

### For Care Coordinators
Coordinators need a cross-specialty summary — what tests are pending, what specialists are involved, what actions are needed. ClinicalIQ generates this at-a-glance summary, with the ability to annotate it with care plan notes.

---

## 3. User Roles & Access Control

ClinicalIQ is a **role-aware, access-controlled system**. Every user must log in with a username and password. The JWT token issued at login carries the user's role and the list of patient IDs they are authorised to access. No query can be submitted without selecting a patient from that authorised list, and the backend validates every request against this list — a mismatch returns **403 Forbidden**.

### Patient
- **Who**: Patients reviewing their own records
- **Authorised patients**: Only themselves — `patient_id` is locked to the logged-in user
- **Language**: Plain English, no medical jargon
- **Focus**: What does this mean for me? What should I do?
- **Avoids**: Clinical abbreviations, technical nomenclature
- **Can add**: Personal notes and questions via the Clinical Notes panel
- **Example**: "Your blood test shows you have mild anaemia — your red blood cells are smaller than normal and carry less iron. Your doctor may recommend iron supplements and dietary changes."

### Clinician
- **Who**: Doctors, GPs, internal medicine specialists
- **Authorised patients**: Their assigned care team (3–4 patients per clinician)
- **Language**: Full clinical terminology
- **Focus**: Diagnosis, ICD codes, differential diagnoses, treatment protocols
- **Provides**: Reference ranges, clinical significance, evidence-based recommendations
- **Can add**: Clinical observations, addendums, follow-up actions, AI override/correction notes
- **Example**: "CBC reveals microcytic hypochromic anaemia (Hgb 9.2 g/dL, MCV 68 fL). Differential: IDA (most likely), thalassemia trait, ACD. Recommend serum ferritin, TIBC, peripheral smear."

### Radiologist
- **Who**: Radiologists, imaging specialists
- **Authorised patients**: Their worklist (odd-numbered patients for Reed, even for Patel in the demo)
- **Language**: Radiological terminology (BIRADS, Hounsfield units, radiological signs)
- **Focus**: Imaging findings, impression, ordered differential diagnoses
- **Provides**: Follow-up imaging protocols, biopsy recommendations
- **Can add**: Radiology observations, addendums, AI override notes
- **Example**: "Chest PA: Left lower lobe consolidation with air bronchograms. Impression: Lobar pneumonia. Follow-up: Repeat CXR in 6 weeks post-treatment."

### Care Coordinator
- **Who**: Care coordinators, case managers, discharge planners
- **Authorised patients**: Their assigned panel (5 patients per coordinator in the demo)
- **Language**: Administrative + clinical hybrid
- **Focus**: Cross-specialty summary, action items, referral status, care gaps
- **Provides**: Prioritised task list, specialist coordination notes
- **Can add**: Care plan notes, follow-up actions, addendums
- **Example**: "Patient has 3 pending actions: (1) Cardiology referral not yet scheduled, (2) Echo ordered but not performed, (3) Repeat HbA1c due in 2 weeks. Critical alert: Moderate penicillin allergy documented — flag for surgical team."

### Access Control Summary

| Role | Sees | Cannot Access | Patient Selector |
|---|---|---|---|
| Patient | Own records only | Any other patient's data | Auto-populated from login token |
| Clinician | Assigned care team | Patients outside their team | Dropdown from authorised list |
| Radiologist | Assigned worklist | Non-worklist patients | Dropdown from authorised list |
| Coordinator | Assigned panel | Non-panel patients | Dropdown from authorised list |

---

## 4. Core Features

### 4.1 Authentication & Session Management

All users must log in before accessing any feature. On successful login:
- A **JWT token** is issued (8-hour expiry) and stored in `localStorage`
- The token carries `role`, `patient_id` (for patients), and `authorized_patient_ids`
- Every subsequent API call includes this token in the `Authorization: Bearer` header
- A 401 response automatically clears the session and returns the user to the login screen
- Sign Out clears the token and session state

### 4.2 Patient-Scoped Queries

Every clinical query requires a specific patient ID. The system enforces this at two levels:
1. **Frontend**: Submit button is disabled until a patient is selected
2. **Backend**: The API validates the requested `patient_id` against the user's `authorized_patient_ids` from the JWT — any mismatch is a hard 403

For patients, the patient ID is automatically set from their login token and cannot be changed.

### 4.3 Intelligent Query Routing

The system automatically detects the type of clinical query:

| Query Type | Triggers | Specialist Agents Activated |
|---|---|---|
| **Lab** | CBC, LFT, KFT, HbA1c, lipids, thyroid | Lab Interpreter |
| **Radiology** | X-ray, CT, MRI, ultrasound, findings | Radiology Analyzer |
| **Allergy** | Allergy, reaction, safe medication, penicillin | Allergy Safety |
| **Mixed** | Lab + imaging together | Lab + Radiology |
| **General** | Symptoms, history, general questions | Lab (fallback) |

### 4.4 Patient-Scoped Retrieval-Augmented Generation (RAG)

Before any AI analysis, the system searches a **ChromaDB vector database** for the most relevant clinical records — filtered to the specific patient being queried. This means:
- Lab reports, radiology reports, clinical summaries, and allergy records are all in the vector store
- Results are filtered by **both** document category **and** patient ID using ChromaDB compound `$and` filters
- Allergy documents for that patient are **always** retrieved regardless of query type (safety mandate)
- Returns the top 3–5 most semantically similar documents for that patient

The demo ships with **66 clinical documents** covering 10 patients (PT-1001 to PT-1010): allergy records, radiology reports, lab results, and patient summaries.

### 4.5 Medical Knowledge Graph

A built-in **medical ontology** (NetworkX graph) provides structured clinical rules:

- **Cross-reactivities**: e.g., a patient allergic to peanuts has 25–40% risk of tree nut allergy
- **Contraindications**: e.g., NSAIDs are contraindicated in CKD, heart failure, peptic ulcer disease
- **Symptom → Condition mapping**: e.g., polyuria + polydipsia → diabetes mellitus
- **Condition → Treatment mapping**: e.g., hypothyroidism → levothyroxine

This structured knowledge enriches the AI's analysis beyond what it can infer from text alone.

### 4.6 Safety Alerts

Safety is the highest priority. The system generates tiered alerts displayed prominently at the top of every response:

| Alert Level | Trigger |
|---|---|
| **Critical** | Anaphylaxis risk, contraindicated drug detected |
| **Warning** | Moderate allergy, drug caution |
| **Info** | Informational clinical notes |

Critical alerts include an `action_required` field with specific clinical steps (e.g., "Ensure EpiPen available. Avoid all exposures.").

### 4.7 Structured Specialist Analysis Panels

Each specialist agent produces structured output rendered as dedicated panels in the UI:

**Lab Panel:**
- Summary of findings
- Table of abnormal values with test name, result, reference range, direction (HIGH/LOW), and clinical significance
- Recommendations

**Radiology Panel:**
- Key findings narrative
- Primary impression/diagnosis
- Ordered list of differential diagnoses (most to least likely)
- Follow-up recommendations

**Allergy Panel:**
- Detected allergens
- Severity levels per allergen
- Cross-reactivities from knowledge graph
- Contraindicated drugs (red)
- Safe alternatives (green)
- Emergency protocol if anaphylaxis risk detected

### 4.8 Clinical Notes (Annotation System)

Any authorised user can add structured notes to a patient's record directly in the interface. Notes are:

- **Persistent**: stored in a JSON file on disk, survive container restarts
- **Immutable**: notes cannot be edited or deleted (audit trail integrity)
- **Signed**: every note records the author's name, role, and a UTC timestamp
- **Linked to context**: notes can optionally capture the query that prompted them

**Note types and intended usage:**

| Type | Who | When |
|---|---|---|
| **Clinical Observation** | Clinician | Adding clinical context not captured by AI |
| **Addendum** | Any clinical role | Supplementing the AI analysis without replacing it |
| **Follow-up Action** | Clinician / Coordinator | Recording a specific task (e.g., "Schedule echo in 2 weeks") |
| **Care Plan Note** | Coordinator | Updating the patient's overall care plan |
| **AI Override / Correction** | Any clinical role | Documenting when the AI output is incorrect and why |

Patients can also add personal notes and questions to their own record.

### 4.9 Query History & Export

The frontend maintains the last 20 queries in Redux state. Results can be exported to JSON for documentation or further analysis.

### 4.10 Source Attribution

Every response includes up to 4 source references — the specific clinical document chunks used in the analysis. This provides transparency and allows users to verify the AI's reasoning.

---

## 5. Feature Walkthrough by Role

### Patient Walkthrough

```
1. Open http://localhost:6153
2. Log in: username = patient.david, password = Patient@2024
3. Patient ID (PT-1003 / David Kim) is automatically selected — cannot be changed
4. Query: "My doctor said I should avoid certain pain medicines. What can I take for pain?"
5. ClinicalIQ:
   - Routes to: allergy + general
   - Retrieves: PT-1003 allergy record (NSAIDs — SEVERE — prior AKI + GI bleed)
   - Allergy safety: flags NSAIDs as contraindicated due to CKD Stage 3b
   - 🚨 CRITICAL ALERT: NSAIDs contraindicated — CKD + prior acute kidney injury
   - Response (patient-friendly):
     "Because of your kidney condition, anti-inflammatory medicines like ibuprofen
      (Nurofen), naproxen, and diclofenac can be harmful for you and should be
      avoided. The safest option for pain relief is paracetamol (acetaminophen)
      at the regular dose. Always check with your doctor before taking any new
      pain medicine..."
```

### Clinician Walkthrough

```
1. Log in: username = dr.mitchell, password = Doctor@2024
2. Authorised patients: PT-1001 (James Anderson), PT-1002 (Maria Santos), PT-1003 (David Kim)
3. Select PT-1001 (James Anderson)
4. Query: "Interpret the chest X-ray findings and CBC. What antibiotic should I prescribe
           given the allergy?"
5. ClinicalIQ:
   - Routes to: mixed (lab + radiology)
   - Retrieves: PT-1001 allergy record (penicillin moderate), radiology report (LLL
     consolidation), lab record (WBC 14.2 HIGH, Hgb 12.1 LOW)
   - 🚨 CRITICAL ALERT: Penicillin allergy — amoxicillin/ampicillin contraindicated
   - Lab Panel: WBC 14.2 (HIGH — leukocytosis), Hgb 12.1 (LOW — mild anaemia)
   - Radiology Panel: Left lower lobe consolidation, air bronchograms
     Impression: Community-acquired pneumonia
   - Allergy Panel: Penicillin moderate, cross-reactivity cephalosporins LOW (1-2%)
     Contraindicated: amoxicillin, ampicillin, piperacillin
     Safe alternatives: azithromycin, levofloxacin, doxycycline
6. Clinical note added: "Patient tolerated azithromycin well. Follow up in 5 days."
   Note type: Follow-up Action
```

### Radiologist Walkthrough

```
1. Log in: username = rad.patel, password = Radiol@2024
2. Worklist: PT-1002, PT-1004, PT-1006, PT-1008, PT-1010
3. Select PT-1006 (Robert Johnson)
4. Query: "Describe the echocardiogram findings and what they mean for NSTEMI management."
5. ClinicalIQ:
   - Routes to: radiology
   - Retrieves: PT-1006 radiology report (echocardiogram — EF 32%, inferior hypokinesis)
   - Radiology Panel:
     Findings: EF 32% (severely reduced), inferior wall hypokinesis (RCA territory),
               moderate MR, LA mildly dilated
     Impression: Ischaemic cardiomyopathy with significantly impaired LV function
     Differentials:
       1. NSTEMI with RCA territory ischaemia
       2. Prior RCA infarct with remodelling
       3. Ischaemic cardiomyopathy
     Follow-up: Urgent coronary angiography, cardiology referral, GDMT initiation

Access control test: Try selecting PT-1001 as rad.patel → 403 Forbidden
```

### Care Coordinator Walkthrough

```
1. Log in: username = coord.davis, password = Coord@2024
2. Panel: PT-1006 to PT-1010
3. Select PT-1010 (George Martinez)
4. Query: "Summarise all outstanding actions, allergy alerts, and care gaps for this patient."
5. ClinicalIQ:
   - Routes to: allergy + general
   - Retrieves: PT-1010 allergy record (3 allergies), patient summary (poorly controlled T2DM)
   - 🚨 CRITICAL: Shellfish — anaphylaxis (epinephrine protocol)
   - ⚠️  WARNING: Sulfa drugs — SJS/TEN risk
   - ⚠️  WARNING: Contrast media — premedication protocol required
   - Outstanding actions: HbA1c 11.2% — diabetes management gap, annual diabetic
     nephropathy monitoring pending, ophthalmology referral outstanding
6. Care plan note added: "Contrast premedication protocol booked for CT scan on 2026-05-10."
```

---

## 6. System Capabilities

### What the AI Can Analyse

| Clinical Domain | Examples |
|---|---|
| **Lab Results** | CBC (WBC, RBC, Hgb, Hct, MCV, MCH, platelets), LFT (ALT, AST, ALP, bilirubin), KFT (creatinine, BUN, eGFR), HbA1c, Lipids (LDL, HDL, triglycerides), Thyroid (TSH, T3, T4), Cardiac markers (Troponin, BNP), Coagulation (PT, INR, aPTT) |
| **Radiology Reports** | Chest X-ray, CT (chest/abdomen/head), MRI, Ultrasound, Echocardiogram, Nuclear medicine reports |
| **Allergy & Drug Safety** | Drug allergies, food allergies (peanut, tree nut, shellfish), environmental allergens, drug-drug interactions, cross-reactivities, contraindications |
| **Clinical Questions** | Symptom interpretation, differential diagnoses, treatment options, care planning |

### Synthetic Patient Dataset (Demo)

The demo ships with 10 patients (PT-1001 to PT-1010) and 17 user accounts:

| Patient | Condition | Key Allergy |
|---|---|---|
| James Anderson (PT-1001) | Community-acquired pneumonia, hypertension | Penicillin moderate |
| Maria Santos (PT-1002) | Iron deficiency anaemia | Sulfa/Bactrim moderate |
| David Kim (PT-1003) | CKD Stage 3b | NSAIDs **SEVERE** |
| Helen Torres (PT-1004) | Hypothyroidism (Hashimoto's) | Shellfish moderate |
| Susan Wright (PT-1005) | Hypothyroidism | None (NKDA) |
| Robert Johnson (PT-1006) | NSTEMI/ACS | Codeine ADR (CYP2D6 UM) |
| Patricia Lee (PT-1007) | Metabolic syndrome | Aspirin/NSAID AERD moderate |
| Thomas Garcia (PT-1008) | Healthy (normal CBC) | None (NKA) |
| Barbara White (PT-1009) | Hyperlipidaemia, T2DM | Penicillin moderate |
| George Martinez (PT-1010) | Poorly controlled T2DM | Shellfish **anaphylaxis**, Sulfa SJS, Contrast |

### Clinical Notes Capabilities

| Capability | Detail |
|---|---|
| Authors | Any authenticated user with access to the patient |
| Storage | Persistent JSON file (survives restarts); Docker volume mounted |
| Audit | Immutable — no edits or deletes; full author + timestamp chain |
| Note types | 5 structured types (observation, addendum, follow_up, care_plan, override) |
| Query linkage | Optional `query_context` field links the note to the AI query that prompted it |

---

## 7. Safety & Compliance Design

ClinicalIQ was designed with patient safety as the primary constraint, not an afterthought:

### Authentication & Authorisation (New)

1. **Login required** — no anonymous access; all endpoints require a valid JWT
2. **Patient-relationship enforcement** — backend validates every query against the user's authorised patient list
3. **Role carried in token** — role cannot be spoofed in the request body; it is always read from the verified JWT
4. **Auto-logout on token expiry** — 401 responses clear the session automatically

### Safety Mandates in Code

1. **Allergy safety node always runs** — it cannot be skipped by routing logic
2. **Safety alerts appear first** in the UI, before the main response
3. **Critical alerts include action_required** — not just a warning, but a specific next step
4. **Anaphylaxis detection** — any allergen classified as "severe" or "anaphylaxis" generates a critical alert with epinephrine protocol
5. **Contraindicated drugs generate critical alerts** — "Do not prescribe" message with safe alternatives
6. **Patient-scoped RAG** — ChromaDB compound filter ensures only the target patient's documents are retrieved

### Clinical Audit Trail

- **Langfuse tracing**: every query logs trace ID, user role, query preview, model used, and safety alerts generated
- **Clinical notes**: immutable, signed, timestamped annotations by clinical staff
- **Notes storage**: `backend/app/data/notes_data.json` via Docker volume mount (survives restarts)

### Disclaimer

All responses include: *"For demonstration purposes only. Not a substitute for professional medical advice."*

---

## 8. End-to-End User Journey

```
┌──────────────────────────────────────────────────────────────┐
│  USER OPENS http://localhost:6153                            │
│                                                              │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  STEP 1: Login                                       │    │
│  │                                                      │    │
│  │  Username: dr.mitchell                               │    │
│  │  Password: ●●●●●●●●●●●                              │    │
│  │  [ Sign In ]                                         │    │
│  │                                                      │    │
│  │  → JWT issued, role + authorised patients in token   │    │
│  └─────────────────────────────────────────────────────┘    │
│                          │                                   │
│                          ▼                                   │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  STEP 2: Select Patient                              │    │
│  │                                                      │    │
│  │  ┌──────────────────────────────────────────────┐   │    │
│  │  │  Patient: [ James Anderson (PT-1001) ▼ ]     │   │    │
│  │  │           [ Maria Santos   (PT-1002)   ]     │   │    │
│  │  │           [ David Kim      (PT-1003)   ]     │   │    │
│  │  └──────────────────────────────────────────────┘   │    │
│  │  (Patients outside this list → 403 if attempted)    │    │
│  └─────────────────────────────────────────────────────┘    │
│                          │                                   │
│                          ▼                                   │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  STEP 3: Enter Query                                 │    │
│  │                                                      │    │
│  │  ┌────────────────────────────────────────────┐     │    │
│  │  │  "What antibiotic for this chest infection │     │    │
│  │  │   given the allergy history?"              │     │    │
│  │  └────────────────────────────────────────────┘     │    │
│  │  [ Example queries for clinician role ]              │    │
│  │  [ Analyse → ]                                       │    │
│  └─────────────────────────────────────────────────────┘    │
│                          │                                   │
│                          ▼ (AI processing ~3-8 seconds)      │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  STEP 4: View Response                               │    │
│  │                                                      │    │
│  │  🚨 CRITICAL: Penicillin allergy — amoxicillin       │    │
│  │               contraindicated                        │    │
│  │                                                      │    │
│  │  [Main Response in Markdown]                         │    │
│  │  CBC shows WBC 14.2 (leukocytosis) with LLL...      │    │
│  │                                                      │    │
│  │  [Lab Panel] [Radiology Panel] [Allergy Panel]       │    │
│  │  [Sources: pt1001_allergy, pt1001_radiology, ...]    │    │
│  │  [Export JSON]                                       │    │
│  └─────────────────────────────────────────────────────┘    │
│                          │                                   │
│                          ▼                                   │
│  ┌─────────────────────────────────────────────────────┐    │
│  │  STEP 5: Add Clinical Note (Optional)                │    │
│  │                                                      │    │
│  │  Note Type: [ Follow-up Action ▼ ]                   │    │
│  │  ┌────────────────────────────────────────────┐     │    │
│  │  │  "Patient prescribed azithromycin. Review  │     │    │
│  │  │   CXR in 6 weeks."                         │     │    │
│  │  └────────────────────────────────────────────┘     │    │
│  │  [ Add Note ]                                        │    │
│  │                                                      │    │
│  │  ── Note by Dr. Sarah Mitchell (clinician) ──────    │    │
│  │  2026-05-04 05:13 UTC · follow_up                    │    │
│  │  "Patient prescribed azithromycin. Review CXR..."   │    │
│  └─────────────────────────────────────────────────────┘    │
│                                                              │
│  [ Sign Out ] → Clears token, returns to login               │
└──────────────────────────────────────────────────────────────┘
```

---

## 9. Example Queries and Responses

### Allergy Safety Query (Clinician — PT-1001)

**Login**: `dr.mitchell` → Select James Anderson (PT-1001)  
**Query**: `"This patient has elevated WBC and a chest infection. I want to prescribe amoxicillin."`

**Response includes**:
- 🚨 CRITICAL ALERT: Penicillin allergy documented — amoxicillin is contraindicated
- Allergy Panel: Cross-reactivities — cephalosporins (LOW 1–2%), carbapenems (VERY LOW <1%)
- Contraindicated: amoxicillin, ampicillin, piperacillin
- Safe alternatives: azithromycin, levofloxacin, doxycycline
- Action required: Use safe alternatives. If penicillin is essential, consult allergy specialist.

---

### Lab Interpretation Query (Clinician — PT-1004)

**Login**: `dr.chen` → Select Helen Torres (PT-1004)  
**Query**: `"Interpret the thyroid panel results and suggest treatment adjustments."`

**Response includes**:
- Lab Panel: TSH 12.8 HIGH (ref 0.4–4.0), Anti-TPO 842 HIGH (ref <35)
- Clinical significance: Hashimoto's thyroiditis (autoimmune hypothyroidism)
- Recommendations: Levothyroxine initiation, dose titration, repeat TSH in 6 weeks

---

### Radiology Query (Radiologist — PT-1006)

**Login**: `rad.patel` → Select Robert Johnson (PT-1006)  
**Query**: `"Review the echo findings. What is the LV ejection fraction and what does the wall motion abnormality indicate?"`

**Response includes**:
- Radiology Panel: EF 32% (severely reduced), inferior wall hypokinesis (RCA territory)
- Impression: Ischaemic cardiomyopathy
- Follow-up: Urgent coronary angiography, GDMT initiation

---

### Complex Patient — Multiple Allergy Alerts (Coordinator — PT-1010)

**Login**: `coord.davis` → Select George Martinez (PT-1010)  
**Query**: `"What are all the allergy risks and pending diabetes actions for this patient?"`

**Response includes**:
- 🚨 CRITICAL: Shellfish — anaphylaxis — epinephrine protocol documented
- ⚠️ WARNING: Sulfa drugs — SJS/TEN risk — avoid trimethoprim-sulfamethoxazole
- ⚠️ WARNING: Contrast media — premedication protocol required before imaging
- Diabetes management gaps: HbA1c 11.2%, nephropathy monitoring outstanding

---

### Patient Self-Query (Patient — PT-1003)

**Login**: `patient.david` (David Kim, CKD Stage 3b, NSAID allergy SEVERE)  
**Query**: `"My doctor said I should avoid certain pain medicines. What can I take for pain?"`

**Response includes**:
- 🚨 CRITICAL: NSAIDs contraindicated — CKD Stage 3b + prior AKI
- Plain-language explanation: ibuprofen, naproxen, and diclofenac are dangerous for kidney disease
- Safe alternative: Paracetamol at regular doses; confirm with doctor before taking anything new

---

### Access Denied (Expected 403)

**Login**: `dr.mitchell` (authorised for PT-1001, PT-1002, PT-1003 only)  
**Attempt**: Query with `patient_id: PT-1007`  
**Result**: **403 Forbidden** — "Access denied: not authorised to access records for PT-1007"

---

## 10. What ClinicalIQ Does NOT Do

| Capability | Status | Notes |
|---|---|---|
| Direct patient record integration (EHR) | Not included | Uses synthetic data + ChromaDB; real EHR integration would require HL7 FHIR adapter |
| Real-time lab ordering | Not included | Advisory only; orders must be placed in the actual EHR |
| Prescribing | Not included | Suggests alternatives but cannot write prescriptions |
| Image analysis (DICOM) | Not included | Analyses text radiology reports, not raw DICOM images |
| Multi-patient dashboards | Not included | Single-query interface; no batch patient views |
| Clinical decision support integration | Not included | Standalone tool; not embedded in EHR workflows |
| Regulatory approval (FDA/CE) | Not applicable | Demonstration/research tool — not approved for clinical use |
| Notes editing or deletion | By design excluded | Notes are immutable for audit trail integrity |
| Role self-selection | Removed | Role is determined by the authenticated user account, not chosen at runtime |

---

## 11. Value Proposition Summary

### For Healthcare Organizations

| Value | How ClinicalIQ Delivers |
|---|---|
| Reduce diagnostic time | Instant structured analysis of labs, imaging, and allergy data |
| Improve patient communication | Role-aware plain-language responses for patients |
| Enhance safety | Automated allergy/drug interaction checking on every query, patient-scoped |
| Support multi-specialty teams | Role-tailored responses for each care team member, restricted to their panel |
| Audit trail compliance | Langfuse tracing + immutable clinical notes log every interaction with identity and timestamp |
| Access control | JWT-enforced patient relationship model — no user can access records they are not assigned to |

### For Technical Evaluators

| Aspect | Demonstration Value |
|---|---|
| **LLM Orchestration** | LangGraph multi-agent state machine with conditional routing |
| **RAG Architecture** | ChromaDB vector search with compound `$and` metadata filtering (category + patient_id) |
| **Knowledge Integration** | NetworkX ontology graph enriching LLM context with structured medical rules |
| **Authentication** | JWT (python-jose) with bcrypt hashing; role + patient authorisation embedded in token |
| **Access Control** | Backend RBAC on every API endpoint; patient relationship validated against JWT claims |
| **Clinical Notes** | Immutable, signed, persistent annotation system with 5 structured note types |
| **Multi-Provider AI** | Switchable between Anthropic Claude and OpenAI GPT via environment config |
| **Full-Stack** | FastAPI backend + React frontend + Redux + TailwindCSS |
| **Serverless Production** | Terraform-managed AWS Lambda + ECR + S3 + CloudFront |
| **Observability** | Langfuse tracing with audit logs and trace correlation |
| **Safety by Design** | Hardcoded safety guarantees (allergy node always runs, critical alerts always first, patient scope enforced at DB layer) |

### Key Differentiator

Most clinical AI tools are single-purpose (just lab interpretation, or just radiology). ClinicalIQ is a **multi-agent, multi-modal, role-aware, access-controlled** platform that:
1. Routes queries to the right specialist agents automatically
2. Combines structured knowledge (graph) with unstructured knowledge (RAG) with generative AI
3. Tailors the same clinical analysis for four different stakeholders
4. Enforces patient-level access control — not just at the UI but at the vector search level
5. Treats safety as a hard constraint, not an optional feature
6. Provides a clinical annotation layer so human expertise augments and corrects AI output
