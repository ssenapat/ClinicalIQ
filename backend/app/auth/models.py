from typing import Optional
from pydantic import BaseModel


class TokenData(BaseModel):
    user_id: str
    username: str
    full_name: str
    role: str  # patient | clinician | radiologist | coordinator
    patient_id: Optional[str] = None          # set only for patient role
    authorized_patient_ids: list[str] = []    # set for all roles


class UserInDB(BaseModel):
    user_id: str
    username: str
    full_name: str
    role: str
    patient_id: Optional[str] = None
    authorized_patient_ids: list[str] = []
    hashed_password: str
    is_active: bool = True
