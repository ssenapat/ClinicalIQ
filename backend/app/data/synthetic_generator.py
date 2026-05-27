"""Generates 39 synthetic clinical documents across all categories."""
import json
from pathlib import Path
from datetime import date, timedelta
import random

BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent / "data" / "synthetic"


def _rand_date(days_back: int = 180) -> str:
    d = date.today() - timedelta(days=random.randint(1, days_back))
    return d.strftime("%Y-%m-%d")


# ─── Clinician / Lab Reports ─────────────────────────────────────────────────

CBC_REPORTS = [
    {
        "id": "doc-cbc-001",
        "category": "clinician",
        "subcategory": "CBC",
        "patient_id": "PT-1001",
        "patient_name": "James Anderson",
        "date": "2025-03-12",
        "ordering_physician": "Dr. Sarah Mitchell",
        "title": "Complete Blood Count - James Anderson",
        "content": """
COMPLETE BLOOD COUNT (CBC) - LABORATORY REPORT

Patient: James Anderson | DOB: 1978-06-20 | MRN: MRN-1001
Date: 2025-03-12 | Ordering Physician: Dr. Sarah Mitchell

RESULTS WITH REFERENCE RANGES:
-------------------------------------------
WBC (White Blood Cells):     11.8 x10^9/L   [Ref: 4.5-11.0] *** HIGH ***
RBC (Red Blood Cells):        4.6 x10^12/L   [Ref: 4.5-5.5]  NORMAL
Hemoglobin:                  13.8 g/dL       [Ref: 13.5-17.5] NORMAL
Hematocrit:                  41%             [Ref: 41-53%]    NORMAL
MCV:                         88 fL           [Ref: 80-100]    NORMAL
MCH:                         30 pg           [Ref: 27-33]     NORMAL
MCHC:                        34 g/dL         [Ref: 32-36]     NORMAL
Platelets:                   320 x10^9/L     [Ref: 150-400]   NORMAL
Neutrophils:                 78%             [Ref: 50-70%]    *** HIGH ***
Lymphocytes:                 16%             [Ref: 20-40%]    *** LOW ***
Monocytes:                   5%              [Ref: 2-8%]      NORMAL
Eosinophils:                 1%              [Ref: 1-4%]      NORMAL
Basophils:                   0%              [Ref: 0-1%]      NORMAL

CLINICAL INTERPRETATION:
Elevated WBC (11.8) with neutrophilia (78%) and relative lymphopenia (16%) suggests
an acute bacterial infection or inflammatory process. Recommend clinical correlation
with patient symptoms, temperature, and CRP/ESR levels.

RECOMMENDATIONS:
1. Clinical correlation with presenting symptoms
2. Consider blood cultures if febrile
3. CRP and ESR to assess inflammatory burden
4. Repeat CBC in 5-7 days after treatment initiation
5. Rule out early sepsis if patient is systemically unwell
        """,
    },
    {
        "id": "doc-cbc-002",
        "category": "clinician",
        "subcategory": "CBC",
        "patient_id": "PT-1002",
        "patient_name": "Maria Santos",
        "date": "2025-04-01",
        "ordering_physician": "Dr. Robert Chen",
        "title": "Complete Blood Count - Maria Santos",
        "content": """
COMPLETE BLOOD COUNT (CBC) - LABORATORY REPORT

Patient: Maria Santos | DOB: 1992-11-05 | MRN: MRN-1002
Date: 2025-04-01 | Ordering Physician: Dr. Robert Chen

RESULTS WITH REFERENCE RANGES:
-------------------------------------------
WBC:          6.2 x10^9/L    [Ref: 4.5-11.0]   NORMAL
RBC:          3.8 x10^12/L   [Ref: 4.0-5.2]    *** LOW ***
Hemoglobin:   9.4 g/dL       [Ref: 12.0-16.0]  *** LOW ***
Hematocrit:   29%            [Ref: 36-48%]      *** LOW ***
MCV:          72 fL          [Ref: 80-100]      *** LOW ***
MCH:          24 pg          [Ref: 27-33]       *** LOW ***
MCHC:         30 g/dL        [Ref: 32-36]       *** LOW ***
RDW:          16.5%          [Ref: 11.5-14.5%]  *** HIGH ***
Platelets:    410 x10^9/L    [Ref: 150-400]     *** HIGH ***
Neutrophils:  58%            [Ref: 50-70%]      NORMAL
Lymphocytes:  32%            [Ref: 20-40%]      NORMAL

CLINICAL INTERPRETATION:
Microcytic, hypochromic anemia (low MCV 72, low MCH 24, low MCHC 30) with elevated
RDW is consistent with iron deficiency anemia. Reactive thrombocytosis (410) commonly
seen with iron deficiency. This is a 32-year-old female; consider menstrual blood loss
or GI bleeding as etiology.

RECOMMENDATIONS:
1. Serum ferritin, serum iron, TIBC to confirm iron deficiency
2. Dietary history and menstrual history
3. Occult blood testing if GI source suspected
4. Iron supplementation therapy
5. Recheck CBC in 4-6 weeks after iron therapy
        """,
    },
]

LIVER_REPORT = {
    "id": "doc-lft-001",
    "category": "clinician",
    "subcategory": "LFT",
    "patient_id": "PT-1003",
    "patient_name": "David Kim",
    "date": "2025-02-20",
    "ordering_physician": "Dr. Lisa Park",
    "title": "Liver Function Tests - David Kim",
    "content": """
LIVER FUNCTION TESTS (LFT) - LABORATORY REPORT

Patient: David Kim | DOB: 1965-03-30 | MRN: MRN-1003
Date: 2025-02-20 | Ordering Physician: Dr. Lisa Park

RESULTS WITH REFERENCE RANGES:
-------------------------------------------
Total Bilirubin:     2.8 mg/dL    [Ref: 0.2-1.2]    *** HIGH ***
Direct Bilirubin:    1.9 mg/dL    [Ref: 0.0-0.3]    *** HIGH ***
Indirect Bilirubin:  0.9 mg/dL    [Ref: 0.2-0.8]    ELEVATED
ALT (SGPT):         145 U/L       [Ref: 7-56]        *** HIGH ***
AST (SGOT):         112 U/L       [Ref: 10-40]       *** HIGH ***
ALP:                210 U/L       [Ref: 44-147]      *** HIGH ***
GGT:                 88 U/L       [Ref: 9-48]        *** HIGH ***
Total Protein:        7.2 g/dL    [Ref: 6.3-8.2]    NORMAL
Albumin:              3.8 g/dL    [Ref: 3.5-5.0]    NORMAL
PT/INR:               1.2         [Ref: 0.9-1.1]    BORDERLINE

CLINICAL INTERPRETATION:
Pattern suggests cholestatic hepatitis with elevated transaminases. Elevated direct
bilirubin (conjugated) with elevated ALP/GGT suggests biliary obstruction or
cholestasis. ALT > AST elevation (145 vs 112) favors hepatocellular damage over
alcoholic hepatitis (where AST:ALT ratio > 2). History of alcohol use, medications,
and viral hepatitis exposure critical.

RECOMMENDATIONS:
1. Hepatitis B and C serology
2. Right upper quadrant ultrasound to assess for biliary obstruction
3. ANA, anti-smooth muscle antibody to rule out autoimmune hepatitis
4. Medication review for hepatotoxic drugs
5. Gastroenterology consultation
6. Repeat LFTs in 2 weeks
    """,
}

KIDNEY_REPORT = {
    "id": "doc-kft-001",
    "category": "clinician",
    "subcategory": "KFT",
    "patient_id": "PT-1004",
    "patient_name": "Helen Torres",
    "date": "2025-03-05",
    "ordering_physician": "Dr. Michael Brown",
    "title": "Kidney Function Tests - Helen Torres",
    "content": """
KIDNEY FUNCTION TESTS (KFT) - LABORATORY REPORT

Patient: Helen Torres | DOB: 1958-09-14 | MRN: MRN-1004
Date: 2025-03-05 | Ordering Physician: Dr. Michael Brown

RESULTS WITH REFERENCE RANGES:
-------------------------------------------
Blood Urea Nitrogen (BUN):   38 mg/dL      [Ref: 7-25]       *** HIGH ***
Serum Creatinine:             2.1 mg/dL     [Ref: 0.6-1.2]   *** HIGH ***
eGFR (CKD-EPI):              32 mL/min/1.73m²  [Ref: >60]    *** LOW ***
Uric Acid:                    7.8 mg/dL     [Ref: 2.6-6.0]   *** HIGH ***
Sodium (Na):                 138 mEq/L      [Ref: 136-145]   NORMAL
Potassium (K):                5.2 mEq/L     [Ref: 3.5-5.1]  BORDERLINE HIGH
Chloride (Cl):               102 mEq/L      [Ref: 98-106]   NORMAL
Bicarbonate:                  20 mEq/L      [Ref: 22-29]    *** LOW ***
Calcium (Ca):                  8.6 mg/dL    [Ref: 8.5-10.5] NORMAL
Phosphorus:                    5.1 mg/dL    [Ref: 2.5-4.5]  *** HIGH ***

CLINICAL INTERPRETATION:
eGFR of 32 corresponds to CKD Stage 3b (moderate to severe kidney disease). Elevated
creatinine, BUN, phosphorus and borderline hyperkalemia indicate impaired glomerular
filtration and tubular dysfunction. Mild metabolic acidosis (bicarbonate 20) is
consistent with CKD. Hyperuricemia may contribute to CKD progression.

RECOMMENDATIONS:
1. Nephrology consultation for CKD Stage 3b management
2. Renal diet consultation (potassium and phosphorus restriction)
3. Urinalysis with microscopy and urine protein:creatinine ratio
4. Blood pressure monitoring and optimization (ACE inhibitor/ARB therapy)
5. Avoid NSAIDs and nephrotoxic medications
6. Monitor potassium closely; consider dietary modification
7. Allopurinol consideration for hyperuricemia
    """,
}

THYROID_REPORT = {
    "id": "doc-thyroid-001",
    "category": "clinician",
    "subcategory": "Thyroid",
    "patient_id": "PT-1005",
    "patient_name": "Susan Wright",
    "date": "2025-01-18",
    "ordering_physician": "Dr. Emily Davis",
    "title": "Thyroid Function Panel - Susan Wright",
    "content": """
THYROID FUNCTION PANEL - LABORATORY REPORT

Patient: Susan Wright | DOB: 1980-07-22 | MRN: MRN-1005
Date: 2025-01-18 | Ordering Physician: Dr. Emily Davis

RESULTS WITH REFERENCE RANGES:
-------------------------------------------
TSH:                12.8 mIU/L     [Ref: 0.4-4.0]    *** HIGH ***
Free T4 (fT4):       0.7 ng/dL     [Ref: 0.8-1.8]    *** LOW ***
Free T3 (fT3):       2.1 pg/mL     [Ref: 2.3-4.2]    *** LOW ***
Total T4:            5.2 mcg/dL    [Ref: 5.0-12.0]   BORDERLINE LOW
Anti-TPO Antibody:   842 IU/mL     [Ref: <35]         *** HIGHLY ELEVATED ***
Anti-Thyroglobulin: 220 IU/mL      [Ref: <20]         *** HIGH ***
Thyroglobulin:       28 ng/mL      [Ref: 1.5-38.5]   NORMAL

CLINICAL INTERPRETATION:
Pattern of elevated TSH with low fT4/fT3 and markedly elevated anti-TPO antibodies
(842 IU/mL) is diagnostic of primary hypothyroidism due to Hashimoto's thyroiditis
(autoimmune thyroiditis). The elevated anti-thyroglobulin further supports autoimmune
etiology. Patient may present with fatigue, weight gain, cold intolerance, constipation,
dry skin, and cognitive slowing.

RECOMMENDATIONS:
1. Initiate levothyroxine therapy (start 50 mcg/day, adjust based on weight/age)
2. Recheck TSH and fT4 in 6-8 weeks after initiating therapy
3. Target TSH: 0.5-2.5 mIU/L for symptom relief
4. Thyroid ultrasound to assess for nodules/goiter
5. Screen for other autoimmune conditions (celiac, type 1 diabetes, Addison's)
6. Bone density screening if prolonged hypothyroidism suspected
    """,
}

HEART_REPORT = {
    "id": "doc-heart-001",
    "category": "clinician",
    "subcategory": "Cardiac",
    "patient_id": "PT-1006",
    "patient_name": "Robert Johnson",
    "date": "2025-04-10",
    "ordering_physician": "Dr. Alan Carter",
    "title": "Cardiac Biomarker Panel - Robert Johnson",
    "content": """
CARDIAC BIOMARKER PANEL - LABORATORY REPORT

Patient: Robert Johnson | DOB: 1955-12-08 | MRN: MRN-1006
Date: 2025-04-10 | Ordering Physician: Dr. Alan Carter

RESULTS WITH REFERENCE RANGES:
-------------------------------------------
Troponin I (High Sensitivity):   0.08 ng/mL    [Ref: <0.04]  *** HIGH ***
CK-MB:                           18 U/L         [Ref: 0-5]    *** HIGH ***
BNP (Brain Natriuretic Peptide): 890 pg/mL      [Ref: <100]   *** HIGH ***
CRP (hs-CRP):                    8.2 mg/L       [Ref: <3.0]   *** HIGH ***
LDH:                             320 U/L        [Ref: 140-280] HIGH
Total Cholesterol:               242 mg/dL      [Ref: <200]   *** HIGH ***
LDL Cholesterol:                 168 mg/dL      [Ref: <130]   *** HIGH ***
HDL Cholesterol:                  38 mg/dL      [Ref: >40]    *** LOW ***
Triglycerides:                   285 mg/dL      [Ref: <150]   *** HIGH ***
Homocysteine:                     18 mcmol/L    [Ref: <15]    HIGH

CLINICAL INTERPRETATION:
URGENT: Elevated troponin I (0.08, >2x upper limit) with elevated CK-MB in a 69-year-old
male is highly suspicious for acute myocardial injury/NSTEMI. Markedly elevated BNP (890)
suggests significant cardiac dysfunction and heart failure. Elevated inflammatory markers
(CRP 8.2) and dyslipidemia (high LDL, low HDL, high triglycerides) represent significant
cardiovascular risk factors.

URGENT RECOMMENDATIONS:
1. IMMEDIATE cardiology consultation - rule out NSTEMI/ACS
2. Serial troponin measurements every 3-6 hours
3. 12-lead ECG immediately
4. Echocardiogram for wall motion assessment
5. Consider catheterization laboratory activation if clinical picture warrants
6. Antiplatelet therapy initiation per ACS protocol
7. Statin therapy for dyslipidemia management
    """,
}

BMI_REPORT = {
    "id": "doc-bmi-001",
    "category": "clinician",
    "subcategory": "BMI",
    "patient_id": "PT-1007",
    "patient_name": "Patricia Lee",
    "date": "2025-03-25",
    "ordering_physician": "Dr. Nancy Wilson",
    "title": "Metabolic & BMI Assessment - Patricia Lee",
    "content": """
METABOLIC & BMI ASSESSMENT

Patient: Patricia Lee | DOB: 1975-04-17 | MRN: MRN-1007
Date: 2025-03-25 | Physician: Dr. Nancy Wilson

ANTHROPOMETRIC MEASUREMENTS:
-------------------------------------------
Height:              5'4" (162.6 cm)
Weight:              198 lbs (89.8 kg)
BMI:                 34.0 kg/m²   [Classification: OBESE Class I]
Waist Circumference: 38 inches    [Ref: <35 inches for women]  *** HIGH ***
Hip Circumference:   44 inches
Waist-to-Hip Ratio:  0.86         [Risk: >0.85 for women]      *** HIGH ***
Body Fat %:          41.2%        [Ref: 25-31% for age/sex]    *** HIGH ***

METABOLIC PANEL:
-------------------------------------------
Fasting Glucose:     118 mg/dL    [Ref: 70-99]     *** ELEVATED - PREDIABETES ***
HbA1c:               6.1%         [Ref: <5.7%]     *** ELEVATED - PREDIABETES ***
Fasting Insulin:     22 mIU/L     [Ref: 2-19]      *** HIGH - INSULIN RESISTANCE ***
HOMA-IR:             6.4          [Ref: <2.0]       *** HIGH ***
Triglycerides:       198 mg/dL    [Ref: <150]       HIGH
HDL:                  42 mg/dL    [Ref: >50 women]  LOW
Blood Pressure:      138/88 mmHg  [Ref: <130/80]   *** STAGE 1 HYPERTENSION ***

CLINICAL INTERPRETATION:
Patient meets 4 of 5 criteria for Metabolic Syndrome (abdominal obesity, prediabetes,
hypertriglyceridemia, low HDL, hypertension). High HOMA-IR indicates significant insulin
resistance. Weight loss of 5-10% of body weight can substantially reduce metabolic risk.

RECOMMENDATIONS:
1. Intensive lifestyle intervention (diet + exercise program)
2. Metformin consideration for diabetes prevention
3. Antihypertensive therapy evaluation
4. Nutritionist/dietitian referral
5. Set weight loss goal: 10 lbs over 3 months initially
6. Repeat metabolic panel in 3 months
    """,
}

