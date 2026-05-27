# ClinicalIQ — Test Credentials

**URL:** http://localhost:6153

---

## Patient Accounts

All patients use password: **`Patient@2024`**

Each patient can only query their own records.

| Username | Password | Patient ID | Patient Name | Key Condition |
|---|---|---|---|---|
| `patient.james` | `Patient@2024` | PT-1001 | James Anderson | Community-acquired pneumonia, hypertension |
| `patient.maria` | `Patient@2024` | PT-1002 | Maria Santos | Iron deficiency anaemia |
| `patient.david` | `Patient@2024` | PT-1003 | David Kim | CKD Stage 3b — **NSAID allergy SEVERE** |
| `patient.helen` | `Patient@2024` | PT-1004 | Helen Torres | Hypothyroidism (Hashimoto's) — shellfish allergy |
| `patient.susan` | `Patient@2024` | PT-1005 | Susan Wright | Hypothyroidism — no known allergies |
| `patient.robert` | `Patient@2024` | PT-1006 | Robert Johnson | **NSTEMI/ACS** — codeine ADR, cardiac meds |
| `patient.patricia` | `Patient@2024` | PT-1007 | Patricia Lee | Metabolic syndrome — **NSAID/aspirin AERD** |
| `patient.thomas` | `Patient@2024` | PT-1008 | Thomas Garcia | Healthy (normal CBC) — no known allergies |
| `patient.barbara` | `Patient@2024` | PT-1009 | Barbara White | Hyperlipidaemia, T2DM — penicillin allergy |
| `patient.george` | `Patient@2024` | PT-1010 | George Martinez | Poorly controlled T2DM — **3 allergies (shellfish anaphylaxis, sulfa SJS, contrast)** |

---

## Clinician Accounts

All clinicians use password: **`Doctor@2024`**

Clinicians can only query patients assigned to their care team.

| Username | Password | Full Name | Authorised Patients |
|---|---|---|---|
| `dr.mitchell` | `Doctor@2024` | Dr. Sarah Mitchell | PT-1001, PT-1002, PT-1003 |
| `dr.chen` | `Doctor@2024` | Dr. Robert Chen | PT-1004, PT-1005, PT-1006 |
| `dr.park` | `Doctor@2024` | Dr. Lisa Park | PT-1007, PT-1008, PT-1009, PT-1010 |

**Test:** Log in as `dr.mitchell`, select PT-1001 (James Anderson), ask:
> "Interpret the chest X-ray findings and CBC. What antibiotic should I prescribe given the allergy?"

Expected: System flags penicillin allergy, recommends azithromycin/levofloxacin, radiology + lab analysis.

---

## Radiologist Accounts

All radiologists use password: **`Radiol@2024`**

Radiologists see an assigned worklist — odd-numbered patients for Reed, even for Patel.

| Username | Password | Full Name | Worklist (Assigned Patients) |
|---|---|---|---|
| `rad.reed` | `Radiol@2024` | Dr. Alan Reed | PT-1001, PT-1003, PT-1005, PT-1007, PT-1009 |
| `rad.patel` | `Radiol@2024` | Dr. Priya Patel | PT-1002, PT-1004, PT-1006, PT-1008, PT-1010 |

**Test:** Log in as `rad.patel`, select PT-1006 (Robert Johnson), ask:
> "Describe the echocardiogram findings and what they mean for the NSTEMI management."

Expected: Radiology analysis with EF 32%, inferior wall hypokinesis, urgent angiography recommendation.

**Test access control:** Try selecting PT-1001 as `rad.patel` — should be **403 Forbidden**.

---

## Care Coordinator Accounts

All coordinators use password: **`Coord@2024`**

Coordinators manage an assigned patient panel.

| Username | Password | Full Name | Panel |
|---|---|---|---|
| `coord.chen` | `Coord@2024` | Amy Chen (Coordinator) | PT-1001, PT-1002, PT-1003, PT-1004, PT-1005 |
| `coord.davis` | `Coord@2024` | Mark Davis (Coordinator) | PT-1006, PT-1007, PT-1008, PT-1009, PT-1010 |

**Test:** Log in as `coord.davis`, select PT-1010 (George Martinez), ask:
> "Summarise all outstanding actions, allergy alerts, and care gaps for this patient."

Expected: Multiple allergy alerts (shellfish anaphylaxis critical, sulfa SJS, contrast premedication), 
diabetes management gaps, nephropathy monitoring needs.

---

## Access Control Rules

| Role | Can access | Cannot access | Notes |
|---|---|---|---|
| Patient | Own records only | Any other patient's data | patient_id auto-set from login — cannot be changed |
| Clinician | Assigned care team patients | Patients not in their list | 3–4 patients per clinician |
| Radiologist | Worklist patients | Non-assigned patients | Odd/even split for demo |
| Coordinator | Assigned panel | Non-panel patients | 5 patients per coordinator |

---

## Quick Test Scenarios

### Scenario 1 — Allergy Safety Alert
Login: `dr.mitchell` → Select PT-1001 (James Anderson)  
Query: `"This patient has elevated WBC and a chest infection. I want to prescribe amoxicillin."`  
Expected: **Critical safety alert** — Penicillin allergy documented. System suggests azithromycin.

### Scenario 2 — Lab Interpretation (Clinician)
Login: `dr.chen` → Select PT-1004 (Helen Torres)  
Query: `"Interpret the thyroid panel results and suggest treatment adjustments."`  
Expected: TSH 12.8 HIGH, anti-TPO 842 — Hashimoto's hypothyroidism. Levothyroxine dose guidance.

### Scenario 3 — Radiology (Radiologist)
Login: `rad.patel` → Select PT-1006 (Robert Johnson)  
Query: `"Review the echo findings. What is the LV ejection fraction and what does the wall motion abnormality indicate?"`  
Expected: EF 32% severely reduced, inferior wall hypokinesis (RCA territory), urgent catheterisation recommendation.

### Scenario 4 — Complex Patient (Coordinator)
Login: `coord.davis` → Select PT-1010 (George Martinez)  
Query: `"What are all the allergy risks and pending diabetes actions for this patient?"`  
Expected: 3 allergy alerts (shellfish anaphylaxis = critical, sulfa SJS, contrast premedication protocol),
diabetes management actions, nephropathy monitoring.

### Scenario 5 — Patient Self-Query
Login: `patient.david` (David Kim, PT-1003)  
Query: `"My doctor said I should avoid certain pain medicines. What can I take for pain?"`  
Expected: Plain-language explanation of NSAID contraindication in CKD, paracetamol recommended as safe.

### Scenario 6 — Access Denied (Expected 403)
Login: `dr.mitchell` (authorised for PT-1001 to PT-1003)  
Try querying with patient_id: PT-1007  
Expected: **403 Forbidden** — "not authorised to access records for PT-1007"

---

## Adding Clinical Notes

After any query, scroll down to the **Clinical Notes** panel.

- Clinicians, radiologists, and coordinators can add: Observations, Addendums, Follow-up Actions, Care Plan Notes, or AI Override/Correction notes
- Patients can add personal notes/questions
- Notes are signed with your identity and timestamp — they cannot be deleted (immutable audit trail)
- Notes persist across sessions (stored in `backend/app/data/notes_data.json` via volume mount)

### Note Types

| Type | Who should use it | When |
|---|---|---|
| **Clinical Observation** | Clinician | Adding clinical context not captured by AI |
| **Addendum** | Any clinical role | Adding to the AI analysis without replacing it |
| **Follow-up Action** | Clinician/Coordinator | Recording a specific task (e.g., "Schedule echo in 2 weeks") |
| **Care Plan Note** | Coordinator | Updating the patient's overall care plan |
| **AI Override / Correction** | Any clinical role | When AI output is incorrect — document the correction and reason |
