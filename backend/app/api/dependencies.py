from fastapi import Header, HTTPException
from app.models.schemas import UserRole

ROLE_HEADER = "X-User-Role"

VALID_ROLES = {r.value for r in UserRole}


def get_role_from_header(x_user_role: str = Header(default="patient")) -> str:
    role = x_user_role.lower()
    if role not in VALID_ROLES:
        raise HTTPException(status_code=400, detail=f"Invalid role. Must be one of: {sorted(VALID_ROLES)}")
    return role
