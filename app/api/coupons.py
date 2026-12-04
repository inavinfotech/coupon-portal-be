from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import or_
from sqlalchemy.orm import Session
from typing import List, Optional
from app.db.session import get_db
from app.auth.deps import verify_dashboard_auth
from app.models.coupon import Coupon
from app.schemas.coupon import CouponResponse, CouponCreate, CouponUpdate, CouponStatusUpdate

router = APIRouter()

@router.get("/", response_model=List[CouponResponse])
def list_coupons(
    response: Response,
    skip: int = 0,
    limit: int = 100,
    search: Optional[str] = None,
    app_restriction: Optional[str] = None,
    db: Session = Depends(get_db),
    auth=Depends(verify_dashboard_auth),
):
    """
    List coupons with optional pagination and filtering.
    """
    query = db.query(Coupon)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(or_(Coupon.code.ilike(term), Coupon.description.ilike(term)))
    if app_restriction and app_restriction != "ALL":
        query = query.filter(Coupon.app_restriction == app_restriction)
    response.headers["X-Total-Count"] = str(query.count())
    return query.order_by(Coupon.created_at.desc()).offset(skip).limit(limit).all()

@router.get("/{coupon_id}", response_model=CouponResponse)
def get_coupon(
    coupon_id: int,
    db: Session = Depends(get_db),
    auth: bool = Depends(verify_dashboard_auth)
):
    """
    Get a single coupon.
    """
    coupon = db.query(Coupon).filter(Coupon.id == coupon_id).first()
    if not coupon:
        raise HTTPException(status_code=404, detail="Coupon not found")
    return coupon

@router.post("/", response_model=CouponResponse, status_code=status.HTTP_201_CREATED)
def create_coupon(
    request: CouponCreate,
    db: Session = Depends(get_db),
    auth: bool = Depends(verify_dashboard_auth)
):
    """
    Create a new coupon.
    """
    # Check if coupon code already exists
    existing = db.query(Coupon).filter(Coupon.code == request.code).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Coupon code '{request.code}' already exists")
        
    coupon = Coupon(**request.dict())
    db.add(coupon)
    db.commit()
    db.refresh(coupon)
    return coupon

@router.put("/{coupon_id}", response_model=CouponResponse)
def update_coupon(
    coupon_id: int,
    request: CouponUpdate,
    db: Session = Depends(get_db),
    auth: bool = Depends(verify_dashboard_auth)
):
    """
    Update a coupon.
    """
    coupon = db.query(Coupon).filter(Coupon.id == coupon_id).first()
    if not coupon:
        raise HTTPException(status_code=404, detail="Coupon not found")
        
    update_data = request.dict(exclude_unset=True)
    
    if "code" in update_data and update_data["code"] != coupon.code:
        # Code changed, check uniqueness
        existing = db.query(Coupon).filter(Coupon.code == update_data["code"]).first()
        if existing:
            raise HTTPException(status_code=400, detail=f"Coupon code '{update_data['code']}' already exists")
            
    for key, value in update_data.items():
        setattr(coupon, key, value)
        
    db.commit()
    db.refresh(coupon)
    return coupon

@router.put("/{coupon_id}/status", response_model=CouponResponse)
def toggle_coupon_status(
    coupon_id: int,
    status_update: CouponStatusUpdate,
    db: Session = Depends(get_db),
    auth: bool = Depends(verify_dashboard_auth)
):
    """
    Enable/disable a coupon.
    """
    coupon = db.query(Coupon).filter(Coupon.id == coupon_id).first()
    if not coupon:
        raise HTTPException(status_code=404, detail="Coupon not found")
        
    coupon.is_active = status_update.is_active
    db.commit()
    db.refresh(coupon)
    return coupon

@router.delete("/{coupon_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_coupon(
    coupon_id: int,
    db: Session = Depends(get_db),
    auth: bool = Depends(verify_dashboard_auth)
):
    """
    Delete a coupon.
    """
    coupon = db.query(Coupon).filter(Coupon.id == coupon_id).first()
    if not coupon:
        raise HTTPException(status_code=404, detail="Coupon not found")
        
    db.delete(coupon)
    db.commit()
    return None
