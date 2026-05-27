"""Medical knowledge graph using NetworkX."""
import networkx as nx
from functools import lru_cache


@lru_cache(maxsize=1)
def build_medical_graph() -> nx.DiGraph:
    G = nx.DiGraph()

    # ── Symptom → Condition edges ─────────────────────────────────────────────
    symptom_conditions = [
        ("fatigue", "hypothyroidism"), ("fatigue", "anemia"), ("fatigue", "heart_failure"),
        ("weight_gain", "hypothyroidism"), ("weight_gain", "metabolic_syndrome"),
        ("cold_intolerance", "hypothyroidism"),
        ("pallor", "anemia"), ("pallor", "iron_deficiency_anemia"),
        ("dyspnea", "heart_failure"), ("dyspnea", "asthma"), ("dyspnea", "pulmonary_fibrosis"),
        ("chest_pain", "ACS"), ("chest_pain", "NSTEMI"), ("chest_pain", "angina"),
        ("elevated_troponin", "NSTEMI"), ("elevated_troponin", "myocarditis"),
        ("elevated_BNP", "heart_failure"),
        ("jaundice", "hepatitis"), ("jaundice", "cholestasis"), ("jaundice", "biliary_obstruction"),
        ("elevated_ALT_AST", "hepatitis"), ("elevated_ALT_AST", "NAFLD"),
        ("elevated_creatinine", "CKD"), ("elevated_creatinine", "AKI"),
        ("low_eGFR", "CKD"),
        ("hyperglycemia", "diabetes_mellitus"), ("elevated_HbA1c", "diabetes_mellitus"),
        ("polyphagia", "diabetes_mellitus"), ("polyuria", "diabetes_mellitus"),
        ("urticaria", "allergy"), ("urticaria", "anaphylaxis"), ("urticaria", "chronic_urticaria"),
        ("angioedema", "anaphylaxis"), ("angioedema", "ACE_inhibitor_reaction"),
        ("wheezing", "asthma"), ("wheezing", "anaphylaxis"),
        ("rash", "contact_dermatitis"), ("rash", "drug_reaction"), ("rash", "atopic_dermatitis"),
        ("headache", "brain_lesion"), ("seizure", "brain_lesion"), ("seizure", "epilepsy"),
        ("knee_pain", "osteoarthritis"), ("knee_pain", "rheumatoid_arthritis"),
        ("dry_cough", "pulmonary_fibrosis"), ("dry_cough", "ACE_inhibitor_effect"),
        ("bibasilar_crackles", "pulmonary_fibrosis"), ("bibasilar_crackles", "heart_failure"),
        ("neutrophilia", "bacterial_infection"), ("neutrophilia", "inflammation"),
        ("lymphopenia", "viral_infection"), ("lymphopenia", "immunosuppression"),
        ("microcytic_anemia", "iron_deficiency_anemia"), ("microcytic_anemia", "thalassemia"),
        ("elevated_TSH", "hypothyroidism"), ("low_TSH", "hyperthyroidism"),
        ("elevated_anti_TPO", "hashimotos_thyroiditis"),
    ]
    for symptom, condition in symptom_conditions:
        G.add_edge(symptom, condition, relation="indicates")
        G.nodes[symptom]["type"] = "symptom"
        G.nodes[condition]["type"] = "condition"

    # ── Condition → Treatment edges ───────────────────────────────────────────
    treatments = [
        ("hypothyroidism", "levothyroxine"),
        ("hashimotos_thyroiditis", "levothyroxine"),
        ("iron_deficiency_anemia", "iron_supplementation"),
        ("iron_deficiency_anemia", "dietary_modification"),
        ("diabetes_mellitus", "metformin"),
        ("diabetes_mellitus", "GLP1_agonist"),
        ("diabetes_mellitus", "SGLT2_inhibitor"),
        ("diabetes_mellitus", "insulin"),
        ("heart_failure", "ACE_inhibitor"),
        ("heart_failure", "ARB"),
        ("heart_failure", "beta_blocker"),
        ("heart_failure", "diuretic"),
        ("heart_failure", "SGLT2_inhibitor"),
        ("heart_failure", "sacubitril_valsartan"),
        ("ACS", "aspirin"),
        ("ACS", "P2Y12_inhibitor"),
        ("ACS", "anticoagulant"),
        ("ACS", "statin"),
        ("asthma", "ICS"),
        ("asthma", "LABA"),
        ("asthma", "SABA_rescue"),
        ("asthma", "montelukast"),
        ("CKD", "ACE_inhibitor"),
        ("CKD", "ARB"),
        ("anaphylaxis", "epinephrine"),
        ("anaphylaxis", "antihistamine"),
        ("anaphylaxis", "corticosteroid"),
        ("atopic_dermatitis", "topical_corticosteroid"),
        ("atopic_dermatitis", "emollient"),
        ("atopic_dermatitis", "dupilumab"),
        ("pulmonary_fibrosis", "nintedanib"),
        ("pulmonary_fibrosis", "pirfenidone"),
        ("osteoarthritis", "physiotherapy"),
        ("osteoarthritis", "NSAIDs"),
        ("osteoarthritis", "joint_replacement"),
        ("hepatitis", "antivirals"),
        ("NAFLD", "lifestyle_modification"),
    ]
    for condition, treatment in treatments:
        G.add_edge(condition, treatment, relation="treated_by")
        G.nodes[treatment]["type"] = "treatment"

    # ── Drug Contraindications ─────────────────────────────────────────────────
    contraindications = [
        ("NSAIDs", "CKD", "worsens renal function"),
        ("NSAIDs", "heart_failure", "causes fluid retention"),
        ("NSAIDs", "AERD", "triggers bronchospasm"),
        ("NSAIDs", "peptic_ulcer", "causes GI bleeding"),
        ("metformin", "CKD_stage4_5", "lactic acidosis risk eGFR<30"),
        ("ACE_inhibitor", "pregnancy", "fetopathy risk"),
        ("ARB", "pregnancy", "fetopathy risk"),
        ("beta_blocker", "decompensated_asthma", "bronchospasm"),
        ("sulfonamide_antibiotic", "SJS_history", "life-threatening reaction"),
        ("aspirin", "AERD", "triggers bronchospasm - Samter's triad"),
        ("warfarin", "NSAIDs", "major bleeding risk"),
    ]
    for drug, contraindication, reason in contraindications:
        G.add_edge(drug, contraindication, relation="contraindicated_in", reason=reason)
        G.nodes[drug]["type"] = "medication"

    # ── Drug Cross-reactivities ───────────────────────────────────────────────
    cross_reactivities = [
        ("peanut", "tree_nut", "HIGH - 25-40%"),
        ("peanut", "lupine", "MODERATE"),
        ("NSAIDs", "NSAIDs_class", "HIGH - COX-1 class effect (AERD)"),
        ("penicillin", "cephalosporin", "LOW - 1-2%"),
        ("penicillin", "carbapenem", "VERY LOW - <1%"),
        ("fish", "fish_all_species", "HIGH - parvalbumin pan-allergen"),
        ("cow_milk", "goat_milk", "VERY HIGH - 90%"),
        ("cow_milk", "sheep_milk", "VERY HIGH - 90%"),
        ("latex", "banana", "MODERATE - latex-fruit syndrome"),
        ("latex", "avocado", "MODERATE - latex-fruit syndrome"),
        ("birch_pollen", "apple", "MODERATE - oral allergy syndrome"),
        ("birch_pollen", "pear", "MODERATE - oral allergy syndrome"),
    ]
    for allergen1, allergen2, level in cross_reactivities:
        G.add_edge(allergen1, allergen2, relation="cross_reacts_with", level=level)

    return G