CBC_NORMAL_REPORT = {
    "id": "doc-cbc-003",
    "category": "clinician",
    "subcategory": "CBC",
    "patient_id": "PT-1008",
    "patient_name": "Thomas Garcia",
    "date": "2025-04-15",
    "ordering_physician": "Dr. Sarah Mitchell",
    "title": "Complete Blood Count - Thomas Garcia (Normal)",
    "content": """
COMPLETE BLOOD COUNT (CBC) - LABORATORY REPORT

Patient: Thomas Garcia | DOB: 1990-02-28 | MRN: MRN-1008
Date: 2025-04-15 | Ordering Physician: Dr. Sarah Mitchell

RESULTS WITH REFERENCE RANGES:
-------------------------------------------
WBC:          7.8 x10^9/L    [Ref: 4.5-11.0]   NORMAL
RBC:          5.2 x10^12/L   [Ref: 4.5-5.5]    NORMAL
Hemoglobin:  15.6 g/dL       [Ref: 13.5-17.5]  NORMAL
Hematocrit:  46%             [Ref: 41-53%]      NORMAL
MCV:          90 fL           [Ref: 80-100]      NORMAL
MCH:          30 pg           [Ref: 27-33]       NORMAL
MCHC:         34 g/dL         [Ref: 32-36]       NORMAL
Platelets:   275 x10^9/L     [Ref: 150-400]     NORMAL
Neutrophils:  60%             [Ref: 50-70%]      NORMAL
Lymphocytes:  30%             [Ref: 20-40%]      NORMAL

CLINICAL INTERPRETATION:
All CBC parameters within normal reference ranges. No evidence of anemia, infection,
or hematologic abnormality. Routine annual wellness panel results are reassuring.

RECOMMENDATIONS:
1. No immediate action required
2. Continue routine health maintenance
3. Repeat CBC annually
    """,
}

LIPID_REPORT = {
    "id": "doc-lipid-001",
    "category": "clinician",
    "subcategory": "Lipid Panel",
    "patient_id": "PT-1009",
    "patient_name": "Barbara White",
    "date": "2025-02-08",
    "ordering_physician": "Dr. Alan Carter",
    "title": "Fasting Lipid Panel - Barbara White",
    "content": """
FASTING LIPID PANEL - LABORATORY REPORT

Patient: Barbara White | DOB: 1962-08-31 | MRN: MRN-1009
Date: 2025-02-08 | Ordering Physician: Dr. Alan Carter (Cardiology)

RESULTS WITH REFERENCE RANGES:
-------------------------------------------
Total Cholesterol:   258 mg/dL    [Ref: <200]          *** HIGH ***
LDL Cholesterol:     182 mg/dL    [Ref: <100 high risk] *** VERY HIGH ***
HDL Cholesterol:      44 mg/dL    [Ref: >50 women]      LOW
Non-HDL Cholesterol: 214 mg/dL    [Ref: <130]           *** HIGH ***
Triglycerides:       162 mg/dL    [Ref: <150]           BORDERLINE HIGH
Total/HDL Ratio:      5.9         [Ref: <5.0]           *** HIGH ***
LDL/HDL Ratio:        4.1         [Ref: <3.5]           HIGH
ApoB:                125 mg/dL    [Ref: <80 for high risk] HIGH
Lp(a):                62 mg/dL    [Ref: <30]            *** HIGH ***

CLINICAL INTERPRETATION:
Significantly elevated LDL and Lp(a) with low HDL represents high atherosclerotic
cardiovascular disease (ASCVD) risk. Patient has a history of type 2 diabetes, making
her a high-risk individual with LDL target <70 mg/dL. Elevated Lp(a) is an independent
risk factor not adequately treated by statins alone.

RECOMMENDATIONS:
1. Initiate high-intensity statin (atorvastatin 40-80mg or rosuvastatin 20-40mg)
2. Consider ezetimibe add-on for additional LDL lowering
3. PCSK9 inhibitor evaluation given elevated Lp(a) and high CV risk
4. Dietary counseling (Mediterranean diet)
5. Repeat lipid panel in 6 weeks after statin initiation
6. 10-year ASCVD risk score calculation
    """,
}

DIABETES_REPORT = {
    "id": "doc-diabetes-001",
    "category": "clinician",
    "subcategory": "Diabetes",
    "patient_id": "PT-1010",
    "patient_name": "George Martinez",
    "date": "2025-04-22",
    "ordering_physician": "Dr. Emily Davis",
    "title": "Diabetes Management Panel - George Martinez",
    "content": """
DIABETES MANAGEMENT PANEL - LABORATORY REPORT

Patient: George Martinez | DOB: 1960-11-15 | MRN: MRN-1010
Date: 2025-04-22 | Ordering Physician: Dr. Emily Davis (Endocrinology)

RESULTS WITH REFERENCE RANGES:
-------------------------------------------
HbA1c:                9.2%         [Ref: <7.0% for DM]     *** HIGH - POOR CONTROL ***
Fasting Glucose:      218 mg/dL    [Ref: 80-130 for DM]    *** HIGH ***
Post-Meal Glucose:    312 mg/dL    [Ref: <180 for DM]      *** HIGH ***
C-Peptide:            0.8 ng/mL    [Ref: 0.8-3.1]          LOW NORMAL
Fasting Insulin:       6 mIU/L     [Ref: 2-19]             NORMAL
Microalbumin/Cr:       48 mg/g     [Ref: <30]              ELEVATED - EARLY NEPHROPATHY
Creatinine:            1.0 mg/dL   [Ref: 0.7-1.3]          NORMAL
eGFR:                 82 mL/min    [Ref: >60]              NORMAL
Retinopathy Screen:   Mild NPDR (per ophthalmology notes)

CLINICAL INTERPRETATION:
HbA1c of 9.2% indicates poor glycemic control over the past 3 months. Patient is a
type 2 diabetic on current regimen of metformin 1000mg BID and sitagliptin 100mg.
Microalbuminuria suggests early diabetic nephropathy requiring intervention. Evidence
of early retinopathy. Risk of progression to overt complications is significant without
improved glycemic control.

RECOMMENDATIONS:
1. Intensify glycemic therapy - add GLP-1 RA (semaglutide) for CV benefit
2. Consider SGLT-2 inhibitor for renoprotective effect (empagliflozin)
3. ACE inhibitor for microalbuminuria (lisinopril 10mg)
4. Annual ophthalmology follow-up for retinopathy
5. Foot examination at every visit
6. Nutritionist referral + diabetes education program
7. Recheck HbA1c in 3 months
    """,
}

# ─── Patient Records ─────────────────────────────────────────────────────────

ASTHMA_RECORD = {
    "id": "doc-patient-001",
    "category": "patient_record",
    "subcategory": "Asthma",
    "patient_id": "PT-2001",
    "patient_name": "Emily Chen",
    "date": "2025-03-18",
    "title": "Asthma Management Record - Emily Chen",
    "content": """
ASTHMA MANAGEMENT RECORD

Patient: Emily Chen | DOB: 2005-08-10 | MRN: MRN-2001
Age: 19 years | Primary Care: Dr. Karen Lee

DIAGNOSIS: Moderate Persistent Asthma (ICD-10: J45.40)
Diagnosed: 2015 (Age 10)

CURRENT MEDICATIONS:
1. Fluticasone/Salmeterol (Advair) 250/50 mcg - 1 puff BID (controller)
2. Albuterol (ProAir) 90 mcg - 2 puffs PRN rescue (max 4x/day)
3. Montelukast 10 mg - once daily at bedtime
ALLERGIES: Aspirin (mild bronchospasm), Pet dander (triggers)

PEAK FLOW MONITORING:
Personal Best: 420 L/min
Current: 310 L/min (74% of personal best - YELLOW ZONE)
Current trend: Declining over past 2 weeks

SYMPTOM LOG:
- Nighttime symptoms: 3x/week (exceeds moderate persistent threshold)
- Rescue inhaler use: 6x this week (increased from baseline of 2x/week)
- Activity limitation: Cannot complete gym class without dyspnea
- Recent triggers: Pollen season, cold air, exercise

RECENT VISIT NOTES:
Patient presents with worsening asthma control. Physical exam reveals bilateral
expiratory wheezing. O2 sat 96% on room air. No accessory muscle use. Mild
intercostal retractions noted.

SPIROMETRY (2025-03-18):
FEV1: 1.85 L (68% predicted) *** LOW ***
FVC: 2.62 L (88% predicted) NORMAL
FEV1/FVC: 0.71 *** BELOW 0.75 - OBSTRUCTIVE PATTERN ***
Post-bronchodilator FEV1: 2.18 L (12% improvement - significant)

MANAGEMENT PLAN:
1. Step up therapy: Add medium-dose ICS (increase Advair to 500/50)
2. Short course oral prednisolone 40mg x 5 days
3. Allergen avoidance counseling (especially pet dander and pollen)
4. Asthma action plan updated
5. Follow-up in 4 weeks or sooner if not improving
6. Referral to pulmonology if inadequate response to step-up therapy
    """,
}

DISCHARGE_SUMMARY = {
    "id": "doc-patient-002",
    "category": "patient_record",
    "subcategory": "Discharge Summary",
    "patient_id": "PT-2002",
    "patient_name": "Frank Thompson",
    "date": "2025-04-05",
    "title": "Hospital Discharge Summary - Frank Thompson",
    "content": """
HOSPITAL DISCHARGE SUMMARY

Patient: Frank Thompson | DOB: 1948-02-14 | MRN: MRN-2002
Admission Date: 2025-03-29 | Discharge Date: 2025-04-05
Attending Physician: Dr. James Wilson (Cardiology)
Discharge Disposition: Home with Home Health Services

ADMITTING DIAGNOSIS: Acute Decompensated Heart Failure (ADHF)
DISCHARGE DIAGNOSES:
1. Acute Decompensated Heart Failure (HFrEF, EF 30%)
2. Type 2 Diabetes Mellitus - uncontrolled
3. Hypertension
4. Chronic Kidney Disease Stage 3a
5. Atrial Fibrillation - chronic, rate-controlled

HOSPITAL COURSE:
Patient presented with 3-day history of progressive dyspnea, bilateral leg edema,
and 8 lb weight gain. BNP on admission: 2,840 pg/mL. Chest X-ray showed bilateral
pulmonary vascular congestion and cardiomegaly. Echocardiogram confirmed EF 30%
(down from 45% one year ago).

TREATMENT PROVIDED:
- IV Furosemide 40mg BID with net fluid removal of 6.2 kg
- Uptitration of carvedilol from 6.25mg to 12.5mg BID
- Sacubitril/Valsartan (Entresto) initiated 24/26mg BID
- Spironolactone 25mg daily added
- SGLT-2 inhibitor (Dapagliflozin 10mg) initiated for HF benefit
- Anticoagulation with apixaban continued for AF

DISCHARGE MEDICATIONS:
1. Furosemide 40mg oral daily
2. Carvedilol 12.5mg BID
3. Sacubitril/Valsartan (Entresto) 24/26mg BID
4. Spironolactone 25mg daily
5. Dapagliflozin 10mg daily
6. Apixaban 5mg BID
7. Atorvastatin 40mg nightly
8. Metformin 1000mg BID (HOLD if contrast study needed)

DISCHARGE BNP: 620 pg/mL (78% reduction from admission)
DISCHARGE WEIGHT: 82.4 kg (goal weight established)

FOLLOW-UP PLAN:
1. Cardiology clinic in 1 week (Dr. Wilson)
2. Heart failure disease management program enrollment
3. Daily weight monitoring - call if >2 lb gain in 24 hrs or >5 lb in week
4. Home health nurse visits x 3/week for first 2 weeks
5. BMP and BNP in 2 weeks
6. Primary care in 2 weeks for diabetes management
    """,
}

# ─── Allergy Records ──────────────────────────────────────────────────────────

FOOD_ALLERGY_PEANUT = {
    "id": "doc-allergy-food-001",
    "category": "allergy",
    "subcategory": "Food-Peanut",
    "patient_id": "PT-3001",
    "patient_name": "Olivia Brown",
    "date": "2025-01-10",
    "title": "Peanut Allergy Assessment - Olivia Brown",
    "content": """
FOOD ALLERGY ASSESSMENT - PEANUT

Patient: Olivia Brown | DOB: 2010-05-22 | MRN: MRN-3001
Age: 14 years | Allergist: Dr. Jennifer Ross

ALLERGEN: Peanut (Arachis hypogaea)
ALLERGY SEVERITY: SEVERE (Grade 4/5)
IgE-Mediated: YES

SPECIFIC IgE RESULTS:
Peanut specific IgE:    68.5 kU/L    [Class 5 - Very High]
Ara h 1 (storage):      45.2 kU/L    *** PRIMARY SENSITIZATION ***
Ara h 2 (storage):      52.8 kU/L    *** PRIMARY SENSITIZATION - HIGH RISK ***
Ara h 3 (storage):      28.4 kU/L    HIGH
Ara h 8 (PR-10):         4.2 kU/L    Moderate
Tree nut panel: Walnut 12.4, Cashew 8.6, Almond 3.2 (co-sensitization noted)

CLINICAL HISTORY OF REACTIONS:
Previous reactions include:
1. Age 8: Accidental ingestion - hives, vomiting, throat tightening (anaphylaxis) - ER visit
2. Age 11: Trace exposure via shared utensil - urticaria and mild lip angioedema
3. Age 13: Kissing contact - perioral urticaria

CROSS-REACTIVITIES:
- Tree nuts (walnut, cashew, almond): HIGH cross-reactivity risk
- Lupine seeds: Moderate cross-reactivity
- Other legumes (soy, lentils, peas): Low but present risk
- Note: Ara h 2 positivity predictive of systemic reactions on exposure

CONTRAINDICATIONS:
- All peanut-containing products (oils, butters, flours, sauces)
- Products manufactured in facilities sharing equipment with peanuts
- Ethnic cuisines with high peanut use (Thai, Indonesian, West African, Mexican mole)

EMERGENCY PROTOCOL - ANAPHYLAXIS PLAN:
MILD REACTION (hives, itching only): Cetirizine 10mg oral
MODERATE REACTION (vomiting, widespread hives): Epinephrine 0.3mg IM immediately
SEVERE REACTION (any throat tightening, difficulty breathing): EPINEPHRINE AUTOINJECTOR (0.3mg IM thigh) IMMEDIATELY, call 911
- Patient carries 2x EpiPen 0.3mg at all times
- Medical alert bracelet: Peanut anaphylaxis
- School nurse informed; anaphylaxis action plan on file

CURRENT MANAGEMENT:
1. Strict peanut avoidance
2. EpiPen 0.3mg x2 prescribed (1 at home, 1 in school bag)
3. Cetirizine 10mg PRN for mild reactions
4. Annual review with allergist
5. Discussion of peanut oral immunotherapy (OIT) for desensitization
    """,
}

FOOD_ALLERGY_WHEAT = {
    "id": "doc-allergy-food-002",
    "category": "allergy",
    "subcategory": "Food-Wheat",
    "patient_id": "PT-3002",
    "patient_name": "Nathan Collins",
    "date": "2025-02-14",
    "title": "Wheat/Gluten Allergy Assessment - Nathan Collins",
    "content": """
FOOD ALLERGY ASSESSMENT - WHEAT

Patient: Nathan Collins | DOB: 1988-09-03 | MRN: MRN-3002
Allergist: Dr. Jennifer Ross

ALLERGEN: Wheat (Triticum aestivum)
ALLERGY SEVERITY: MODERATE (Grade 3/5)
IgE-Mediated: YES (confirmed by skin prick test and serology)

SPECIFIC IgE RESULTS:
Wheat specific IgE:     22.4 kU/L    [Class 4 - High]
Omega-5 gliadin (WDEIA): 18.6 kU/L  *** WHEAT-DEPENDENT EXERCISE-INDUCED ANAPHYLAXIS ***
Alpha/beta gliadin:      15.2 kU/L
Tri a 14 (LTP):           8.4 kU/L
Note: Anti-tissue transglutaminase IgA: NEGATIVE (celiac disease ruled out)

CLINICAL PRESENTATION:
Patient experiences urticaria and GI symptoms (cramping, diarrhea) within 2 hours of
wheat ingestion. Has had 2 episodes of anaphylaxis following wheat ingestion combined
with exercise (wheat-dependent exercise-induced anaphylaxis - WDEIA).

CONTRAINDICATED FOODS:
- Bread, pasta, cereals, crackers, cookies, cakes
- Beer, ale (barley wheat cross-reaction)
- Soy sauce (often contains wheat)
- Seitan (pure wheat gluten)
- Many processed foods (check labels for wheat, modified food starch)

SAFE ALTERNATIVES:
- Rice, quinoa, corn, potato, tapioca, buckwheat, oats (if certified gluten-free)
- Gluten-free certified products

EMERGENCY PROTOCOL:
Avoid exercise 2-4 hours after any wheat exposure
EpiPen 0.3mg x2 prescribed
Antihistamine (loratadine 10mg) for mild reactions
    """,
}

FOOD_ALLERGY_FISH = {
    "id": "doc-allergy-food-003",
    "category": "allergy",
    "subcategory": "Food-Fish",
    "patient_id": "PT-3003",
    "patient_name": "Grace Kim",
    "date": "2025-03-22",
    "title": "Fish Allergy Assessment - Grace Kim",
    "content": """
FOOD ALLERGY ASSESSMENT - FISH

Patient: Grace Kim | DOB: 1995-01-17 | MRN: MRN-3003
Allergist: Dr. Jennifer Ross

ALLERGEN: Finned Fish (multiple species)
SEVERITY: MODERATE-SEVERE (Grade 3-4)

SPECIFIC IgE RESULTS:
Codfish (Gad c 1 - parvalbumin): 38.2 kU/L  *** HIGH ***
Salmon:  22.4 kU/L
Tuna:    18.6 kU/L
Halibut: 15.2 kU/L
Shrimp:   4.2 kU/L (shellfish - note possible cross-reactivity)

REACTIONS DOCUMENTED:
- Urticaria within 30 min of ingestion
- Angioedema (lip and tongue swelling)
- Vomiting and abdominal cramping
- One episode: Laryngospasm (stridor) requiring epinephrine in ER

CROSS-REACTIVITIES:
- Cross-reactivity between finned fish species is HIGH (parvalbumin is pan-allergen)
- If allergic to one fish, avoid ALL finned fish
- Shellfish: separate allergen (tropomyosin) but co-sensitization common
- Fishy odors during cooking may trigger mild reactions (airborne parvalbumin)

CONTRAINDICATIONS:
- All finned fish (cod, salmon, tuna, tilapia, catfish, bass, etc.)
- Fish sauce, Worcester sauce, Caesar dressing, bouillabaisse
- Surimi (imitation crab), anchovy paste
- Supplements containing fish oil/Omega-3 from fish (use algae-based alternatives)

EMERGENCY PROTOCOL:
EpiPen 0.3mg x2 prescribed
Avoid fish-cooking environments if possible
Inform restaurants of severe fish allergy
    """,
}

