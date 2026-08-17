from fastapi import Depends, HTTPException, Header, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.models.application import Application
from app.auth.security import verify_secret, decode_access_token
import os
from typing import Optional

def get_current_app(
    db: Session = Depends(get_db),
    x_api_key: str = Header(None),
    x_api_secret: str = Header(None)
) -> Application:
    if not x_api_key or not x_api_secret:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key and Secret are required in headers (x-api-key, x-api-secret)"
        )
    
    app = db.query(Application).filter(Application.api_key == x_api_key, Application.is_active == True).first()
    if not app or not verify_secret(x_api_secret, app.api_secret):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API Key or Secret"
        )
    
    return app

def verify_dashboard_auth(
    authorization: str = Header(None),
    # Backward compatibility fallback
    x_dashboard_email: str = Header(None),
    x_dashboard_password: str = Header(None)
):
    # Try JWT Bearer token first
    if authorization and authorization.startswith("Bearer "):
        token = authorization[7:]
        payload = decode_access_token(token)
        if payload and payload.get("sub"):
            return True
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    
    # Fallback to email/password headers if provided
    if x_dashboard_email and x_dashboard_password:
        expected_email = os.getenv("DASHBOARD_EMAIL", "admin@svarp.org")
        expected_pass = os.getenv("DASHBOARD_PASSWORD", "admin@123")
        
        if x_dashboard_email == expected_email and x_dashboard_password == expected_pass:
            return True
            
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Valid Bearer token or Dashboard credentials required"
    )
