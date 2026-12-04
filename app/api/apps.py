from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.db.session import get_db
from app.auth.deps import verify_dashboard_auth
from app.auth.security import generate_api_key, generate_api_secret, get_secret_hash
from app.models.application import Application
from app.schemas.application import (
    ApplicationResponse,
    ApplicationCreate,
    ApplicationUpdate,
    AppStatusUpdate,
)

router = APIRouter()

@router.get("/", response_model=List[ApplicationResponse])
def list_applications(
    db: Session = Depends(get_db),
    auth: bool = Depends(verify_dashboard_auth)
):
    """
    List all client applications.
    """
    return db.query(Application).filter(Application.deleted_at == None).all()

@router.post("/", response_model=ApplicationResponse, status_code=status.HTTP_201_CREATED)
def create_application(
    request: ApplicationCreate,
    db: Session = Depends(get_db),
    auth: bool = Depends(verify_dashboard_auth)
):
    """
    Create a new application registry, generating API Key and plain secret.
    """
    api_key = generate_api_key()
    plain_secret = generate_api_secret()
    hashed_secret = get_secret_hash(plain_secret)
    
    app = Application(
        name=request.name,
        api_key=api_key,
        api_secret=hashed_secret,
        is_active=request.is_active,
        is_live_mode=request.is_live_mode,
        allowed_domains=request.allowed_domains
    )
    
    db.add(app)
    db.commit()
    db.refresh(app)
    
    # We populate the response with the plain secret once for verification
    response_data = ApplicationResponse.from_orm(app)
    response_data.api_secret = plain_secret
    return response_data

@router.put("/{app_id}/status", response_model=ApplicationResponse)
def update_application_status(
    app_id: str,
    status_update: AppStatusUpdate,
    db: Session = Depends(get_db),
    auth: bool = Depends(verify_dashboard_auth)
):
    """
    Enable/disable an application.
    """
    app = db.query(Application).filter(Application.id == app_id, Application.deleted_at == None).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
        
    app.is_active = status_update.is_active
    db.commit()
    db.refresh(app)
    return app


@router.put("/{app_id}", response_model=ApplicationResponse)
def update_application(
    app_id: str,
    payload: ApplicationUpdate,
    db: Session = Depends(get_db),
    auth=Depends(verify_dashboard_auth),
):
    app = db.query(Application).filter(Application.id == app_id, Application.deleted_at == None).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(app, k, v)
    db.commit()
    db.refresh(app)
    return app


@router.post("/{app_id}/regenerate-secret", response_model=ApplicationResponse)
def regenerate_secret(
    app_id: str,
    db: Session = Depends(get_db),
    auth=Depends(verify_dashboard_auth),
):
    app = db.query(Application).filter(Application.id == app_id, Application.deleted_at == None).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    plain_secret = generate_api_secret()
    app.api_secret = get_secret_hash(plain_secret)
    db.commit()
    db.refresh(app)
    resp = ApplicationResponse.model_validate(app)
    resp.api_secret = plain_secret
    return resp

@router.delete("/{app_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_application(
    app_id: str,
    db: Session = Depends(get_db),
    auth: bool = Depends(verify_dashboard_auth)
):
    """
    Soft-delete an application.
    """
    app = db.query(Application).filter(Application.id == app_id, Application.deleted_at == None).first()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
        
    # Mark deleted
    from datetime import datetime
    app.deleted_at = datetime.now()
    db.commit()
    return None