FOOD_ALLERGY_SOY = {
    "id": "doc-allergy-food-004",
    "category": "allergy",
    "subcategory": "Food-Soy",
    "patient_id": "PT-3004",
    "patient_name": "Lisa Park",
    "date": "2025-04-08",
    "title": "Soy Allergy Assessment - Lisa Park",
    "content": """
FOOD ALLERGY ASSESSMENT - SOY

Patient: Lisa Park | DOB: 2002-06-14 | MRN: MRN-3004
Allergist: Dr. David Nakamura

ALLERGEN: Soy (Glycine max)
SEVERITY: MILD-MODERATE (Grade 2/5)

SPECIFIC IgE: 12.8 kU/L (Class 3)
Gly m 4 (PR-10): 10.2 kU/L (birch pollen cross-reactive - oral allergy syndrome component)
Gly m 5 (storage protein): 6.4 kU/L

REACTIONS: Oral tingling, mild urticaria, occasional GI cramping within 1 hour

CONTRAINDICATED: Soy milk, tofu, edamame, tempeh, miso, soy sauce, soy protein isolate
SAFER OPTIONS: Highly refined soy oil (often tolerated), soy lecithin (usually tolerated)
ALTERNATIVES: Oat milk, almond milk (if no tree nut allergy), coconut milk, rice milk

NOTE: Soy allergy in older children/adults is often outgrown; consider supervised challenge annually.
    """,
}

FOOD_ALLERGY_MILK = {
    "id": "doc-allergy-food-005",
    "category": "allergy",
    "subcategory": "Food-Milk",
    "patient_id": "PT-3005",
    "patient_name": "Tom Brady Jr.",
    "date": "2025-02-28",
    "title": "Cow's Milk Allergy Assessment",
    "content": """
FOOD ALLERGY ASSESSMENT - COW'S MILK

Patient: Tom Brady Jr. | DOB: 2019-08-22 | MRN: MRN-3005
Age: 5 years | Allergist: Dr. Jennifer Ross

ALLERGEN: Cow's Milk Proteins
SEVERITY: MODERATE (Grade 3/5) IgE-mediated

SPECIFIC IgE:
Milk total: 24.6 kU/L (Class 4)
Alpha-lactalbumin: 18.4 kU/L
Beta-lactoglobulin: 22.1 kU/L
Casein: 16.8 kU/L *** High casein = less likely to tolerate baked milk ***

REACTIONS: Urticaria, vomiting within 20 minutes. One anaphylactic episode at age 3.

CROSS-REACTIVITIES:
- Goat milk: ~90% cross-reactivity (do NOT substitute)
- Sheep milk: ~90% cross-reactivity
- Beef: ~10% cross-reactivity (usually tolerated)
- Soy: separate allergen but often co-existent in infants

CONTRAINDICATED: All cow's milk products, cheese, yogurt, butter, cream, casein, whey,
milk powder, lactalbumin, lactoglobulin, milk solids in processed foods

SAFE ALTERNATIVES: Oat milk, rice milk, coconut milk, specialized hypoallergenic formula

EMERGENCY PROTOCOL: EpiPen Jr 0.15mg prescribed. Both parents and daycare trained.
    """,
}

FOOD_ALLERGY_GLUTEN = {
    "id": "doc-allergy-food-006",
    "category": "allergy",
    "subcategory": "Food-Gluten",
    "patient_id": "PT-3006",
    "patient_name": "Anna Williams",
    "date": "2025-01-30",
    "title": "Gluten Intolerance / Non-Celiac Gluten Sensitivity",
    "content": """
GLUTEN SENSITIVITY ASSESSMENT

Patient: Anna Williams | DOB: 1985-12-11 | MRN: MRN-3006
Gastroenterologist: Dr. Paul Stevens

DIAGNOSIS: Non-Celiac Gluten Sensitivity (NCGS)
Note: Celiac disease excluded (anti-tTG IgA negative, duodenal biopsy: normal villi)
Note: Wheat IgE: 1.2 kU/L (Class 1 - not IgE-mediated wheat allergy)

SYMPTOMS TRIGGERED BY GLUTEN:
- Bloating, abdominal pain, diarrhea within 1-3 hours
- Brain fog and fatigue persisting for 24-48 hours
- Headaches and joint pain
- Symptoms resolve completely on strict gluten-free diet

DIETARY GUIDANCE:
Strictly avoid: Wheat, barley, rye, spelt, kamut, farro, triticale
Hidden sources: Malt, brewer's yeast, some oats (cross-contaminated)
Safe grains: Rice, corn, quinoa, buckwheat, certified GF oats, teff, millet, amaranth

NOTE: This is not an IgE-mediated allergy - NO epinephrine required.
Management is strict dietary avoidance only.
Annual reassessment recommended as NCGS may be transient.
    """,
}

# ─── Medication Allergies ────────────────────────────────────────────────────

MED_ALLERGY_IBUPROFEN = {
    "id": "doc-allergy-med-001",
    "category": "allergy",
    "subcategory": "Medication-Ibuprofen",
    "patient_id": "PT-4001",
    "patient_name": "Carlos Mendez",
    "date": "2025-03-15",
    "title": "NSAID/Ibuprofen Allergy - Carlos Mendez",
    "content": """
MEDICATION ALLERGY ASSESSMENT - NSAID/IBUPROFEN

Patient: Carlos Mendez | DOB: 1972-04-25 | MRN: MRN-4001
Allergist: Dr. Margaret Stone

ALLERGEN: Ibuprofen (Advil, Motrin, Nurofen) - NSAID class
SEVERITY: MODERATE-SEVERE (Grade 3-4)
MECHANISM: Non-IgE mediated (COX-1 inhibition causing NSAID hypersensitivity)
CROSS-REACTIVE CLASS: NSAIDs (aspirin-exacerbated disease)

DOCUMENTED REACTIONS:
1. Naproxen 550mg (2018): Generalized urticaria, facial angioedema within 2 hours
2. Ibuprofen 400mg (2020): Urticaria, bronchospasm, hypotension requiring ER treatment
3. Aspirin 81mg (2022): Nasal polyp exacerbation, bronchospasm, rhinorrhea

DIAGNOSIS: Aspirin-Exacerbated Respiratory Disease (AERD) / Samter's Triad
Associated findings: Chronic sinusitis, nasal polyps, moderate asthma

CONTRAINDICATED MEDICATIONS (ALL NSAIDs):
- Ibuprofen (Advil, Motrin)
- Aspirin (all doses including cardiac aspirin)
- Naproxen (Aleve, Naprosyn)
- Diclofenac (Voltaren)
- Indomethacin
- Ketorolac (Toradol)
- Celecoxib (use with extreme caution - can cross-react in AERD)
- Meloxicam (use with caution)

SAFE ALTERNATIVES FOR PAIN:
- Acetaminophen/Paracetamol (Tylenol): SAFE - does not inhibit COX-1
- Tramadol: SAFE (not an NSAID)
- Opioids: Appropriate use for severe pain
- Topical diclofenac: Use with extreme caution, usually avoided

EMERGENCY PROTOCOL:
EpiPen 0.3mg x2 for anaphylactic reactions
Medical alert bracelet: NSAID/ASPIRIN ALLERGY - NO NSAIDs
Inform ALL prescribers and pharmacists of this allergy

PRESCRIBER NOTE: NEVER prescribe any NSAID to this patient.
Check ALL medications for hidden NSAID content (some cold medicines, topical preparations).
    """,
}

MED_ALLERGY_PARACETAMOL = {
    "id": "doc-allergy-med-002",
    "category": "allergy",
    "subcategory": "Medication-Paracetamol",
    "patient_id": "PT-4002",
    "patient_name": "Diana Foster",
    "date": "2025-02-05",
    "title": "Acetaminophen/Paracetamol Allergy - Diana Foster",
    "content": """
MEDICATION ALLERGY ASSESSMENT - ACETAMINOPHEN/PARACETAMOL

Patient: Diana Foster | DOB: 1978-10-30 | MRN: MRN-4002
Allergist: Dr. Margaret Stone

ALLERGEN: Acetaminophen (Tylenol, Paracetamol, APAP)
SEVERITY: MODERATE (Grade 3)
MECHANISM: Non-IgE mediated (likely reactive metabolite-mediated)

DOCUMENTED REACTIONS:
1. Acetaminophen 500mg (2019): Urticaria, pruritus within 1 hour
2. Acetaminophen 1000mg (2021): Widespread urticaria, lip angioedema, mild dyspnea
3. Cold medication containing APAP (2023): Urticaria, facial flushing

IMPORTANT CLINICAL NOTE:
True acetaminophen allergy is rare. Unlike NSAIDs, acetaminophen does not significantly
inhibit COX-1 at therapeutic doses. Cross-reactivity with NSAIDs is NOT expected.
This patient's allergy appears specific to acetaminophen/APAP.

HIDDEN SOURCES OF ACETAMINOPHEN/APAP:
- Most OTC cold/flu medications (NyQuil, DayQuil, TheraFlu)
- Combination opioid preparations (Percocet, Vicodin contain APAP)
- PM sleep aids (Tylenol PM)
- Many prescription pain combinations

SAFE ALTERNATIVES:
- Ibuprofen/NSAIDs: SAFE for this patient (no NSAID allergy documented)
- Naproxen: SAFE
- Tramadol: SAFE (does not contain APAP unless specified as combination)
- Pure opioids without APAP component: SAFE

PRESCRIBER NOTE: Verify ALL combination medications do not contain acetaminophen.
Check ingredients of all OTC recommendations.
    """,
}

MED_ALLERGY_SULFA = {
    "id": "doc-allergy-med-003",
    "category": "allergy",
    "subcategory": "Medication-Sulfa",
    "patient_id": "PT-4003",
    "patient_name": "Kevin O'Brien",
    "date": "2025-04-12",
    "title": "Sulfonamide/Sulfa Drug Allergy - Kevin O'Brien",
    "content": """
MEDICATION ALLERGY ASSESSMENT - SULFONAMIDE ANTIBIOTICS

Patient: Kevin O'Brien | DOB: 1969-07-18 | MRN: MRN-4003
Allergist: Dr. Robert Hayes

ALLERGEN: Sulfonamide antibiotics (Sulfa drugs)
SEVERITY: SEVERE (Grade 4) - Prior Stevens-Johnson Syndrome
MECHANISM: T-cell mediated delayed hypersensitivity + IgE component

DOCUMENTED REACTIONS:
1. Trimethoprim-Sulfamethoxazole (Bactrim DS) 2016:
   - Day 7 of therapy: Widespread erythematous rash, mucous membrane involvement
   - Diagnosis: Stevens-Johnson Syndrome (SJS) - hospitalized 12 days
   - Treatment: IV methylprednisolone, wound care, ophthalmic consultation
   - Outcome: Full recovery, no permanent sequelae

CRITICALLY CONTRAINDICATED MEDICATIONS:
- Trimethoprim-Sulfamethoxazole (TMP-SMX, Bactrim, Septra)
- Sulfadiazine
- Sulfasalazine
- Dapsone (contains sulfonamide moiety)

POSSIBLE CROSS-REACTIVITY (Use with Extreme Caution):
The "sulfa allergy cross-reactivity" is a complex topic:
- Non-antibiotic sulfonamides: Furosemide, hydrochlorothiazide, celecoxib,
  acetazolamide - cross-reactivity is RARE but documented; use with caution
- The arylamine N4 position (present in sulfonamide antibiotics) is responsible for
  most severe reactions; non-antibiotic sulfonamides lack this group
- Clinical judgment required; if must use, premedication protocol and close monitoring

SAFE ANTIBIOTIC ALTERNATIVES FOR UTI/PCP:
- Nitrofurantoin (UTI)
- Ciprofloxacin/fluoroquinolones
- Cephalosporins (no cross-reactivity)
- Penicillins (if not allergic)
- For PCP prophylaxis: Atovaquone or Dapsone (NOTE: dapsone is sulfonamide - avoid)
  → Use Atovaquone for PCP prophylaxis in this patient

MEDICAL ALERT: SJS HISTORY - SULFA ALLERGY. ALL prescribers must be aware.
This is a LIFE-THREATENING documented drug reaction.
    """,
}

# ─── Environment Allergies ────────────────────────────────────────────────────

ENV_ALLERGY_DUSTMITE = {
    "id": "doc-allergy-env-001",
    "category": "allergy",
    "subcategory": "Environment-DustMite",
    "patient_id": "PT-5001",
    "patient_name": "Ashley Turner",
    "date": "2025-01-22",
    "title": "House Dust Mite Allergy - Ashley Turner",
    "content": """
ENVIRONMENTAL ALLERGY ASSESSMENT - HOUSE DUST MITE

Patient: Ashley Turner | DOB: 1990-03-08 | MRN: MRN-5001
Allergist: Dr. Karen Webb

ALLERGEN: House Dust Mite (Dermatophagoides pteronyssinus & farinae)
SEVERITY: MODERATE-SEVERE (Grade 3-4)

SPT (Skin Prick Test): D. pteronyssinus: 8mm wheal (strongly positive)
Specific IgE: Der p 1: 42.6 kU/L; Der p 2: 28.4 kU/L; Der f 1: 38.2 kU/L

SYMPTOMS (perennial, worse in bedroom/morning):
- Persistent allergic rhinitis (sneezing, nasal congestion, postnasal drip)
- Allergic conjunctivitis (itchy, red eyes)
- Asthma exacerbations triggered by dust mite exposure
- Atopic dermatitis flares

AVOIDANCE MEASURES:
1. Allergen-proof mattress and pillow covers (zippered, impermeable)
2. Wash bedding weekly in hot water (60°C/140°F minimum)
3. Remove carpet in bedroom; use hard flooring if possible
4. HEPA air purifier in bedroom
5. Reduce indoor humidity to <50% (dust mites thrive in high humidity)
6. Regular damp dusting (dry dusting disperses allergens)

TREATMENT:
1. Daily intranasal corticosteroid (mometasone 2 sprays each nostril)
2. Antihistamine (cetirizine 10mg daily)
3. Allergen immunotherapy (SCIT) - on monthly maintenance dose
4. Asthma preventer inhaler (budesonide/formoterol 160/4.5) BID
    """,
}

ENV_ALLERGY_POLLEN = {
    "id": "doc-allergy-env-002",
    "category": "allergy",
    "subcategory": "Environment-Pollen",
    "patient_id": "PT-5002",
    "patient_name": "Brian Scott",
    "date": "2025-03-01",
    "title": "Pollen (Seasonal) Allergy - Brian Scott",
    "content": """
ENVIRONMENTAL ALLERGY ASSESSMENT - POLLEN (SEASONAL)

Patient: Brian Scott | DOB: 1983-11-29 | MRN: MRN-5002
Allergist: Dr. Karen Webb

ALLERGEN: Multiple pollen species (seasonal allergic rhinoconjunctivitis)
SEVERITY: MODERATE (Grade 3)

SPT RESULTS:
Tree Pollen:
- Birch: 12mm *** PRIMARY SENSITIZER ***
- Oak: 8mm - HIGH
- Cedar/Juniper: 6mm - MODERATE
Grass Pollen:
- Timothy grass: 10mm *** HIGH ***
- Bermuda grass: 8mm - HIGH
Weed Pollen:
- Ragweed (Ambrosia): 14mm *** PRIMARY SENSITIZER ***
- Mugwort: 6mm - MODERATE

Specific IgE: Birch: 52.4 kU/L; Ragweed: 48.6 kU/L; Timothy: 36.2 kU/L

SEASON AFFECTED: February-October (high sensitivity almost year-round)
ORAL ALLERGY SYNDROME: Present - react to raw apple, pear, peach, cherry (Bet v 1 cross-reactivity)

MANAGEMENT:
1. Intranasal fluticasone 2 sprays BID starting 2 weeks before season
2. Oral antihistamine (fexofenadine 180mg daily during season)
3. Olopatadine eye drops 0.2% daily for conjunctivitis
4. Monitor pollen counts; limit outdoor activity on high-pollen days
5. Sublingual immunotherapy (SLIT) tablets - birch and grass tablets initiated
    """,
}

ENV_ALLERGY_PET = {
    "id": "doc-allergy-env-003",
    "category": "allergy",
    "subcategory": "Environment-PetDander",
    "patient_id": "PT-5003",
    "patient_name": "Michelle Clark",
    "date": "2025-02-18",
    "title": "Cat/Dog Dander Allergy - Michelle Clark",
    "content": """
ENVIRONMENTAL ALLERGY ASSESSMENT - PET DANDER

Patient: Michelle Clark | DOB: 1977-08-05 | MRN: MRN-5003
Allergist: Dr. David Nakamura

ALLERGEN: Cat and Dog dander
SEVERITY: SEVERE (Cat), MODERATE (Dog)

SPT: Cat: 15mm; Dog: 9mm
IgE: Fel d 1 (cat): 88.4 kU/L *** HIGHLY SENSITIZED ***; Can f 1 (dog): 24.6 kU/L

REACTIONS ON EXPOSURE:
- Immediate onset (<10 min) sneezing, rhinorrhea, conjunctivitis
- Severe asthma exacerbation triggered by cat visits
- Urticaria on skin contact with cats
- Symptoms persist 4-6 hours after leaving cat environment (Fel d 1 remains airborne)

NOTE: Cat allergen (Fel d 1) is extremely sticky and remains on clothing/hair for hours.
Second-hand exposure (via cat owners' clothing) can trigger symptoms.

MANAGEMENT:
1. Remove cats from home (primary recommendation - patient has cat; counseled on rehoming)
2. If pet kept: HEPA filter, pet from bedroom, regular bathing of pet (limited efficacy)
3. High-dose intranasal steroid (fluticasone furoate)
4. Montelukast + antihistamine combination
5. Asthma management: medium-high dose ICS
6. Subcutaneous immunotherapy (SCIT) - initiated; reducing symptoms over time
    """,
}

