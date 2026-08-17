from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.auth.deps import get_current_app
from app.models.application import Application
from app.schemas.validation import ValidateCouponRequest, ValidateCouponResponse
from app.services.coupon_service import validate_coupon

router = APIRouter()

@router.post("/validate", response_model=ValidateCouponResponse)
def validate_coupon_endpoint(
    request: ValidateCouponRequest,
    db: Session = Depends(get_db),
    # Require authentication from client app calling us
    client_app: Application = Depends(get_current_app)
):
    """
    Validates coupon and logs a pending checkout usage context.
    """
    result = validate_coupon(db, request, client_app=client_app)
    return result