def get_cross_reactivities(allergen: str) -> list[dict]:
    G = build_medical_graph()
    allergen_lower = allergen.lower().replace(" ", "_")
    results = []
    for node in G.nodes:
        if allergen_lower in node:
            for _, target, data in G.out_edges(node, data=True):
                if data.get("relation") == "cross_reacts_with":
                    results.append({
                        "allergen": node,
                        "cross_reacts_with": target,
                        "level": data.get("level", "Unknown"),
                    })
    return results


def get_contraindications(drug: str) -> list[dict]:
    G = build_medical_graph()
    drug_lower = drug.lower().replace(" ", "_")
    results = []
    for node in G.nodes:
        if drug_lower in node:
            for _, target, data in G.out_edges(node, data=True):
                if data.get("relation") == "contraindicated_in":
                    results.append({
                        "drug": node,
                        "contraindicated_in": target,
                        "reason": data.get("reason", ""),
                    })
    return results


def get_differential_diagnoses(symptoms: list[str]) -> list[str]:
    G = build_medical_graph()
    condition_scores: dict[str, int] = {}
    for symptom in symptoms:
        sym_lower = symptom.lower().replace(" ", "_")
        for node in G.nodes:
            if sym_lower in node and G.nodes[node].get("type") == "symptom":
                for _, condition, data in G.out_edges(node, data=True):
                    if data.get("relation") == "indicates":
                        condition_scores[condition] = condition_scores.get(condition, 0) + 1

    sorted_conditions = sorted(condition_scores.items(), key=lambda x: x[1], reverse=True)
    return [c for c, _ in sorted_conditions[:5]]