ENV_ALLERGY_COCKROACH = {
    "id": "doc-allergy-env-004",
    "category": "allergy",
    "subcategory": "Environment-Cockroach",
    "patient_id": "PT-5004",
    "patient_name": "Jerome Williams",
    "date": "2025-04-20",
    "title": "Cockroach Allergen Sensitivity - Jerome Williams",
    "content": """
ENVIRONMENTAL ALLERGY ASSESSMENT - COCKROACH

Patient: Jerome Williams | DOB: 2004-01-30 | MRN: MRN-5004
Allergist: Dr. Karen Webb

ALLERGEN: German Cockroach (Blattella germanica)
SEVERITY: MODERATE-SEVERE (Grade 3)

SPT: Cockroach: 11mm - strongly positive
IgE: Bla g 2: 38.6 kU/L; Bla g 5: 22.4 kU/L

CLINICAL SIGNIFICANCE: Cockroach allergy is strongly associated with urban asthma
morbidity, particularly in inner-city pediatric populations.

IMPACT ON ASTHMA:
Patient has moderate persistent asthma (FEV1 70% predicted) with frequent exacerbations.
Cockroach sensitization identified as primary trigger. Apartment building known to have
cockroach infestation.

ENVIRONMENTAL CONTROL:
1. Pest management: Professional extermination (non-spray methods if possible)
2. Store food in sealed containers
3. Fix water leaks (cockroaches seek moisture)
4. Seal cracks and gaps in walls, floors
5. HEPA vacuum regularly
6. Allergen-proof mattress/pillow covers (cockroach allergen in dust)

TREATMENT:
1. Budesonide/formoterol 160/4.5 BID (controller)
2. Albuterol PRN rescue inhaler
3. Intranasal corticosteroid for rhinitis
4. Referral to housing assistance program for environmental remediation
    """,
}

# ─── Skin Allergies ───────────────────────────────────────────────────────────

SKIN_ALLERGY_ATOPIC = {
    "id": "doc-allergy-skin-001",
    "category": "allergy",
    "subcategory": "Skin-AtopicDermatitis",
    "patient_id": "PT-6001",
    "patient_name": "Sophie Adams",
    "date": "2025-03-10",
    "title": "Atopic Dermatitis Assessment - Sophie Adams",
    "content": """
DERMATOLOGY ASSESSMENT - ATOPIC DERMATITIS (ECZEMA)

Patient: Sophie Adams | DOB: 2016-04-12 | MRN: MRN-6001
Age: 8 years | Dermatologist: Dr. Rebecca Lane

DIAGNOSIS: Moderate-Severe Atopic Dermatitis (ICD-10: L20.9)
EASI Score: 28.4/72 (Moderate-Severe)
IGA Score: 3 (Moderate)
SCORAD: 52/103 (Moderate)

AFFECTED AREAS:
- Antecubital fossa (elbow creases): bilateral - ACTIVE FLARE
- Popliteal fossa (knee creases): bilateral - CHRONIC lichenification
- Neck and face: intermittent
- Trunk: scattered patches

ASSOCIATED ATOPIC CONDITIONS (Atopic March):
- Food allergy: Egg (resolved), Milk (low level sensitization)
- Allergic rhinitis: Dust mite primary trigger
- Asthma: Mild intermittent

TRIGGER FACTORS:
Heat, sweating, wool clothing, synthetic fabrics, fragranced products, stress,
viral infections, certain foods (egg during flares)

CURRENT TREATMENT REGIMEN:
1. Topical fluticasone 0.05% cream - BID during flares (thin layer to affected areas)
2. Tacrolimus 0.03% ointment - maintenance BID on face/sensitive areas
3. Ceramide-based emollient (CeraVe) - liberally BID minimum (wet dressing technique during flares)
4. Oral cetirizine 5mg at bedtime for pruritus
5. Bleach baths: 0.005% (1 tsp bleach per gallon) twice weekly to reduce S. aureus colonization

ESCALATION CONSIDERATIONS:
If inadequate control with topical therapy:
- Dupilumab (Dupixent) - FDA approved age 6+; discuss with family
- Phototherapy (NB-UVB) - option for extensive disease
    """,
}

SKIN_ALLERGY_CONTACT = {
    "id": "doc-allergy-skin-002",
    "category": "allergy",
    "subcategory": "Skin-ContactDermatitis",
    "patient_id": "PT-6002",
    "patient_name": "Richard Morgan",
    "date": "2025-01-25",
    "title": "Allergic Contact Dermatitis - Nickel & Fragrance - Richard Morgan",
    "content": """
DERMATOLOGY ASSESSMENT - ALLERGIC CONTACT DERMATITIS

Patient: Richard Morgan | DOB: 1987-05-16 | MRN: MRN-6002
Dermatologist: Dr. Rebecca Lane

DIAGNOSIS: Allergic Contact Dermatitis (ACD) to multiple allergens

PATCH TESTING RESULTS (TRUE Test + Extended Series):
Nickel sulfate:           ++ POSITIVE (strong reaction, vesicular at D4)
Cobalt chloride:          + POSITIVE (moderate at D4)
Fragrance mix I:          ++ POSITIVE
Balsam of Peru:           + POSITIVE
Formaldehyde:             + POSITIVE
p-Phenylenediamine (PPD): ++ POSITIVE (hair dye primary allergen)
Neomycin sulfate:         + POSITIVE (topical antibiotic allergy)
Preservative mix:         + POSITIVE

CLINICAL PRESENTATION:
- Chronic eczematous rash at belt buckle, watch band, ear piercing sites (nickel)
- Perioral and neck rash after wearing fragranced products
- Severe scalp/hairline/neck reaction after hair dyeing (PPD)
- Rash after applying neomycin-containing antibiotic ointment

ALLERGEN AVOIDANCE GUIDANCE:
Nickel: Avoid costume jewelry, stainless steel alloys, belt buckles with metal, watch bands
Fragrance: Use fragrance-free products exclusively (soap, shampoo, lotion, deodorant)
PPD (Hair dye): Avoid all permanent/semi-permanent hair dyes; henna products may cross-react
Neomycin: Do NOT use Neosporin, triple antibiotic ointment; use mupirocin instead

TREATMENT:
1. Mometasone 0.1% cream BID for active flares (2 weeks max on face)
2. Clobetasol 0.05% for thick/lichenified plaques (hands/body - 2 weeks max)
3. Tacrolimus 0.1% for maintenance on face
4. Strict allergen avoidance is the definitive treatment
    """,
}

SKIN_ALLERGY_URTICARIA = {
    "id": "doc-allergy-skin-003",
    "category": "allergy",
    "subcategory": "Skin-ChronicUrticaria",
    "patient_id": "PT-6003",
    "patient_name": "Victoria Hughes",
    "date": "2025-04-03",
    "title": "Chronic Spontaneous Urticaria - Victoria Hughes",
    "content": """
ALLERGY/IMMUNOLOGY ASSESSMENT - CHRONIC SPONTANEOUS URTICARIA

Patient: Victoria Hughes | DOB: 1971-09-24 | MRN: MRN-6003
Allergist: Dr. Margaret Stone

DIAGNOSIS: Chronic Spontaneous Urticaria (CSU) - Duration >6 weeks
UAS7 Score: 22/42 (Moderate-Severe control issue)

WORKUP:
Total IgE: 180 IU/mL (elevated)
Anti-FcεRIα IgG: Positive (autoimmune CSU subtype)
ANA: 1:80 speckled (borderline)
Thyroid antibodies: Anti-TPO elevated (142 IU/mL)
Basophil activation test: Autologous serum skin test (ASST): POSITIVE

TRIGGERS IDENTIFIED:
Spontaneous (no identifiable trigger): 60% of episodes
Known aggravators: NSAIDs, heat, stress, tight clothing

CONTRAINDICATIONS DUE TO URTICARIA EXACERBATION:
- NSAIDs/Aspirin: Strongly aggravate urticaria (COX-1 inhibition)
- ACE inhibitors: Can cause angioedema independently
- Alcohol: Aggravates symptoms via histamine release

TREATMENT LADDER:
Step 1 (current): Cetirizine 10mg BID (up to 4x standard dose per EAACI guidelines)
Step 2 (add if needed): Montelukast 10mg daily
Step 3 (escalate): Omalizumab (Xolair) 300mg SC every 4 weeks - INDICATED given severity
NOTE: Omalizumab is FDA-approved for CSU; antihistamine-refractory cases

ANGIOEDEMA HISTORY: 2 episodes of lip/tongue angioedema
EpiPen 0.3mg prescribed for angioedema episodes
    """,
}

SKIN_ALLERGY_DRUG_RASH = {
    "id": "doc-allergy-skin-004",
    "category": "allergy",
    "subcategory": "Skin-DrugRash",
    "patient_id": "PT-6004",
    "patient_name": "Mark Davis",
    "date": "2025-03-30",
    "title": "Drug Hypersensitivity Skin Reaction - Amoxicillin - Mark Davis",
    "content": """
ALLERGY ASSESSMENT - DRUG HYPERSENSITIVITY REACTION

Patient: Mark Davis | DOB: 1968-06-03 | MRN: MRN-6004
Allergist: Dr. Robert Hayes

ALLERGEN: Amoxicillin (Penicillin-class antibiotic)
REACTION TYPE: Maculopapular drug exanthem (non-urticarial rash)
SEVERITY: MILD-MODERATE (Grade 2) - Not anaphylaxis

HISTORY:
Patient developed widespread maculopapular rash on day 5 of amoxicillin 875mg BID
for sinusitis. Rash involved trunk and extremities (no mucosal involvement, no urticaria,
no respiratory symptoms, no hypotension). Rash resolved 5 days after drug discontinuation.

IMPORTANT CLINICAL NOTE:
Maculopapular exanthem occurring after 5+ days of penicillin more likely represents:
1. Ampicillin/amoxicillin-specific rash (in EBV mononucleosis - up to 80% rash rate)
   → EBV IgM: POSITIVE at time of reaction (confirmed viral etiology of rash)
2. True IgE-mediated penicillin allergy is LESS LIKELY given delayed, non-urticarial pattern

PENICILLIN SKIN TEST PERFORMED (2025):
Penicilloyl-polylysine (PPL/Pre-Pen): NEGATIVE
Penicillin G minor determinant: NEGATIVE
Amoxicillin intradermal: NEGATIVE
Graded oral challenge: PASSED (amoxicillin 250mg → 500mg → 875mg without reaction)

CONCLUSION:
PENICILLIN ALLERGY LABEL REMOVED - Patient is NOT allergic to penicillin.
Original reaction was likely EBV-related drug exanthem, not true penicillin allergy.
Patient may receive amoxicillin, ampicillin, and all penicillins safely.
Cephalosporins and carbapenems also safe.
    """,
}

# ─── Radiology Reports ────────────────────────────────────────────────────────

XRAY_CHEST = {
    "id": "doc-radiology-001",
    "category": "radiology",
    "subcategory": "X-Ray Chest",
    "patient_id": "PT-7001",
    "patient_name": "William Turner",
    "date": "2025-04-08",
    "ordering_physician": "Dr. Alan Carter",
    "radiologist": "Dr. Jennifer Shaw",
    "title": "Chest X-Ray - William Turner",
    "content": """
RADIOLOGY REPORT - CHEST X-RAY (PA and Lateral)

Patient: William Turner | DOB: 1950-03-15 | MRN: MRN-7001
Date: 2025-04-08
Ordering Physician: Dr. Alan Carter (Cardiology)
Radiologist: Dr. Jennifer Shaw

CLINICAL INDICATION: Dyspnea, suspected heart failure

TECHNIQUE:
PA and lateral chest radiograph obtained in the radiology department.
Technical quality: Adequate.

FINDINGS:

Heart: Cardiomegaly present. Cardiothoracic ratio approximately 0.58 (normal <0.50).
Left ventricular enlargement pattern.

Mediastinum: Superior mediastinum mildly widened. No pneumomediastinum.

Lungs:
- Bilateral perihilar haze and haziness consistent with pulmonary vascular
  congestion/interstitial edema
- Kerley B lines visible in right lower lobe (horizontal lines at lung periphery)
- Small bilateral pleural effusions (right > left), blunting of costophrenic angles
- No focal consolidation, mass, or pneumothorax identified
- Mild vascular redistribution to upper zones (cephalization pattern)

Pleura: Small bilateral pleural effusions as described.

Bones: Mild degenerative changes in thoracic spine. No acute fracture.

IMPRESSION:
1. Moderate cardiomegaly with evidence of pulmonary venous hypertension and interstitial
   pulmonary edema - findings consistent with congestive heart failure/ADHF
2. Small bilateral pleural effusions
3. No pneumonia, pneumothorax, or pulmonary embolism identified on plain film
   (CT-PA recommended if PE suspected)

RECOMMENDATION:
Clinical correlation with BNP, echocardiogram, and response to diuretic therapy.
If respiratory status deteriorates, consider CT chest with contrast.
    """,
}

CT_ABDOMEN = {
    "id": "doc-radiology-002",
    "category": "radiology",
    "subcategory": "CT Abdomen",
    "patient_id": "PT-7002",
    "patient_name": "Sandra Miller",
    "date": "2025-03-28",
    "ordering_physician": "Dr. Paul Stevens",
    "radiologist": "Dr. James Cooper",
    "title": "CT Abdomen & Pelvis - Sandra Miller",
    "content": """
RADIOLOGY REPORT - CT ABDOMEN & PELVIS WITH CONTRAST

Patient: Sandra Miller | DOB: 1965-11-08 | MRN: MRN-7002
Date: 2025-03-28
Ordering Physician: Dr. Paul Stevens (Gastroenterology)
Radiologist: Dr. James Cooper

CLINICAL INDICATION: RUQ pain, elevated liver enzymes, rule out biliary pathology

TECHNIQUE:
Multidetector CT of abdomen and pelvis performed with IV contrast (portal venous phase).
No oral contrast administered. No prior imaging available for comparison.

FINDINGS:

Liver: Mild hepatomegaly. Liver parenchyma shows heterogeneous enhancement.
Intrahepatic bile ducts: No intrahepatic biliary dilation.
No focal hepatic lesion identified.

Gallbladder: Multiple cholelithiasis (gallstones) present, largest measuring 1.8 cm.
Gallbladder wall: Mildly thickened at 4mm (upper normal).
Pericholecystic fluid: Small amount present.
Common bile duct (CBD): Mildly dilated at 9mm (normal <7mm).

Pancreas: Normal size, enhancement, and parenchymal attenuation. No ductal dilation.
No peripancreatic fat stranding.

Spleen: Normal size and attenuation (11.4 cm in craniocaudal dimension).

Kidneys: Bilateral kidneys normal in size and enhancement. No hydronephrosis. No renal calculi.

Bowel: No bowel obstruction. No wall thickening. Incidental mild sigmoid diverticulosis.

Lymph nodes: No significantly enlarged abdominal or pelvic lymph nodes.

Peritoneum/Mesentery: Small volume free fluid in pelvis.

IMPRESSION:
1. Cholelithiasis with mildly thickened gallbladder wall and pericholecystic fluid -
   findings suggest acute/subacute cholecystitis; clinical correlation required
2. Mild common bile duct dilation (9mm) - choledocholithiasis cannot be excluded;
   MRCP recommended for further evaluation
3. Hepatomegaly without focal lesion

RECOMMENDATIONS:
1. Surgical consultation for possible cholecystectomy
2. MRCP for CBD evaluation to exclude choledocholithiasis
3. Gastroenterology follow-up
    """,
}

MRI_BRAIN = {
    "id": "doc-radiology-003",
    "category": "radiology",
    "subcategory": "MRI Brain",
    "patient_id": "PT-7003",
    "patient_name": "Patricia Newman",
    "date": "2025-02-15",
    "ordering_physician": "Dr. Marcus Lee",
    "radiologist": "Dr. Jennifer Shaw",
    "title": "MRI Brain with and without Contrast - Patricia Newman",
    "content": """
RADIOLOGY REPORT - MRI BRAIN WITH AND WITHOUT CONTRAST

Patient: Patricia Newman | DOB: 1962-07-30 | MRN: MRN-7003
Date: 2025-02-15
Ordering Physician: Dr. Marcus Lee (Neurology)
Radiologist: Dr. Jennifer Shaw

CLINICAL INDICATION: New onset seizures, rule out mass lesion or demyelinating disease

TECHNIQUE:
MRI brain performed at 3.0 Tesla. Sequences: T1, T2, FLAIR, DWI, T1 post-contrast,
SWI, 3D MPRAGE. No prior MRI available.

FINDINGS:

Brain parenchyma:
- Right temporal-parietal junction: 2.3 x 1.8 x 2.1 cm ring-enhancing lesion with
  surrounding T2/FLAIR hyperintensity (vasogenic edema). Significant mass effect on
  adjacent sulci. DWI: Restricted diffusion at lesion rim.
- No additional lesions identified.
- No midline shift.
- No hydrocephalus.
- Remaining cortex, basal ganglia, thalami, brainstem, cerebellum: Normal.

White matter: Mild periventricular and subcortical white matter T2 changes, age-appropriate
for 62 years. No acute demyelinating plaques.

Ventricles/CSF: Mild generalized cortical atrophy and sulcal prominence, age-appropriate.
Ventricular system normal in size.

Cranial nerves: No cranial nerve enhancement.

IMPRESSION:
1. CRITICAL FINDING - Right temporal-parietal ring-enhancing lesion (2.3 cm) with
   surrounding vasogenic edema.
   Differential diagnosis (in order of likelihood):
   a. High-grade glioma (GBM) - most likely in this age group
   b. Brain metastasis - single lesion; systemic workup required
   c. Brain abscess - clinical history should be correlated
   d. Tumefactive MS - less likely given age and imaging features

URGENT RECOMMENDATIONS:
1. URGENT neurosurgery consultation for possible biopsy/resection
2. CT chest/abdomen/pelvis to evaluate for primary malignancy (metastasis workup)
3. Dexamethasone for cerebral edema management
4. Anti-epileptic medication optimization
5. MRI spine if considering CNS metastatic disease
    """,
}

