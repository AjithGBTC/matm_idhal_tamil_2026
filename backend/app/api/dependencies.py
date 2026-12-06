import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import decode_access_token
from app.models import AdminUser, MemberProfile

bearer = HTTPBearer(auto_error=False)


def get_current_principal(credentials: HTTPAuthorizationCredentials | None = Depends(bearer), db: Session = Depends(get_db)) -> dict:
    if credentials is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    try:
        claims = decode_access_token(credentials.credentials)
        user_id = int(claims["sub"])
    except (jwt.PyJWTError, KeyError, ValueError, RuntimeError):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired access token") from None

    role = claims.get("role")
    if role == "member":
        profile = db.get(MemberProfile, user_id)
        if profile is None or not profile.is_active:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account is unavailable")
        return {
            "id": profile.id,
            "email": profile.email or profile.mobile,
            "role": "member",
            "tenant_id": profile.tenant_id,
            "permissions": claims.get("permissions", ["member.view", "member.edit"]),
        }

    user = db.get(AdminUser, user_id)
    if user is None or not user.is_active:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Account is unavailable")
    if user.role != role or user.tenant_id != claims.get("tenant_id"):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Session is no longer valid")
    return {"id": user.id, "email": user.email, "role": user.role, "tenant_id": user.tenant_id, "permissions": user.permissions}
