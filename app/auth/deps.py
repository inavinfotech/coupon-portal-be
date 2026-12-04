from fastapi import Depends, HTTPException, Header, Request, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.application import Application
from app.auth.security import decode_access_token
from app.shared.auth import (
    decode_local_human_token,
    enforce_allowed_domains,
    get_auth_mode,
    verify_sso_token,
)
from app.shared.security import verify_api_secret_cached


def get_current_app(
    request: Request,
    db: Session = Depends(get_db),
    x_api_key: str = Header(None),
    x_api_secret: str = Header(None),
) -> Application:
    if not x_api_key or not x_api_secret:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key and Secret are required in headers (x-api-key, x-api-secret)",
        )

    app = (
        db.query(Application)
        .filter(
            Application.api_key == x_api_key,
            Application.is_active == True,
            Application.deleted_at == None,
        )
        .first()
    )
    if not app or not verify_api_secret_cached(x_api_secret, app.api_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key or Secret",
        )

    enforce_allowed_domains(request, app.allowed_domains)
    return app


async def verify_dashboard_auth(authorization: str = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Valid Bearer token required",
        )

    token = authorization[7:]
    if get_auth_mode() == "sso":
        sso_user = await verify_sso_token(token)
        if sso_user:
            return sso_user
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired SSO token",
        )

    local_user = decode_local_human_token(token)
    if local_user:
        return local_user

    payload = decode_access_token(token)
    if payload and payload.get("sub"):
        return {
            "id": str(payload.get("sub")),
            "email": payload.get("sub"),
            "full_name": "Administrator",
            "role": payload.get("role", "admin"),
            "auth_mode": "local",
        }

    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired token",
    )