XRAY_KNEE = {
    "id": "doc-radiology-004",
    "category": "radiology",
    "subcategory": "X-Ray Knee",
    "patient_id": "PT-7004",
    "patient_name": "Henry Campbell",
    "date": "2025-04-18",
    "ordering_physician": "Dr. Christopher Walsh",
    "radiologist": "Dr. James Cooper",
    "title": "X-Ray Right Knee - Henry Campbell",
    "content": """
RADIOLOGY REPORT - RIGHT KNEE X-RAY (3 VIEWS)

Patient: Henry Campbell | DOB: 1951-06-22 | MRN: MRN-7004
Date: 2025-04-18
Ordering Physician: Dr. Christopher Walsh (Orthopedics)
Radiologist: Dr. James Cooper

CLINICAL INDICATION: Bilateral knee pain, difficulty walking, prior injury

TECHNIQUE:
Right knee: AP, lateral, and Merchant (patellofemoral) views.

FINDINGS:

Joint Space:
- Medial compartment: Moderate to severe joint space narrowing (1.5mm, normal >3mm)
- Lateral compartment: Mild joint space narrowing (2.8mm)
- Patellofemoral compartment: Mild narrowing with lateral patellar tilt

Osteophytes:
- Medial femoral condyle: Large marginal osteophytes
- Medial tibial plateau: Large osteophytes
- Lateral femoral condyle: Moderate osteophytes
- Tibial spines: Prominent

Subchondral bone:
- Medial tibial plateau: Subchondral sclerosis and cystic changes

Alignment: Mild varus alignment (bow-legged, ~4 degrees). This loads the medial compartment.
Soft tissues: No significant joint effusion. No calcification in soft tissues.

Kellgren-Lawrence Grade: Grade 3/4 (moderate-severe OA, medial compartment)

IMPRESSION:
1. Moderate-severe medial compartment osteoarthritis of the right knee (KL Grade 3-4)
2. Mild patellofemoral osteoarthritis
3. Mild varus malalignment

DIFFERENTIAL DIAGNOSES:
1. Primary osteoarthritis (most likely, given age and distribution)
2. Post-traumatic arthritis (if prior injury)

RECOMMENDATIONS:
1. Orthopedic consultation for surgical evaluation (TKR consideration)
2. Physiotherapy, quadriceps strengthening
3. Weight loss counseling (reduces knee joint loading)
4. Intra-articular corticosteroid injection for symptomatic relief
5. MRI if ligamentous/meniscal pathology suspected
    """,
}

ULTRASOUND_THYROID = {
    "id": "doc-radiology-005",
    "category": "radiology",
    "subcategory": "Ultrasound Thyroid",
    "patient_id": "PT-7005",
    "patient_name": "Cynthia Evans",
    "date": "2025-01-14",
    "ordering_physician": "Dr. Emily Davis",
    "radiologist": "Dr. Jennifer Shaw",
    "title": "Thyroid Ultrasound - Cynthia Evans",
    "content": """
RADIOLOGY REPORT - THYROID ULTRASOUND

Patient: Cynthia Evans | DOB: 1978-10-02 | MRN: MRN-7005
Date: 2025-01-14
Ordering Physician: Dr. Emily Davis (Endocrinology)
Radiologist: Dr. Jennifer Shaw

CLINICAL INDICATION: Elevated TSH, known hypothyroidism, nodule evaluation

TECHNIQUE:
High-resolution B-mode and Doppler ultrasound of the thyroid gland.

FINDINGS:

Thyroid Gland:
Size: Right lobe: 4.8 x 1.8 x 2.0 cm. Left lobe: 4.6 x 1.7 x 1.9 cm. Isthmus: 0.4 cm.
Overall: Normal size.
Echogenicity: Diffusely heterogeneous with a coarsened echotexture and decreased
echogenicity bilaterally - consistent with chronic thyroiditis (Hashimoto's pattern).
Vascularity (Doppler): Mildly increased parenchymal vascularity.

Thyroid Nodules:
1. Right lobe - mid-pole (dominant nodule):
   Size: 1.4 x 1.2 x 1.3 cm
   Character: Hypoechoic, solid, well-defined borders, no calcifications
   ACR TI-RADS Score: TR3 (mildly suspicious)
   → Recommendation: FNA if >1.5 cm (currently 1.4 cm - close follow-up)

2. Left lobe - lower pole:
   Size: 0.6 x 0.5 cm
   Character: Hyperechoic, with thin halo, no calcifications
   ACR TI-RADS Score: TR2 (not suspicious)
   → Recommendation: No FNA; routine follow-up

Parathyroid glands: Not visualized.
Regional lymph nodes: No abnormal cervical lymphadenopathy.

IMPRESSION:
1. Diffuse thyroid heterogeneity consistent with Hashimoto's thyroiditis
2. Right mid-lobe thyroid nodule, 1.4 cm, TI-RADS TR3 - follow-up ultrasound
   in 1 year; FNA if growth to >1.5 cm
3. Left lower pole benign-appearing nodule - routine follow-up

RECOMMENDATIONS:
1. Follow-up thyroid ultrasound in 12 months to assess nodule growth
2. Continue management of Hashimoto's thyroiditis with thyroid hormone replacement
3. TSH/fT4 monitoring every 6-12 months
    """,
}

CT_CHEST_PULM = {
    "id": "doc-radiology-006",
    "category": "radiology",
    "subcategory": "CT Chest",
    "patient_id": "PT-7006",
    "patient_name": "Lawrence Reed",
    "date": "2025-03-05",
    "ordering_physician": "Dr. Nancy Foster",
    "radiologist": "Dr. James Cooper",
    "title": "CT Chest High Resolution - Lawrence Reed",
    "content": """
RADIOLOGY REPORT - HIGH RESOLUTION CT CHEST (HRCT)

Patient: Lawrence Reed | DOB: 1945-08-18 | MRN: MRN-7006
Date: 2025-03-05
Ordering Physician: Dr. Nancy Foster (Pulmonology)
Radiologist: Dr. James Cooper

CLINICAL INDICATION: Progressive dyspnea, dry cough, bibasilar crackles, evaluate for ILD

TECHNIQUE:
HRCT chest with inspiratory and expiratory phases. No IV contrast.

FINDINGS:

Lungs:
Distribution: Bilateral, predominantly subpleural and basal distribution.
Ground-glass opacities: Bilateral subpleural ground-glass opacities, more prominent
at bases.
Reticulation: Bilateral subpleural reticulation with thickened interlobular septae.
Honeycombing: Mild subpleural honeycombing in bilateral lower lobes, 1-2 layers deep.
Traction bronchiectasis: Present bilaterally in lower lobes.

Pattern: Usual Interstitial Pneumonia (UIP) pattern - honeycombing + basal subpleural
reticulation with traction bronchiectasis.

Focal lesions: No pulmonary nodule, mass, or consolidation.
Pleural: No pleural effusion. No pneumothorax.
Mediastinum: No mediastinal lymphadenopathy. Normal cardiac silhouette.

IMPRESSION:
1. Bilateral subpleural basal fibrosis with UIP (Usual Interstitial Pneumonia) pattern -
   findings most consistent with Idiopathic Pulmonary Fibrosis (IPF)
2. No features of hypersensitivity pneumonitis, sarcoidosis, or other ILD

DIFFERENTIAL DIAGNOSES:
1. Idiopathic Pulmonary Fibrosis (IPF) - most likely (age, smoking history, UIP pattern)
2. UIP pattern from connective tissue disease (CTD-ILD) - check ANA, RF, anti-CCP
3. Fibrotic hypersensitivity pneumonitis

RECOMMENDATIONS:
1. Pulmonology/ILD specialist consultation
2. PFTs with DLCO (restrictive pattern expected in IPF)
3. Autoimmune serology: ANA, RF, anti-CCP, anti-Scl70, anti-Jo1
4. Surgical lung biopsy if diagnosis uncertain
5. Initiate antifibrotic therapy (nintedanib or pirfenidone) if IPF confirmed
    """,
}

ULTRASOUND_ABDOMEN = {
    "id": "doc-radiology-007",
    "category": "radiology",
    "subcategory": "Ultrasound Abdomen",
    "patient_id": "PT-7007",
    "patient_name": "Dorothy Phillips",
    "date": "2025-04-25",
    "ordering_physician": "Dr. Paul Stevens",
    "radiologist": "Dr. Jennifer Shaw",
    "title": "Abdominal Ultrasound - Dorothy Phillips",
    "content": """
RADIOLOGY REPORT - ABDOMINAL ULTRASOUND

Patient: Dorothy Phillips | DOB: 1968-02-14 | MRN: MRN-7007
Date: 2025-04-25
Ordering Physician: Dr. Paul Stevens (Gastroenterology)
Radiologist: Dr. Jennifer Shaw

CLINICAL INDICATION: Hepatomegaly, elevated transaminases, fatty liver disease screening

TECHNIQUE:
Comprehensive abdominal ultrasound with B-mode and Doppler evaluation.

FINDINGS:

Liver: Enlarged liver (19.2 cm at midclavicular line; normal <16 cm). Diffusely increased
echogenicity with posterior acoustic attenuation - consistent with moderate-severe hepatic
steatosis (fatty infiltration). Normal hepatic vasculature. No focal hepatic lesion.
No intrahepatic biliary dilation. Portal vein diameter 12mm (normal <13mm).

Gallbladder: Normal size and wall thickness. No cholelithiasis. No pericholecystic fluid.
Common bile duct: 4mm (normal). No biliary dilation.

Pancreas: Partially visualized due to overlying bowel gas. No discrete pancreatic mass.
Pancreatic duct not dilated.

Spleen: Mildly enlarged (13.8 cm; normal <12 cm). Homogeneous echotexture.
Note: Splenomegaly may indicate early portal hypertension.

Kidneys: Right kidney 10.2 cm, left kidney 10.8 cm. Normal cortical thickness and
echogenicity. No hydronephrosis. No renal calculi identified.

Aorta: Normal caliber (2.1 cm). No aneurysmal dilation.

Ascites: No free intraperitoneal fluid.

IMPRESSION:
1. Moderate-severe hepatic steatosis (NAFLD/MASLD pattern) with hepatomegaly
2. Mild splenomegaly - consider early portal hypertension vs. systemic cause
3. No cholelithiasis, biliary dilation, or focal hepatic lesion

RECOMMENDATIONS:
1. Fibroscan (liver elastography) to assess degree of hepatic fibrosis
2. Metabolic workup: HbA1c, fasting lipids, BMI assessment
3. Rule out secondary causes: hepatitis serology, autoimmune panel, TSH
4. Gastroenterology referral for NAFLD management
5. Repeat ultrasound in 12 months if managed conservatively
    """,
}

# ─── Training Documents ───────────────────────────────────────────────────────

MEDICAL_GLOSSARY = {
    "id": "doc-training-001",
    "category": "training",
    "subcategory": "Medical Glossary",
    "date": "2025-01-01",
    "title": "Clinical Laboratory Reference Ranges & Medical Terminology",
    "content": """
CLINICAL LABORATORY REFERENCE RANGES & MEDICAL TERMINOLOGY

HEMATOLOGY REFERENCE RANGES (Adult):
WBC: 4.5-11.0 x10^9/L | RBC (M): 4.5-5.5 | RBC (F): 4.0-5.2 x10^12/L
Hemoglobin (M): 13.5-17.5 g/dL | Hemoglobin (F): 12.0-16.0 g/dL
Hematocrit (M): 41-53% | Hematocrit (F): 36-48%
MCV: 80-100 fL | MCH: 27-33 pg | MCHC: 32-36 g/dL
Platelets: 150-400 x10^9/L | RDW: 11.5-14.5%

CHEMISTRY REFERENCE RANGES:
Glucose (fasting): 70-99 mg/dL | Prediabetes: 100-125 | DM: ≥126
HbA1c: Normal <5.7% | Prediabetes: 5.7-6.4% | DM: ≥6.5%
Creatinine (M): 0.7-1.3 mg/dL | Creatinine (F): 0.5-1.1 mg/dL
BUN: 7-25 mg/dL | Sodium: 136-145 mEq/L | Potassium: 3.5-5.1 mEq/L
ALT: 7-56 U/L | AST: 10-40 U/L | Total Bilirubin: 0.2-1.2 mg/dL

LIPID PANEL TARGETS:
Total Cholesterol: <200 mg/dL | LDL (low risk): <130 | LDL (high risk): <70
HDL (M): >40 mg/dL | HDL (F): >50 mg/dL | Triglycerides: <150 mg/dL

THYROID REFERENCE:
TSH: 0.4-4.0 mIU/L | Free T4: 0.8-1.8 ng/dL | Free T3: 2.3-4.2 pg/mL
Hypothyroid: TSH >4.0, Low T4 | Hyperthyroid: TSH <0.4, High T4

KEY MEDICAL ABBREVIATIONS:
CBC = Complete Blood Count | BMP = Basic Metabolic Panel | LFT = Liver Function Tests
KFT = Kidney Function Tests | TFT = Thyroid Function Tests | ABG = Arterial Blood Gas
IV = Intravenous | PO = Per Oral | IM = Intramuscular | SC = Subcutaneous | BID = Twice daily
TID = Three times daily | QID = Four times daily | PRN = As needed | AC = Before meals
PC = After meals | HS = At bedtime | STAT = Immediately

IgE ALLERGY CLASSES:
Class 0: <0.35 kU/L (Negative) | Class 1: 0.35-0.70 (Doubtful) | Class 2: 0.71-3.5 (Low)
Class 3: 3.51-17.5 (Moderate) | Class 4: 17.6-50.0 (High) | Class 5: 50.1-100 (Very High)
Class 6: >100 kU/L (Extremely High)

RADIOLOGY TERMS:
Consolidation: Airspace filling with fluid/pus/cells
Ground Glass Opacity (GGO): Hazy increased opacity, vessels visible
Atelectasis: Lung collapse | Pneumothorax: Air in pleural space
Pleural Effusion: Fluid in pleural space | Cardiomegaly: CTR >0.50
Honeycombing: Cystic spaces indicating end-stage fibrosis (UIP pattern)
    """,
}

CLINICAL_GUIDELINES = {
    "id": "doc-training-002",
    "category": "training",
    "subcategory": "Clinical Guidelines",
    "date": "2025-01-01",
    "title": "Quick Reference Clinical Decision Guidelines",
    "content": """
CLINICAL DECISION SUPPORT - QUICK REFERENCE GUIDELINES

ANAPHYLAXIS RECOGNITION & TREATMENT:
Signs: Urticaria + any of: airway compromise, hypotension, severe GI symptoms
Treatment (ALL cases): Epinephrine 0.3mg IM (thigh) FIRST-LINE - no contraindications
Follow with: IV fluids, H1/H2 antihistamines, corticosteroids (adjunct only)
Discharge: Never discharge without 2-hour observation; prescribe 2x EpiPens

SEVERITY GRADING (Ring & Messmer):
Grade 1: Cutaneous only (hives, flushing)
Grade 2: Moderate systemic symptoms (hypotension, tachycardia, GI)
Grade 3: Anaphylaxis (severe bronchospasm, severe hypotension)
Grade 4: Cardiac/respiratory arrest

CROSS-REACTIVITY QUICK GUIDE:
Peanuts ↔ Tree nuts: 25-40% cross-reactivity risk
NSAIDs ↔ NSAIDs: HIGH class cross-reactivity (avoid all NSAIDs if one causes AERD)
Sulfa antibiotics: Cross-reactivity with non-antibiotic sulfonamides is LOW (structural differences)
Penicillin ↔ Cephalosporins: 1-2% cross-reactivity (safe to use, not contraindicated)
Penicillin ↔ Carbapenems: <1% (safe)

HBA1C TREATMENT TARGETS:
General diabetic: <7.0% | Older patients, comorbidities: <8.0%
Young, T1DM, motivated: <6.5% | Pregnancy: <6.0%

HEART FAILURE MEDICATIONS (GDMT):
LVEF <40% (HFrEF): ACE/ARB/ARNI + Beta-blocker + MRA + SGLT-2 inhibitor
- ARNI: Sacubitril/Valsartan (Entresto) - preferred over ACE if tolerated
- Beta-blockers ONLY approved for HF: Carvedilol, Metoprolol succinate, Bisoprolol

CKD STAGING (KDIGO):
Stage 1: eGFR ≥90 | Stage 2: 60-89 | Stage 3a: 45-59 | Stage 3b: 30-44
Stage 4: 15-29 | Stage 5: <15 (kidney failure)
At all stages: Avoid NSAIDs, adjust drug doses, monitor K+ and creatinine

SPIROMETRY INTERPRETATION:
Obstructive pattern: FEV1/FVC <0.70, FEV1 reduced
Restrictive pattern: FVC reduced, FEV1/FVC normal or increased
Mixed pattern: Both FEV1/FVC <0.70 AND FVC reduced

ASTHMA SEVERITY CLASSIFICATION:
Intermittent: Symptoms ≤2 days/week, SABA ≤2/week, night ≤2x/month
Mild persistent: >2 days/week but not daily, night 3-4x/month
Moderate persistent: Daily symptoms, night >1x/week, SABA daily
Severe persistent: Continuous symptoms, frequent nights, limited activity
    """,
}

