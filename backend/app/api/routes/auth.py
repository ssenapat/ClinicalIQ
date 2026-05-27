from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from app.auth.users_store import get_user, verify_password
from app.auth.jwt_handler import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])


class LoginRequest(BaseModel):
    username: str
    password: str


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict


@router.post("/login", response_model=LoginResponse)
def login(request: LoginRequest):
    user = get_user(request.username)
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Account disabled")

    token = create_access_token({
        "sub": user.username,
        "user_id": user.user_id,
        "full_name": user.full_name,
        "role": user.role,
        "patient_id": user.patient_id,
        "authorized_patient_ids": user.authorized_patient_ids,
    })

    return LoginResponse(
        access_token=token,
        user={
            "user_id": user.user_id,
            "username": user.username,
            "full_name": user.full_name,
            "role": user.role,
            "patient_id": user.patient_id,
            "authorized_patient_ids": user.authorized_patient_ids,
        },
    )
