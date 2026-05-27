from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from typing import Optional
from app.auth.dependencies import get_current_user, require_patient_access
from app.auth.models import TokenData
from app.data.notes_store import add_note, get_notes

router = APIRouter(prefix="/clinical", tags=["notes"])

ALLOWED_ROLES = {"clinician", "radiologist", "coordinator", "patient"}


class NoteCreateRequest(BaseModel):
    patient_id: str
    content: str = Field(..., min_length=5, max_length=5000)
    note_type: str = "observation"  # observation | addendum | follow_up | care_plan | override
    query_context: Optional[str] = None


class NoteResponse(BaseModel):
    note_id: str
    patient_id: str
    author_id: str
    author_name: str
    author_role: str
    content: str
    note_type: str
    query_context: Optional[str]
    created_at: str


@router.post("/notes", response_model=NoteResponse)
def create_note(
    request: NoteCreateRequest,
    current_user: TokenData = Depends(get_current_user),
):
    require_patient_access(request.patient_id, current_user)
    note = add_note(
        patient_id=request.patient_id,
        author_id=current_user.user_id,
        author_name=current_user.full_name,
        author_role=current_user.role,
        content=request.content,
        note_type=request.note_type,
        query_context=request.query_context,
    )
    return NoteResponse(**note)


@router.get("/notes/{patient_id}", response_model=list[NoteResponse])
def list_notes(
    patient_id: str,
    current_user: TokenData = Depends(get_current_user),
):
    require_patient_access(patient_id, current_user)
    return [NoteResponse(**n) for n in get_notes(patient_id)]