DRUG_INTERACTIONS = {
    "id": "doc-training-003",
    "category": "training",
    "subcategory": "Drug Interactions",
    "date": "2025-01-01",
    "title": "Common Drug Interactions & Contraindication Reference",
    "content": """
DRUG INTERACTION & CONTRAINDICATION REFERENCE

CRITICAL DRUG INTERACTIONS (Avoid Combinations):
1. Warfarin + NSAIDs → Increased bleeding risk (GI hemorrhage)
2. Warfarin + Fluconazole → Markedly elevated INR (CYP2C9 inhibition)
3. ACE inhibitor + ARB + NSAID → Triple whammy: Acute kidney injury
4. MAOIs + SSRIs/SNRIs → Serotonin syndrome (potentially fatal)
5. MAOIs + Tramadol → Serotonin syndrome
6. Metformin + Contrast dye → Hold metformin 48h before/after IV contrast (AKI risk)
7. QT-prolonging drugs + QT-prolonging drugs → Torsades de pointes (fatal arrhythmia)
   QT drugs: Azithromycin, Haloperidol, Methadone, Quinidine, Sotalol, Terfenadine

ALLERGY DRUG INTERACTIONS:
- Epinephrine + Non-selective beta-blockers (propranolol): Epinephrine may be ineffective
  in anaphylaxis; ALSO risk of severe hypertension followed by reflex bradycardia
- Antihistamines + CNS depressants (opioids, benzodiazepines): Enhanced sedation
- Corticosteroids + NSAIDs: Increased GI ulceration risk

MEDICATIONS REQUIRING DOSE ADJUSTMENT IN RENAL IMPAIRMENT (eGFR <30):
- Metformin: CONTRAINDICATED eGFR <30
- Enoxaparin: Dose reduce significantly
- Ciprofloxacin: Reduce dose
- Gabapentin/Pregabalin: Dose reduce significantly
- Digoxin: Dose reduce (narrow therapeutic index)
- Avoid NSAIDs in any significant CKD

MEDICATIONS TO AVOID IN HEPATIC IMPAIRMENT:
- Statins: Use with caution; contraindicated in active liver disease
- Acetaminophen: Reduce dose (<2g/day); avoid with alcohol use
- Methotrexate: Hepatotoxic, monitor LFTs

CONTRAINDICATIONS IN SPECIFIC CONDITIONS:
- Beta-blockers: Contraindicated in decompensated asthma/COPD (bronchospasm)
  EXCEPTION: Cardioselective beta-blockers (metoprolol) can be used cautiously in stable asthma
- ACE inhibitors: Contraindicated in pregnancy (teratogenic - fetopathy)
- NSAIDs: Contraindicated in CKD, heart failure, aspirin-exacerbated respiratory disease
- Fluoroquinolones: Caution in tendon disorders, QT prolongation, seizure history
- Tetracyclines: Contraindicated in pregnancy and children <8 years

FOOD-DRUG INTERACTIONS:
- Warfarin + Vitamin K foods (leafy greens): Variable INR - maintain consistent intake
- Grapefruit + Statins (simvastatin, lovastatin): Rhabdomyolysis risk (CYP3A4 inhibition)
- Grapefruit + Calcium channel blockers: Enhanced effect
- MAOIs + Tyramine-rich foods (aged cheese, wine, cured meats): Hypertensive crisis
- Ciprofloxacin + Dairy/calcium: Reduced antibiotic absorption (separate by 2 hours)
    """,
}


# ─── Per-Patient Allergy Records (PT-1001 to PT-1010) ────────────────────────

ALLERGY_PT1001 = {
    "id": "doc-allergy-pt1001", "category": "allergy", "subcategory": "Medication-Penicillin",
    "patient_id": "PT-1001", "patient_name": "James Anderson", "date": "2025-01-15",
    "title": "Penicillin Allergy - James Anderson",
    "content": """
MEDICATION ALLERGY RECORD

Patient: James Anderson | DOB: 1978-06-20 | MRN: MRN-1001
Documented by: Dr. Sarah Mitchell | Date: 2025-01-15

ALLERGEN: Penicillin (all beta-lactam penicillins)
SEVERITY: MODERATE (Grade 3/5)
MECHANISM: IgE-mediated (Type I hypersensitivity)
REACTION TYPE: Urticaria and angioedema

DOCUMENTED REACTION (2019):
Patient received amoxicillin 500mg for dental procedure. Within 2 hours developed
generalised urticaria (hives) and lip angioedema. No airway compromise. Treated with
diphenhydramine 50mg IM. Full resolution in 4 hours. No epinephrine required.

CROSS-REACTIVITIES:
- Amoxicillin: CONTRAINDICATED (same class)
- Ampicillin: CONTRAINDICATED
- Cephalosporins (1st gen): Low risk (~2%) but avoid if alternatives exist
- Carbapenems (imipenem): Very low risk (<1%)
- Aztreonam: Safe (no cross-reactivity)

CONTRAINDICATED MEDICATIONS:
- Penicillin G, Penicillin V
- Amoxicillin (Amoxil), Amoxicillin-Clavulanate (Augmentin)
- Ampicillin, Nafcillin, Oxacillin, Dicloxacillin
- Piperacillin-Tazobactam (Zosyn)

SAFE ALTERNATIVES (for common indications):
- Respiratory infections: Azithromycin 500mg, Doxycycline 100mg, Levofloxacin 750mg
- Skin infections: Clindamycin 300mg TID, TMP-SMX DS
- UTI: Nitrofurantoin, Fosfomycin, TMP-SMX
- If penicillin essential: Allergy specialist referral for desensitisation

ALERT: Flag in all systems. Always inform prescribers before any antibiotic course.
""",
}

ALLERGY_PT1002 = {
    "id": "doc-allergy-pt1002", "category": "allergy", "subcategory": "Medication-Sulfa",
    "patient_id": "PT-1002", "patient_name": "Maria Santos", "date": "2025-02-20",
    "title": "Sulfonamide Allergy - Maria Santos",
    "content": """
MEDICATION ALLERGY RECORD

Patient: Maria Santos | DOB: 1992-11-05 | MRN: MRN-1002
Documented by: Dr. Sarah Mitchell | Date: 2025-02-20

ALLERGEN: Sulfonamides (Sulfa antibiotics)
SEVERITY: MODERATE (Grade 3/5)
REACTION TYPE: Maculopapular rash (delayed, non-IgE)

DOCUMENTED REACTION (2021):
Patient prescribed TMP-SMX (Bactrim DS) for UTI. Day 5 of treatment developed
widespread maculopapular rash on trunk and extremities. No systemic features. Treated
with cetirizine 10mg daily. Drug discontinued. Rash resolved over 7 days.

CONTRAINDICATED MEDICATIONS:
- Trimethoprim-Sulfamethoxazole (Bactrim, Septra)
- Sulfadiazine, Sulfasalazine
- Note: Furosemide and thiazide diuretics contain a sulfonamide moiety but cross-reactivity
  with antibiotic sulfonamides is LOW. Use with caution and monitoring.
- Celecoxib (COX-2 inhibitor) - contains sulfonamide group, avoid

SAFE ALTERNATIVES FOR UTI:
- Nitrofurantoin 100mg ER BID x 5 days (first-line alternative)
- Fosfomycin 3g single dose
- Ciprofloxacin 250mg BID x 3 days (if sensitivities allow)

IMPORTANT NOTE: Non-antibiotic sulfonamides (furosemide, hydrochlorothiazide, celecoxib)
do not reliably cross-react. Assess each case individually.
""",
}

ALLERGY_PT1003 = {
    "id": "doc-allergy-pt1003", "category": "allergy", "subcategory": "Medication-NSAID",
    "patient_id": "PT-1003", "patient_name": "David Kim", "date": "2025-01-08",
    "title": "NSAID Hypersensitivity - David Kim",
    "content": """
MEDICATION ALLERGY RECORD

Patient: David Kim | DOB: 1965-03-30 | MRN: MRN-1003
Documented by: Dr. Lisa Park | Date: 2025-01-08

ALLERGEN: NSAIDs (Non-Steroidal Anti-Inflammatory Drugs) — ALL
SEVERITY: SEVERE (Grade 4/5) — ABSOLUTE CONTRAINDICATION given CKD Stage 3b
MECHANISM: Pharmacological (COX-1 inhibition) + disease-specific nephrotoxicity risk

DOCUMENTED REACTIONS:
1. Ibuprofen 400mg (2016): GI bleed, haematemesis — hospitalised
2. Naproxen 250mg (2019): Acute kidney injury (creatinine rose from 2.0 → 3.1) — ICU admission

CRITICAL: Patient has CKD Stage 3b (eGFR 32). NSAIDs cause afferent arteriolar
constriction, reducing GFR. In CKD this is a LIFE-THREATENING combination risking:
- Acute-on-chronic kidney injury
- Hyperkalaemia (potentially fatal arrhythmia)
- Fluid retention worsening hypertension
- Further GFR reduction → CKD progression

ABSOLUTELY CONTRAINDICATED:
- Ibuprofen, Naproxen, Diclofenac, Ketorolac, Indomethacin
- Aspirin >81mg (low-dose aspirin for cardiovascular protection requires risk-benefit discussion)
- All COX-2 inhibitors (celecoxib) — also nephrotoxic in CKD

SAFE PAIN ALTERNATIVES:
- Paracetamol (acetaminophen) 500-1000mg — FIRST LINE (hepatically metabolised)
- Topical diclofenac gel (minimal systemic absorption — use with caution)
- Tramadol 50mg (if renal dose adjusted: eGFR 10-30 → max 50mg BID)
- Gabapentin (dose-adjusted for CKD) for neuropathic pain
- Opioids with renal dose adjustment if severe pain

ALERT: Display prominently in medication list. Anaesthesiology must be notified pre-operatively.
""",
}

ALLERGY_PT1004 = {
    "id": "doc-allergy-pt1004", "category": "allergy", "subcategory": "Food-Shellfish",
    "patient_id": "PT-1004", "patient_name": "Helen Torres", "date": "2025-03-01",
    "title": "Shellfish Allergy - Helen Torres",
    "content": """
FOOD ALLERGY RECORD

Patient: Helen Torres | DOB: 1958-09-14 | MRN: MRN-1004
Documented by: Dr. Robert Chen | Date: 2025-03-01

ALLERGEN: Shellfish — Crustaceans (shrimp, crab, lobster)
SEVERITY: MODERATE (Grade 3/5)
MECHANISM: IgE-mediated — tropomyosin protein sensitisation

SPECIFIC IgE: Shrimp 24.6 kU/L (Class 4), Crab 18.2 kU/L, Lobster 15.6 kU/L

DOCUMENTED REACTIONS:
1. Shrimp (2018): Urticaria, facial angioedema, vomiting within 30 min
2. Crab (2021): Urticaria, abdominal cramping, throat tingling

CROSS-REACTIVITIES:
- All crustaceans: HIGH (same allergen — tropomyosin)
- Molluscs (clams, oysters, scallops, squid): SEPARATE allergen, usually tolerated but test first
- House dust mites: Cross-reactive tropomyosin — not clinically significant for food
- Iodine/radiographic contrast: NO established cross-reactivity (shellfish allergy does NOT predict contrast allergy)

CONTRAINDICATED FOODS:
- Shrimp, prawn, crab, lobster, crayfish, barnacles
- Dishes containing: paella, bouillabaisse, bisque, pad thai with shrimp
- Products labelled "may contain crustaceans"

MEDICATIONS: CLINICAL NOTE
- Glucosamine supplements: derived from shellfish shells — AVOID
- Omega-3 supplements from fish: different allergen, usually safe
- Intravenous contrast media: Shellfish allergy does NOT increase contrast reaction risk

EMERGENCY PROTOCOL:
EpiPen 0.3mg — prescribed and carried at all times
Cetirizine 10mg for mild urticarial reactions
""",
}

ALLERGY_PT1005 = {
    "id": "doc-allergy-pt1005", "category": "allergy", "subcategory": "No Known Allergies",
    "patient_id": "PT-1005", "patient_name": "Susan Wright", "date": "2025-01-20",
    "title": "Allergy Status - Susan Wright (No Known Allergies)",
    "content": """
ALLERGY AND ADVERSE DRUG REACTION RECORD

Patient: Susan Wright | DOB: 1980-07-22 | MRN: MRN-1005
Reviewed by: Dr. Emily Davis | Date: 2025-01-20

ALLERGY STATUS: NO KNOWN DRUG ALLERGIES (NKDA)
FOOD ALLERGIES: None documented
ENVIRONMENTAL ALLERGIES: Seasonal rhinitis (not allergy-level IgE)

DOCUMENTATION: Patient questioned specifically about:
- Penicillin/antibiotics: No reactions. Has received amoxicillin x3 without incident.
- NSAIDs/aspirin: Tolerates ibuprofen 400mg without reaction.
- Contrast dye: No prior exposure.
- Latex: No reactions documented.
- Food: No known food allergies. No restrictions.

CURRENT MEDICATIONS: Levothyroxine 50 mcg/day (for hypothyroidism)
DRUG INTERACTIONS NOTE:
- Calcium supplements reduce levothyroxine absorption — take 4 hours apart
- Iron supplements also reduce absorption — separate by 4 hours
- No documented adverse reactions to levothyroxine

REVIEW DATE: Annual allergy review due 2026-01-20
""",
}

ALLERGY_PT1006 = {
    "id": "doc-allergy-pt1006", "category": "allergy", "subcategory": "Medication-Codeine",
    "patient_id": "PT-1006", "patient_name": "Robert Johnson", "date": "2025-04-12",
    "title": "Codeine ADR + Cardiac Medication Notes - Robert Johnson",
    "content": """
ADVERSE DRUG REACTION RECORD

Patient: Robert Johnson | DOB: 1955-12-08 | MRN: MRN-1006
Documented by: Dr. Alan Carter (Cardiology) | Date: 2025-04-12

ALLERGEN/ADR 1: Codeine
SEVERITY: MODERATE
REACTION: Severe nausea, vomiting, excessive sedation at standard doses
MECHANISM: Ultra-rapid metaboliser (CYP2D6 variant) — excessive morphine conversion
AVOID: Codeine, tramadol (also CYP2D6-dependent)
ALTERNATIVES: Paracetamol + ibuprofen (NOTE: NSAIDs require caution in cardiac patients),
              Morphine IR titrated carefully, Oxycodone at reduced dose

CARDIAC-SPECIFIC MEDICATION NOTES:
Current diagnosis: NSTEMI / Acute Coronary Syndrome (elevated troponin 0.08 ng/mL)

MEDICATIONS CURRENTLY ON:
1. Aspirin 81mg daily — dual antiplatelet therapy (DO NOT STOP without cardiology approval)
2. Ticagrelor 90mg BID — P2Y12 inhibitor (CRITICAL — stopping increases stent thrombosis risk)
3. Atorvastatin 80mg — high intensity statin
4. Metoprolol succinate 25mg — beta blocker (do NOT abruptly discontinue)
5. Lisinopril 5mg — ACE inhibitor (hold if SBP <90, K+ >5.5)

DRUG INTERACTION ALERTS:
- NSAIDs + aspirin: Ibuprofen blocks aspirin's antiplatelet effect — AVOID NSAIDs
- Ticagrelor + strong CYP3A4 inhibitors (clarithromycin, ketoconazole): Avoid — increases ticagrelor levels
- Beta-blocker + verapamil/diltiazem: Avoid combination — risk of heart block

CONTRAST ALLERGY: None documented. No prior contrast reactions.
""",
}

ALLERGY_PT1007 = {
    "id": "doc-allergy-pt1007", "category": "allergy", "subcategory": "Medication-Aspirin",
    "patient_id": "PT-1007", "patient_name": "Patricia Lee", "date": "2025-03-30",
    "title": "Aspirin Sensitivity - Patricia Lee",
    "content": """
ADVERSE DRUG REACTION RECORD

Patient: Patricia Lee | DOB: 1975-04-17 | MRN: MRN-1007
Documented by: Dr. Nancy Wilson | Date: 2025-03-30

ALLERGEN: Aspirin (Acetylsalicylic acid) and cross-reactive NSAIDs
SEVERITY: MODERATE (Grade 3/5)
MECHANISM: Pseudo-allergic (COX-1 inhibition → excess leukotriene production)
DIAGNOSIS: Aspirin-Exacerbated Respiratory Disease (AERD) — Samter's Triad

CLINICAL TRIAD:
1. Asthma-like bronchospasm (patient has documented exercise-induced bronchospasm)
2. Chronic rhinosinusitis (nasal congestion, post-nasal drip)
3. Aspirin/NSAID intolerance — aspirin and NSAIDs trigger bronchospasm

DOCUMENTED REACTIONS:
- Aspirin 325mg (2017): Bronchospasm within 2 hours, required albuterol nebulisation in ER
- Ibuprofen 400mg (2020): Acute rhinorrhea, nasal congestion, mild bronchospasm
- Naproxen 250mg (2022): Bronchospasm, wheeze

CONTRAINDICATED:
- Aspirin (all doses including cardiac 81mg — discuss with cardiologist if antiplatelet needed)
- Ibuprofen, Naproxen, Diclofenac, Indomethacin, Ketorolac
- Celecoxib — avoid (COX-2 selective is usually better tolerated but test with supervision first)

SAFE ALTERNATIVES:
- Paracetamol (acetaminophen) 1000mg — FIRST LINE for pain (does NOT inhibit COX-1 at standard doses)
- Note: Paracetamol at doses >1000mg may trigger mild reactions in some AERD patients — monitor
- Celecoxib 200mg — may be tolerated under supervised oral challenge in specialist setting

RESPIRATORY MEDICATIONS:
Currently on: Salbutamol PRN, Montelukast 10mg daily (leukotriene modifier — helps AERD)
Montelukast reduces aspirin-induced bronchoconstriction — continue.
""",
}

