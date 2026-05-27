from datetime import datetime, timedelta, timezone
from jose import JWTError, jwt
from app.config import get_settings
from app.auth.models import TokenData

_ALGORITHM = "HS256"


def create_access_token(data: dict) -> str:
    s = get_settings()
    payload = data.copy()
    payload["exp"] = datetime.now(timezone.utc) + timedelta(minutes=s.jwt_expire_minutes)
    return jwt.encode(payload, s.jwt_secret, algorithm=_ALGORITHM)


def decode_access_token(token: str) -> TokenData:
    s = get_settings()
    try:
        payload = jwt.decode(token, s.jwt_secret, algorithms=[_ALGORITHM])
    except JWTError:
        raise ValueError("Invalid or expired token")
    return TokenData(
        user_id=payload["user_id"],
        username=payload["sub"],
        full_name=payload["full_name"],
        role=payload["role"],
        patient_id=payload.get("patient_id"),
        authorized_patient_ids=payload.get("authorized_patient_ids", []),
    )
