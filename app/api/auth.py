from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.auth.deps import verify_dashboard_auth
from app.db.session import get_db
from app.shared.auth import (
    authenticate_local_user_sync,
    authenticate_sso_user,
    get_auth_mode,
    issue_local_login_response,
)

router = APIRouter()

class LoginRequest(BaseModel):
    email: str
    password: str


@router.get("/mode")
def auth_mode():
    return {"auth_mode": get_auth_mode(), "service": "portal-coupon"}


@router.post("/login")
async def login(request: LoginRequest, db: Session = Depends(get_db)):
    if get_auth_mode() == "sso":
        res = await authenticate_sso_user(request.email, request.password)
        return {
            "status": "success",
            "email": res["user"]["email"],
            "access_token": res["access_token"],
            "token_type": "bearer",
            "auth_mode": "sso",
            "user": res["user"],
        }

    user = authenticate_local_user_sync(db, request.email, request.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Email or Password",
        )
    res = issue_local_login_response(user)
    return {
        "status": "success",
        "email": user["email"],
        "access_token": res["access_token"],
        "token_type": "bearer",
        "auth_mode": "local",
        "user": user,
    }


@router.get("/verify")
def verify(user=Depends(verify_dashboard_auth)):
    return {"status": "authenticated", "user": user}