ALLERGY_PT1008 = {
    "id": "doc-allergy-pt1008", "category": "allergy", "subcategory": "No Known Allergies",
    "patient_id": "PT-1008", "patient_name": "Thomas Garcia", "date": "2025-04-16",
    "title": "Allergy Status - Thomas Garcia (No Known Allergies)",
    "content": """
ALLERGY AND ADVERSE DRUG REACTION RECORD

Patient: Thomas Garcia | DOB: 1990-02-28 | MRN: MRN-1008
Reviewed by: Dr. Sarah Mitchell | Date: 2025-04-16

ALLERGY STATUS: NO KNOWN DRUG ALLERGIES (NKDA)
FOOD ALLERGIES: None documented
ENVIRONMENTAL ALLERGIES: None documented

DOCUMENTATION: Systematic review completed. Patient denies any adverse drug reactions.
- Antibiotics (including penicillin): Tolerates without reaction
- NSAIDs: Tolerates ibuprofen and aspirin without reaction
- Anaesthetic agents: One prior general anaesthetic (appendectomy 2015) — no adverse events
- Contrast dye: Received IV contrast for appendicitis CT — no reaction
- Latex: Regular contact without reaction

CURRENT MEDICATIONS: None (healthy 34-year-old, routine wellness screen)

ROUTINE WELLNESS NOTE:
All CBC values within normal range. Continue health maintenance schedule.
Next recommended screening: BP annual, lipids at age 35, colorectal cancer screening at age 45.
""",
}

ALLERGY_PT1009 = {
    "id": "doc-allergy-pt1009", "category": "allergy", "subcategory": "Medication-Penicillin",
    "patient_id": "PT-1009", "patient_name": "Barbara White", "date": "2025-02-10",
    "title": "Penicillin Allergy - Barbara White",
    "content": """
MEDICATION ALLERGY RECORD

Patient: Barbara White | DOB: 1962-08-31 | MRN: MRN-1009
Documented by: Dr. Alan Carter (Cardiology) | Date: 2025-02-10

ALLERGEN: Penicillin and related beta-lactams
SEVERITY: MODERATE (Grade 3/5)
MECHANISM: Suspected IgE-mediated (rash + pruritus within 1 hour)

DOCUMENTED REACTION (2015):
Prescribed Augmentin (amoxicillin-clavulanate) for sinusitis. Within 1 hour of first
dose developed generalised pruritus and maculopapular rash. Antibiotic stopped.
Treated with oral antihistamine. Resolution within 48 hours.

CROSS-REACTIVITIES:
- All penicillins: CONTRAINDICATED
- Cephalosporins: Low cross-reactivity risk (~2%) — use with caution, alternative preferred
- Carbapenems: Very low risk — alternative preferred if available

CONTRAINDICATED: Penicillin G/V, Amoxicillin, Augmentin, Ampicillin, Piperacillin-tazobactam

SAFE ALTERNATIVES:
- Cardiovascular infections: Vancomycin 15mg/kg IV (requires renal dose adjustment)
- Respiratory: Azithromycin, Levofloxacin, Doxycycline
- Skin/soft tissue: Clindamycin, Doxycycline, TMP-SMX (if no sulfa allergy)

CARDIOVASCULAR NOTE (high LDL, statin therapy):
- Rosuvastatin: Note CYP enzyme interactions — check with any new antimicrobial
- Erythromycin/clarithromycin: Inhibit CYP3A4, can raise statin levels — prefer azithromycin
""",
}

ALLERGY_PT1010 = {
    "id": "doc-allergy-pt1010", "category": "allergy", "subcategory": "Multiple Allergies",
    "patient_id": "PT-1010", "patient_name": "George Martinez", "date": "2025-04-23",
    "title": "Multiple Allergies - George Martinez",
    "content": """
MEDICATION & FOOD ALLERGY RECORD — MULTIPLE ALLERGIES

Patient: George Martinez | DOB: 1960-11-15 | MRN: MRN-1010
Documented by: Dr. Emily Davis (Endocrinology) | Date: 2025-04-23

⚠️  MULTIPLE ALLERGY ALERT — REVIEW CAREFULLY BEFORE PRESCRIBING

ALLERGY 1: SHELLFISH — SEVERE (Grade 4/5 — ANAPHYLAXIS RISK)
SPECIFIC IgE: Shrimp 68.2 kU/L (Class 5), Crab 52.4 kU/L
DOCUMENTED REACTION (2019): Anaphylaxis — urticaria, angioedema, hypotension, bronchospasm.
Epinephrine 0.3mg IM administered in ER. Full recovery.
EMERGENCY PROTOCOL: EpiPen 0.3mg carried at all times. Medical alert bracelet worn.
CONTRAINDICATED: All crustacean shellfish and products. Glucosamine supplements.

ALLERGY 2: SULFONAMIDES — MODERATE (Grade 3/5)
REACTION: Stevens-Johnson Syndrome precursor — widespread blistering rash after TMP-SMX
(2014). Drug stopped on day 3, managed conservatively. No mucosal involvement.
CONTRAINDICATED: TMP-SMX (Bactrim), Sulfadiazine, Sulfasalazine
CAUTION: Furosemide, thiazides (sulfonamide moiety — low but real cross-reactivity risk)
SAFE ALTERNATIVES FOR UTI: Nitrofurantoin, Fosfomycin, Ciprofloxacin, Cephalosporins

ALLERGY 3: CONTRAST DYE (IODINATED) — MILD (Grade 2/5)
REACTION (2020): Mild urticaria with IV contrast during abdominal CT.
PREMEDICATION PROTOCOL REQUIRED for future contrast studies:
- Prednisone 50mg oral: 13 hrs, 7 hrs, 1 hr before procedure
- Diphenhydramine 50mg IV: 1 hour before procedure
- Use low-osmolality non-ionic contrast only

DIABETES MEDICATION INTERACTIONS (HbA1c 9.2%, poorly controlled):
- Metformin: HOLD 48 hrs before and after contrast administration
- Semaglutide: Can delay gastric emptying — note if NPO for procedures
- Empagliflozin: HOLD 24 hrs before surgery/contrast (euglycaemic DKA risk)
""",
}


# ─── Per-Patient Radiology Reports (PT-1001, PT-1003, PT-1004, PT-1006, PT-1007, PT-1009, PT-1010) ──

RADIO_PT1001 = {
    "id": "doc-radio-pt1001", "category": "radiology", "subcategory": "X-Ray Chest",
    "patient_id": "PT-1001", "patient_name": "James Anderson", "date": "2025-03-14",
    "title": "Chest X-Ray - James Anderson",
    "content": """
RADIOLOGY REPORT — CHEST X-RAY (PA and Lateral)

Patient: James Anderson | DOB: 1978-06-20 | MRN: MRN-1001
Date: 2025-03-14
Ordering Physician: Dr. Sarah Mitchell
Radiologist: Dr. Alan Reed

CLINICAL INDICATION: Elevated WBC 11.8, neutrophilia 78%, fever 38.4°C. Rule out pneumonia.

TECHNIQUE: PA and lateral chest radiograph. Adequate technical quality.

FINDINGS:
Heart: Normal cardiothoracic ratio (0.44). No cardiomegaly.
Mediastinum: Normal width and contour. Trachea midline.
Lungs:
- Right lower lobe: Patchy airspace opacity with air bronchograms, consistent with
  consolidation. Approximately 3x4 cm in area in the posterior basal segment.
- Left lung: Clear. No focal opacity, effusion or pneumothorax.
- Lung volumes: Normal.
- Vascularity: Normal. No pulmonary oedema.
Pleura: No pleural effusion. No pneumothorax.
Bones: Normal thoracic spine and ribs. No fractures.
Soft tissues: Unremarkable.

IMPRESSION:
1. Right lower lobe consolidation — consistent with community-acquired pneumonia (CAP).
   Clinical correlation with fever, elevated WBC, and neutrophilia strongly supports bacterial aetiology.
2. No evidence of pleural effusion, pneumothorax, or cardiac enlargement.

RECOMMENDATION:
Empiric antibiotic therapy for CAP (NOTE: penicillin allergy documented — use azithromycin 500mg
or levofloxacin 750mg per allergy record). Consider follow-up CXR in 4-6 weeks to confirm resolution.
If not improving after 48-72 hours of treatment, consider CT chest for further evaluation.
""",
}

RADIO_PT1003 = {
    "id": "doc-radio-pt1003", "category": "radiology", "subcategory": "Ultrasound Renal",
    "patient_id": "PT-1003", "patient_name": "David Kim", "date": "2025-02-25",
    "title": "Renal Ultrasound - David Kim",
    "content": """
RADIOLOGY REPORT — RENAL ULTRASOUND

Patient: David Kim | DOB: 1965-03-30 | MRN: MRN-1003
Date: 2025-02-25
Ordering Physician: Dr. Lisa Park (Nephrology)
Radiologist: Dr. Alan Reed

CLINICAL INDICATION: CKD Stage 3b (eGFR 32), elevated creatinine 2.1. Assess for structural cause.

TECHNIQUE: B-mode greyscale ultrasound of bilateral kidneys and bladder.

RIGHT KIDNEY:
Size: 9.2 cm (normal 9-12 cm). Mildly reduced.
Cortex: Increased echogenicity diffusely — indicates chronic parenchymal disease.
Corticomedullary differentiation: Mildly reduced.
No hydronephrosis, no calculi, no cysts, no masses.

LEFT KIDNEY:
Size: 8.8 cm. Mildly reduced (asymmetric).
Cortex: Increased echogenicity, similar to right.
No hydronephrosis, no calculi.

BLADDER: Normal. Post-void residual volume: 45 mL (within normal limits).

ADDITIONAL: No ascites. Aorta not enlarged.

IMPRESSION:
1. Bilateral small echogenic kidneys — consistent with chronic kidney disease (CKD).
   Echogenicity pattern and reduced size suggest chronic nephropathy (likely hypertensive
   or diabetic nephropathy).
2. No obstructive uropathy or renal calculi.
3. No renal artery stenosis assessable on B-mode (Doppler study recommended if renovascular
   disease suspected).

RECOMMENDATION:
Findings are consistent with known CKD Stage 3b. Nephrology follow-up as planned.
Doppler ultrasound if renal artery stenosis needs to be excluded.
Urine protein:creatinine ratio to quantify proteinuria.
""",
}

RADIO_PT1004 = {
    "id": "doc-radio-pt1004", "category": "radiology", "subcategory": "Ultrasound Thyroid",
    "patient_id": "PT-1004", "patient_name": "Helen Torres", "date": "2025-03-08",
    "title": "Thyroid Ultrasound - Helen Torres",
    "content": """
RADIOLOGY REPORT — THYROID ULTRASOUND

Patient: Helen Torres | DOB: 1958-09-14 | MRN: MRN-1004
Date: 2025-03-08
Ordering Physician: Dr. Robert Chen
Radiologist: Dr. Priya Patel

CLINICAL INDICATION: Hypothyroidism on levothyroxine, TSH poorly controlled. Assess thyroid morphology.
Note: Patient also has KFT showing CKD Stage 3b — adjust thyroid medications for renal function.

TECHNIQUE: High-resolution greyscale and Doppler thyroid ultrasound.

FINDINGS:
Right lobe: 4.8 x 2.1 x 1.6 cm. Volume: 8.5 mL (normal 4-15 mL for women). Mildly enlarged.
Left lobe: 4.2 x 1.8 x 1.4 cm. Volume: 5.6 mL.
Isthmus: 0.5 cm.
Total thyroid volume: 14.1 mL (borderline enlarged).

PARENCHYMA:
Heterogeneous echotexture throughout both lobes — consistent with chronic thyroiditis (Hashimoto's).
Coarsened, irregular lobulated pattern. No normal homogeneous thyroid tissue visible.
Increased vascularity on Doppler — hypervascular pattern typical of Hashimoto's thyroiditis.

NODULES:
Right lobe: 0.7 x 0.5 cm hypoechoic nodule — no suspicious features (no microcalcifications,
no irregular margins). ACR TI-RADS: TR2 (not suspicious).
Left lobe: No nodules identified.

LYMPH NODES: No abnormal cervical lymphadenopathy.

IMPRESSION:
1. Heterogeneous, hypervascular thyroid — consistent with Hashimoto's thyroiditis (autoimmune
   hypothyroidism), correlating with elevated anti-TPO antibodies.
2. Right lobe small hypoechoic nodule (TR2) — benign imaging characteristics. No biopsy required.
   Recommend follow-up ultrasound in 12 months.
3. Borderline thyroid enlargement (goitre pattern) — monitor.

RECOMMENDATION:
Continue Levothyroxine therapy per endocrinology. Repeat thyroid ultrasound in 12 months.
If new symptoms (dysphagia, hoarseness, neck mass) develop, urgent review.
""",
}

RADIO_PT1006 = {
    "id": "doc-radio-pt1006", "category": "radiology", "subcategory": "Echo + Chest X-Ray",
    "patient_id": "PT-1006", "patient_name": "Robert Johnson", "date": "2025-04-10",
    "title": "Echocardiogram + Chest X-Ray - Robert Johnson (URGENT)",
    "content": """
RADIOLOGY REPORT — ECHOCARDIOGRAM (Transthoracic) + CHEST X-RAY

Patient: Robert Johnson | DOB: 1955-12-08 | MRN: MRN-1006
Date: 2025-04-10
Ordering Physician: Dr. Alan Carter (Cardiology) — URGENT
Radiologist/Cardiologist: Dr. Priya Patel

CLINICAL INDICATION: NSTEMI — elevated troponin 0.08, BNP 890. Evaluate LV function. URGENT.

══════════════════════════════════════════
CHEST X-RAY (PA)
══════════════════════════════════════════
FINDINGS:
Heart: CARDIOMEGALY — cardiothoracic ratio 0.56 (normal <0.50).
Mediastinum: No widening. Aortic knuckle calcification visible (atherosclerosis).
Lungs: Bilateral perihilar haze. Kerley B lines at lung bases. Mild pulmonary vascular
congestion — upper lobe vascular diversion (cephalization pattern).
Small bilateral pleural effusions (right > left). Blunting of costophrenic angles.
No focal consolidation. No pneumothorax.

X-RAY IMPRESSION: Cardiomegaly with pulmonary oedema/venous hypertension pattern.
Consistent with acute decompensated heart failure (ADHF) in setting of NSTEMI.

══════════════════════════════════════════
TRANSTHORACIC ECHOCARDIOGRAM (TTE)
══════════════════════════════════════════
Left Ventricle:
- LV end-diastolic dimension: 6.2 cm (dilated, normal <5.5 cm)
- LV ejection fraction (EF): 32% (SEVERELY REDUCED — normal >55%)
- Regional wall motion abnormality: Hypokinesis of inferior and inferolateral walls
  (distribution: RCA territory — consistent with acute ischaemic injury)
- LV filling pressure: Elevated (E/e' ratio = 18, indicating elevated LVEDP)

Right Ventricle:
- RV size mildly enlarged. RV systolic function mildly reduced (TAPSE 15mm, normal >17mm)
- Estimated RVSP: 42 mmHg (mildly elevated, suggesting pulmonary hypertension)

Valves:
- Mitral valve: Moderate mitral regurgitation (MR) — secondary to annular dilatation
- Aortic valve: Mildly thickened leaflets. No significant stenosis. Mild AR.
- Tricuspid, Pulmonic: Mild TR. No PS.

Pericardium: Small circumferential pericardial effusion (4mm) — likely reactive.
Aorta: Mildly dilated at root (3.8 cm). No dissection.

ECHO IMPRESSION:
1. Severely reduced LV ejection fraction (32%) — acute ischaemic cardiomyopathy pattern
2. Regional wall motion abnormality in RCA territory — NSTEMI/ACS
3. Moderate mitral regurgitation (secondary)
4. Elevated filling pressures — acute heart failure
5. Small reactive pericardial effusion

URGENT RECOMMENDATION:
Cardiology: Urgent catheterisation laboratory consideration for coronary angiography ± PCI.
Medical: Dual antiplatelet therapy, anticoagulation, diuresis, beta-blocker, ACE inhibitor,
statin per ACS protocol. ICU-level monitoring. Repeat echo in 48-72 hours.
""",
}

RADIO_PT1009 = {
    "id": "doc-radio-pt1009", "category": "radiology", "subcategory": "X-Ray Lumbar",
    "patient_id": "PT-1009", "patient_name": "Barbara White", "date": "2025-02-12",
    "title": "Lumbar Spine X-Ray - Barbara White",
    "content": """
RADIOLOGY REPORT — LUMBAR SPINE X-RAY (AP and Lateral)

Patient: Barbara White | DOB: 1962-08-31 | MRN: MRN-1009
Date: 2025-02-12
Ordering Physician: Dr. Alan Carter
Radiologist: Dr. Alan Reed

CLINICAL INDICATION: Lower back pain, left leg radiating pain (L4/L5 distribution suspected).
History of hyperlipidaemia on statin therapy.

TECHNIQUE: AP and lateral lumbar spine radiograph.

FINDINGS:
Alignment: Mild loss of lumbar lordosis. No anterolisthesis or retrolisthesis.
Vertebral bodies: Normal height L1-L3. Mild anterior osteophytes L3-L4, L4-L5 (spondylosis).
Disc spaces: Reduced disc height at L4-L5. Reduced disc height at L5-S1 (mild).
Facet joints: Mild facet joint hypertrophy at L4-L5, L5-S1 bilaterally.
Pedicles: Intact.
Sacrum and coccyx: Unremarkable.
Hip joints (partially visualised): Mild bilateral acetabular osteophytes.

SOFT TISSUES: Normal psoas shadows. No paraspinal mass.

IMPRESSION:
1. Degenerative disc disease L4-L5 and L5-S1 with reduced disc height.
2. Multilevel lumbar spondylosis (osteophytes, facet hypertrophy) L3-S1.
3. No acute fracture, subluxation, or destructive bone lesion.
4. Findings are consistent with age-related degenerative change.

RECOMMENDATION:
If persistent radiculopathy (leg pain, weakness, bladder/bowel symptoms), MRI lumbar spine
is indicated for assessment of disc herniation and nerve root compression (plain films cannot
visualise soft tissue).
Conservative management: physiotherapy, analgesia (NOTE: patient on statin — monitor for
myopathy with certain analgesics). Pain specialist referral if not improving in 4-6 weeks.
""",
}

