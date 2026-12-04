from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.auth.deps import get_current_app
from app.models.application import Application
from app.schemas.validation import ClaimCouponRequest, ClaimCouponResponse
from app.services.coupon_service import claim_coupon

router = APIRouter()

@router.post("/claim", response_model=ClaimCouponResponse)
def claim_coupon_endpoint(
    request: ClaimCouponRequest,
    db: Session = Depends(get_db),
    # Require authentication from client app calling us
    client_app: Application = Depends(get_current_app)
):
    """
    Logs final status of coupon usage as claimed upon payment verification.
    """
    result = claim_coupon(db, request, client_app=client_app)
    return result
