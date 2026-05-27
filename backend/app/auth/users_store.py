"""In-memory user store with pre-seeded test users for all roles."""
import bcrypt
from app.auth.models import UserInDB


def _h(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))


# ── Patient info registry (used by /patients endpoint) ───────────────────────

PATIENTS_INFO: dict[str, dict] = {
    "PT-1001": {"patient_name": "James Anderson",  "dob": "1978-06-20", "mrn": "MRN-1001"},
    "PT-1002": {"patient_name": "Maria Santos",    "dob": "1992-11-05", "mrn": "MRN-1002"},
    "PT-1003": {"patient_name": "David Kim",       "dob": "1965-03-30", "mrn": "MRN-1003"},
    "PT-1004": {"patient_name": "Helen Torres",    "dob": "1958-09-14", "mrn": "MRN-1004"},
    "PT-1005": {"patient_name": "Susan Wright",    "dob": "1980-07-22", "mrn": "MRN-1005"},
    "PT-1006": {"patient_name": "Robert Johnson",  "dob": "1955-12-08", "mrn": "MRN-1006"},
    "PT-1007": {"patient_name": "Patricia Lee",    "dob": "1975-04-17", "mrn": "MRN-1007"},
    "PT-1008": {"patient_name": "Thomas Garcia",   "dob": "1990-02-28", "mrn": "MRN-1008"},
    "PT-1009": {"patient_name": "Barbara White",   "dob": "1962-08-31", "mrn": "MRN-1009"},
    "PT-1010": {"patient_name": "George Martinez", "dob": "1960-11-15", "mrn": "MRN-1010"},
}

# Passwords are hashed at module load time (once per process start).
_PATIENT_PW  = _h("Patient@2024")
_DOCTOR_PW   = _h("Doctor@2024")
_RADIOL_PW   = _h("Radiol@2024")
_COORD_PW    = _h("Coord@2024")

# ── User accounts ─────────────────────────────────────────────────────────────

USERS: dict[str, UserInDB] = {
    # ── Patients ────────────────────────────────────────────────────────────
    "patient.james": UserInDB(
        user_id="usr-pt-1001", username="patient.james",
        full_name="James Anderson", role="patient",
        patient_id="PT-1001", authorized_patient_ids=["PT-1001"],
        hashed_password=_PATIENT_PW,
    ),
    "patient.maria": UserInDB(
        user_id="usr-pt-1002", username="patient.maria",
        full_name="Maria Santos", role="patient",
        patient_id="PT-1002", authorized_patient_ids=["PT-1002"],
        hashed_password=_PATIENT_PW,
    ),
    "patient.david": UserInDB(
        user_id="usr-pt-1003", username="patient.david",
        full_name="David Kim", role="patient",
        patient_id="PT-1003", authorized_patient_ids=["PT-1003"],
        hashed_password=_PATIENT_PW,
    ),
    "patient.helen": UserInDB(
        user_id="usr-pt-1004", username="patient.helen",
        full_name="Helen Torres", role="patient",
        patient_id="PT-1004", authorized_patient_ids=["PT-1004"],
        hashed_password=_PATIENT_PW,
    ),
    "patient.susan": UserInDB(
        user_id="usr-pt-1005", username="patient.susan",
        full_name="Susan Wright", role="patient",
        patient_id="PT-1005", authorized_patient_ids=["PT-1005"],
        hashed_password=_PATIENT_PW,
    ),
    "patient.robert": UserInDB(
        user_id="usr-pt-1006", username="patient.robert",
        full_name="Robert Johnson", role="patient",
        patient_id="PT-1006", authorized_patient_ids=["PT-1006"],
        hashed_password=_PATIENT_PW,
    ),
    "patient.patricia": UserInDB(
        user_id="usr-pt-1007", username="patient.patricia",
        full_name="Patricia Lee", role="patient",
        patient_id="PT-1007", authorized_patient_ids=["PT-1007"],
        hashed_password=_PATIENT_PW,
    ),
    "patient.thomas": UserInDB(
        user_id="usr-pt-1008", username="patient.thomas",
        full_name="Thomas Garcia", role="patient",
        patient_id="PT-1008", authorized_patient_ids=["PT-1008"],
        hashed_password=_PATIENT_PW,
    ),
    "patient.barbara": UserInDB(
        user_id="usr-pt-1009", username="patient.barbara",
        full_name="Barbara White", role="patient",
        patient_id="PT-1009", authorized_patient_ids=["PT-1009"],
        hashed_password=_PATIENT_PW,
    ),
    "patient.george": UserInDB(
        user_id="usr-pt-1010", username="patient.george",
        full_name="George Martinez", role="patient",
        patient_id="PT-1010", authorized_patient_ids=["PT-1010"],
        hashed_password=_PATIENT_PW,
    ),
    # ── Clinicians ──────────────────────────────────────────────────────────
    "dr.mitchell": UserInDB(
        user_id="usr-dr-001", username="dr.mitchell",
        full_name="Dr. Sarah Mitchell", role="clinician",
        authorized_patient_ids=["PT-1001", "PT-1002", "PT-1003"],
        hashed_password=_DOCTOR_PW,
    ),
    "dr.chen": UserInDB(
        user_id="usr-dr-002", username="dr.chen",
        full_name="Dr. Robert Chen", role="clinician",
        authorized_patient_ids=["PT-1004", "PT-1005", "PT-1006"],
        hashed_password=_DOCTOR_PW,
    ),
    "dr.park": UserInDB(
        user_id="usr-dr-003", username="dr.park",
        full_name="Dr. Lisa Park", role="clinician",
        authorized_patient_ids=["PT-1007", "PT-1008", "PT-1009", "PT-1010"],
        hashed_password=_DOCTOR_PW,
    ),
    # ── Radiologists ────────────────────────────────────────────────────────
    "rad.reed": UserInDB(
        user_id="usr-rad-001", username="rad.reed",
        full_name="Dr. Alan Reed", role="radiologist",
        authorized_patient_ids=["PT-1001", "PT-1003", "PT-1005", "PT-1007", "PT-1009"],
        hashed_password=_RADIOL_PW,
    ),
    "rad.patel": UserInDB(
        user_id="usr-rad-002", username="rad.patel",
        full_name="Dr. Priya Patel", role="radiologist",
        authorized_patient_ids=["PT-1002", "PT-1004", "PT-1006", "PT-1008", "PT-1010"],
        hashed_password=_RADIOL_PW,
    ),
    # ── Care Coordinators ───────────────────────────────────────────────────
    "coord.chen": UserInDB(
        user_id="usr-co-001", username="coord.chen",
        full_name="Amy Chen (Coordinator)", role="coordinator",
        authorized_patient_ids=["PT-1001", "PT-1002", "PT-1003", "PT-1004", "PT-1005"],
        hashed_password=_COORD_PW,
    ),
    "coord.davis": UserInDB(
        user_id="usr-co-002", username="coord.davis",
        full_name="Mark Davis (Coordinator)", role="coordinator",
        authorized_patient_ids=["PT-1006", "PT-1007", "PT-1008", "PT-1009", "PT-1010"],
        hashed_password=_COORD_PW,
    ),
}


def get_user(username: str) -> UserInDB | None:
    return USERS.get(username)