RADIO_PT1010 = {
    "id": "doc-radio-pt1010", "category": "radiology", "subcategory": "Ultrasound Thyroid",
    "patient_id": "PT-1010", "patient_name": "George Martinez", "date": "2025-04-24",
    "title": "Abdominal Ultrasound - George Martinez",
    "content": """
RADIOLOGY REPORT — ABDOMINAL ULTRASOUND

Patient: George Martinez | DOB: 1960-11-15 | MRN: MRN-1010
Date: 2025-04-24
Ordering Physician: Dr. Emily Davis (Endocrinology)
Radiologist: Dr. Priya Patel

CLINICAL INDICATION: Type 2 diabetes HbA1c 9.2%, microalbuminuria. Assess for renal
and hepatic complications of diabetes. Iodinated contrast CONTRAINDICATED (contrast allergy,
metformin on board). Ultrasound only.

FINDINGS:

LIVER:
Size: 18.2 cm (hepatomegaly — normal <15 cm in adults).
Echogenicity: Diffusely increased (bright liver) — consistent with hepatic steatosis (fatty liver).
Parenchyma: Homogeneous increase. No focal lesions. No intrahepatic duct dilation.
Portal vein: 12mm (normal <13mm). Normal Doppler flow.

GALLBLADDER: Thin-walled. No gallstones. No pericholecystic fluid.

PANCREAS: Partially obscured by bowel gas. Visible portions appear normal. No ductal dilation.

KIDNEYS:
Right kidney: 11.2 cm. Mildly increased cortical echogenicity — early diabetic nephropathy pattern.
Microalbuminuria correlates with this finding.
Left kidney: 10.8 cm. Similar cortical echogenicity.
No hydronephrosis. No renal calculi bilaterally.

SPLEEN: 12.4 cm (mildly enlarged — splenomegaly). Normal echotexture.
Portal hypertension early changes possible — monitor.

AORTA: 2.8 cm at level of renal arteries (normal). No aneurysm.

IMPRESSION:
1. Hepatomegaly with diffuse hepatic steatosis — non-alcoholic fatty liver disease (NAFLD)
   in context of type 2 diabetes and metabolic syndrome.
2. Mildly echogenic kidneys bilaterally — consistent with early diabetic nephropathy
   (correlating with microalbuminuria 48 mg/g).
3. Mild splenomegaly — possible early portal hypertension; clinical correlation advised.
4. No acute intra-abdominal pathology.

RECOMMENDATION:
Gastroenterology/Hepatology referral for NAFLD management (FibroScan to grade fibrosis).
Nephrology co-management for diabetic nephropathy.
Avoid nephrotoxic agents. Monitor eGFR at each visit.
Repeat ultrasound in 12 months.
""",
}


# ─── Per-Patient Summary Records (PT-1001 to PT-1010) ────────────────────────

RADIO_PT1007 = {
    "id": "doc-radio-pt1007", "category": "radiology", "subcategory": "Ultrasound Abdomen",
    "patient_id": "PT-1007", "patient_name": "Patricia Lee", "date": "2025-03-26",
    "title": "Abdominal Ultrasound - Patricia Lee",
    "content": """
RADIOLOGY REPORT — ABDOMINAL ULTRASOUND

Patient: Patricia Lee | DOB: 1975-04-17 | MRN: MRN-1007
Date: 2025-03-26
Ordering Physician: Dr. Nancy Wilson
Radiologist: Dr. Alan Reed

CLINICAL INDICATION: Metabolic syndrome, prediabetes (HbA1c 6.1%), BMI 34.
Assess for hepatic steatosis and associated abdominal pathology.

TECHNIQUE: B-mode greyscale ultrasound abdomen.

LIVER:
Size: 16.4 cm craniocaudal (mildly enlarged, normal <15.5 cm).
Echogenicity: Diffusely increased — consistent with moderate hepatic steatosis (grade 2/3).
No focal lesions. Portal vein 11mm (normal).

GALLBLADDER: Thin-walled. Sludge present (no gallstones). Mild pericholecystic fluid: none.

PANCREAS: Head 2.8 cm, body 1.8 cm — normal. No pancreatic duct dilation.

KIDNEYS: Both kidneys normal size and echogenicity (right 10.8 cm, left 10.4 cm).
No hydronephrosis. No renal calculi.

SPLEEN: 11.2 cm. Normal.

IMPRESSION:
1. Moderate hepatic steatosis (grade 2) — consistent with NAFLD in the context of
   metabolic syndrome, prediabetes, and central obesity.
2. Mild hepatomegaly. No focal hepatic lesion.
3. Gallbladder sludge — dietary and metabolic association. No cholecystitis.
4. No other intra-abdominal pathology.

RECOMMENDATION:
Gastroenterology referral for NAFLD/metabolic syndrome management.
Lifestyle modification (weight loss 10% reduces hepatic steatosis significantly).
Avoid hepatotoxic medications. Check LFTs. FibroScan if liver stiffness assessment needed.
""",
}


def _summary(pid, name, dob, mrn, dx, meds, notes_text, date):
    return {
        "id": f"doc-summary-{pid.lower()}", "category": "patient_record",
        "subcategory": "Patient Summary", "patient_id": pid,
        "patient_name": name, "date": date,
        "title": f"Patient Summary — {name}",
        "content": f"""
PATIENT SUMMARY RECORD

Patient: {name} | DOB: {dob} | MRN: {mrn}
Date: {date}

ACTIVE DIAGNOSES:
{dx}

CURRENT MEDICATIONS:
{meds}

CLINICAL NOTES:
{notes_text}
""",
    }


SUMMARY_PT1001 = _summary(
    "PT-1001", "James Anderson", "1978-06-20", "MRN-1001",
    "1. Community-acquired pneumonia (right lower lobe)\n2. Hypertension\n3. Penicillin allergy",
    "1. Azithromycin 500mg daily (5-day course)\n2. Amlodipine 5mg daily\n3. Paracetamol 1g PRN",
    "46-year-old male presenting with productive cough, fever 38.4°C, and elevated WBC 11.8 with "
    "neutrophilia. CXR confirmed right lower lobe consolidation. Allergy: PENICILLIN — "
    "prescribed azithromycin. Follow-up CXR in 6 weeks. Hypertension currently well controlled on amlodipine.",
    "2025-03-14",
)

SUMMARY_PT1002 = _summary(
    "PT-1002", "Maria Santos", "1992-11-05", "MRN-1002",
    "1. Iron deficiency anaemia (microcytic hypochromic)\n2. Sulfonamide allergy",
    "1. Ferrous sulfate 325mg TID\n2. Vitamin C 500mg with iron\n3. OCP (combined oral contraceptive pill)",
    "32-year-old female with iron deficiency anaemia. Hgb 9.4, MCV 72, MCH 24, elevated RDW 16.5. "
    "Ferritin 8 ng/mL (low). Likely menstrual blood loss as aetiology. On iron supplementation. "
    "Recheck CBC in 6 weeks. Allergy: SULFA — TMP-SMX and Bactrim contraindicated.",
    "2025-04-01",
)

SUMMARY_PT1003 = _summary(
    "PT-1003", "David Kim", "1965-03-30", "MRN-1003",
    "1. Chronic Kidney Disease Stage 3b (eGFR 32)\n2. Hypertension\n3. Hyperuricaemia\n4. NSAID severe allergy/intolerance",
    "1. Lisinopril 10mg daily\n2. Amlodipine 5mg daily\n3. Allopurinol 100mg daily (renally adjusted)\n4. Paracetamol PRN pain",
    "59-year-old male with CKD Stage 3b — creatinine 2.1, eGFR 32. Metabolic acidosis (bicarb 20), "
    "hyperphosphataemia, borderline hyperkalaemia. Renal diet restrictions (potassium, phosphorus). "
    "CRITICAL ALLERGY: NSAIDs ABSOLUTELY CONTRAINDICATED — prior acute kidney injury and GI bleed. "
    "Nephrology review quarterly.",
    "2025-03-05",
)

SUMMARY_PT1004 = _summary(
    "PT-1004", "Helen Torres", "1958-09-14", "MRN-1004",
    "1. Hypothyroidism (Hashimoto's thyroiditis)\n2. CKD Stage 3b\n3. Shellfish allergy",
    "1. Levothyroxine 75mcg daily (fasting)\n2. Lisinopril 5mg daily\n3. Calcium + Vitamin D supplementation",
    "65-year-old female with Hashimoto's hypothyroidism. TSH 12.8, anti-TPO 842. On levothyroxine "
    "dose titration — recheck TSH in 6 weeks. Also has CKD Stage 3b (eGFR 32 per last labs). "
    "Thyroid ultrasound: heterogeneous pattern consistent with Hashimoto's, small TR2 nodule. "
    "ALLERGY: Shellfish — carries EpiPen. Glucosamine supplements contraindicated.",
    "2025-03-08",
)

SUMMARY_PT1005 = _summary(
    "PT-1005", "Susan Wright", "1980-07-22", "MRN-1005",
    "1. Hypothyroidism (Hashimoto's thyroiditis)\n2. No known drug allergies",
    "1. Levothyroxine 50mcg daily",
    "44-year-old female. TSH 12.8, anti-TPO 842 — primary hypothyroidism, Hashimoto's. "
    "Initiated on levothyroxine 50mcg. Recheck TSH in 6-8 weeks. Target TSH 0.5-2.5. "
    "Screen for other autoimmune conditions. NO KNOWN ALLERGIES. "
    "Routine wellness: normal CBC, no other active conditions.",
    "2025-01-20",
)

SUMMARY_PT1006 = _summary(
    "PT-1006", "Robert Johnson", "1955-12-08", "MRN-1006",
    "1. NSTEMI / Acute Coronary Syndrome — ACTIVE\n2. Severely reduced LV ejection fraction (32%)\n"
    "3. Dyslipidaemia (LDL 168, triglycerides 285)\n4. Codeine ADR (ultra-rapid metaboliser)",
    "1. Aspirin 81mg daily\n2. Ticagrelor 90mg BID\n3. Atorvastatin 80mg\n"
    "4. Metoprolol succinate 25mg\n5. Lisinopril 5mg",
    "URGENT: 69-year-old male with NSTEMI. Troponin 0.08 (elevated x2 ULN). BNP 890. "
    "Echo: EF 32%, inferior wall hypokinesis — RCA territory. Dual antiplatelet therapy initiated. "
    "Cardiology: urgent angiography consideration. ADR: Codeine (severe nausea/sedation — CYP2D6 UM). "
    "NSAIDs contraindicated (aspirin antiplatelet antagonism). Do NOT stop dual antiplatelet without cardiology.",
    "2025-04-10",
)

SUMMARY_PT1007 = _summary(
    "PT-1007", "Patricia Lee", "1975-04-17", "MRN-1007",
    "1. Metabolic syndrome (obesity, prediabetes, hypertension, hypertriglyceridaemia)\n"
    "2. Aspirin-Exacerbated Respiratory Disease (AERD)\n3. Exercise-induced bronchospasm",
    "1. Salbutamol inhaler PRN\n2. Montelukast 10mg daily\n3. Metformin 500mg BID (newly initiated)\n"
    "4. Amlodipine 5mg daily",
    "49-year-old female. BMI 34, HbA1c 6.1% (prediabetes), fasting glucose 118, HOMA-IR 6.4. "
    "Meets 4/5 metabolic syndrome criteria. Allergy: ASPIRIN + all NSAIDs (AERD — bronchospasm risk). "
    "Paracetamol is safe. Montelukast helps AERD. 10% weight loss target. Dietitian referral made.",
    "2025-03-25",
)

SUMMARY_PT1008 = _summary(
    "PT-1008", "Thomas Garcia", "1990-02-28", "MRN-1008",
    "1. No active medical problems\n2. No known allergies",
    "None",
    "34-year-old male, routine annual wellness visit. All CBC values normal (WBC 7.8, Hgb 15.6, "
    "MCV 90). No symptoms. BP 118/74. BMI 23. Non-smoker. No medications. No allergies. "
    "Continue routine health maintenance. Lipid screen at age 35. Colorectal screening at age 45.",
    "2025-04-15",
)

SUMMARY_PT1009 = _summary(
    "PT-1009", "Barbara White", "1962-08-31", "MRN-1009",
    "1. Severe hyperlipidaemia (LDL 182, Lp(a) 62)\n2. Type 2 diabetes mellitus (high cardiovascular risk)\n"
    "3. Lumbar degenerative disc disease L4-L5, L5-S1\n4. Penicillin allergy",
    "1. Atorvastatin 40mg (to be uptitrated to 80mg)\n2. Ezetimibe 10mg\n3. Metformin 1000mg BID\n"
    "4. Paracetamol PRN (not NSAIDs — caution with statin interaction)",
    "62-year-old female with high ASCVD risk. LDL 182 mg/dL, Lp(a) 62 (independent CV risk factor). "
    "Diabetic with 10-year ASCVD risk >20%. LDL target <70 mg/dL — requires high-intensity statin + "
    "ezetimibe. PCSK9 inhibitor consideration. Lumbar X-ray: degenerative disc disease L4-L5/L5-S1 — "
    "MRI if radiculopathy persists. ALLERGY: Penicillin (urticaria) — use macrolide/fluoroquinolone alternatives.",
    "2025-02-10",
)

SUMMARY_PT1010 = _summary(
    "PT-1010", "George Martinez", "1960-11-15", "MRN-1010",
    "1. Type 2 diabetes mellitus — poorly controlled (HbA1c 9.2%)\n2. Early diabetic nephropathy (microalbuminuria)\n"
    "3. Early diabetic retinopathy (mild NPDR)\n4. Non-alcoholic fatty liver disease (hepatomegaly)\n"
    "5. MULTIPLE ALLERGIES: Shellfish (anaphylaxis), Sulfonamides (SJS-like), Iodinated contrast",
    "1. Metformin 1000mg BID\n2. Sitagliptin 100mg daily\n3. Semaglutide 0.5mg weekly (newly initiated)\n"
    "4. Lisinopril 10mg daily\n5. Atorvastatin 20mg",
    "COMPLEX PATIENT — MULTIPLE ALLERGY ALERT. 64-year-old male with poorly controlled T2DM HbA1c 9.2%. "
    "Complications: early nephropathy (microalbuminuria 48mg/g), early retinopathy, NAFLD (hepatomegaly "
    "on ultrasound). Added GLP-1 agonist semaglutide and lisinopril for renoprotection. "
    "CRITICAL: SHELLFISH ANAPHYLAXIS — EpiPen prescribed. SULFONAMIDE allergy (SJS-precursor — high severity). "
    "CONTRAST ALLERGY — premedication protocol required for any imaging with IV contrast. Metformin HOLD 48h "
    "before/after contrast.",
    "2025-04-22",
)


def get_all_documents() -> list[dict]:
    """Return all synthetic clinical documents."""
    return [
        # Clinician (10)
        CBC_REPORTS[0], CBC_REPORTS[1], LIVER_REPORT, KIDNEY_REPORT,
        THYROID_REPORT, HEART_REPORT, BMI_REPORT, CBC_NORMAL_REPORT,
        LIPID_REPORT, DIABETES_REPORT,
        # Patient Records (2)
        ASTHMA_RECORD, DISCHARGE_SUMMARY,
        # Food Allergies (6)
        FOOD_ALLERGY_PEANUT, FOOD_ALLERGY_WHEAT, FOOD_ALLERGY_FISH,
        FOOD_ALLERGY_SOY, FOOD_ALLERGY_MILK, FOOD_ALLERGY_GLUTEN,
        # Medication Allergies (3)
        MED_ALLERGY_IBUPROFEN, MED_ALLERGY_PARACETAMOL, MED_ALLERGY_SULFA,
        # Environment Allergies (4)
        ENV_ALLERGY_DUSTMITE, ENV_ALLERGY_POLLEN, ENV_ALLERGY_PET,
        ENV_ALLERGY_COCKROACH,
        # Skin Allergies (4)
        SKIN_ALLERGY_ATOPIC, SKIN_ALLERGY_CONTACT, SKIN_ALLERGY_URTICARIA,
        SKIN_ALLERGY_DRUG_RASH,
        # Radiology (7)
        XRAY_CHEST, CT_ABDOMEN, MRI_BRAIN, XRAY_KNEE,
        ULTRASOUND_THYROID, CT_CHEST_PULM, ULTRASOUND_ABDOMEN,
        # Training (3)
        MEDICAL_GLOSSARY, CLINICAL_GUIDELINES, DRUG_INTERACTIONS,
        # Per-patient allergy records PT-1001 to PT-1010 (10)
        ALLERGY_PT1001, ALLERGY_PT1002, ALLERGY_PT1003, ALLERGY_PT1004,
        ALLERGY_PT1005, ALLERGY_PT1006, ALLERGY_PT1007, ALLERGY_PT1008,
        ALLERGY_PT1009, ALLERGY_PT1010,
        # Per-patient radiology records (7)
        RADIO_PT1001, RADIO_PT1003, RADIO_PT1004, RADIO_PT1006,
        RADIO_PT1009, RADIO_PT1010, RADIO_PT1007,
        # Per-patient summary records (10)
        SUMMARY_PT1001, SUMMARY_PT1002, SUMMARY_PT1003, SUMMARY_PT1004,
        SUMMARY_PT1005, SUMMARY_PT1006, SUMMARY_PT1007, SUMMARY_PT1008,
        SUMMARY_PT1009, SUMMARY_PT1010,
    ]


def save_to_disk() -> None:
    BASE_DIR.mkdir(parents=True, exist_ok=True)
    docs = get_all_documents()
    out_path = BASE_DIR / "clinical_documents.json"
    with open(out_path, "w") as f:
        json.dump(docs, f, indent=2)
    print(f"Saved {len(docs)} documents to {out_path}")


if __name__ == "__main__":
    save_to_disk()
