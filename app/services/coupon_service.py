from sqlalchemy.orm import Session
from app.models.coupon import Coupon
from app.models.coupon_usage import CouponUsage
from app.schemas.validation import ValidateCouponRequest, ClaimCouponRequest
from app.services.validation_engine import validate_coupon_rules
from app.exceptions import CouponNotFoundException, CouponException
import logging

logger = logging.getLogger("coupon-service")

def validate_coupon(db: Session, request: ValidateCouponRequest, client_app = None) -> dict:
    """
    Validates coupon code, subtotal, and cart constraints.
    """
    code_upper = request.code.strip().upper() if request.code else ""
    coupon = db.query(Coupon).filter(Coupon.code == code_upper).first()
    if not coupon:
        raise CouponNotFoundException(request.code)
        
    is_valid, discount_amount, message = validate_coupon_rules(db, coupon, request, client_app=client_app)
    
    # Create or update a pending usage record to track user checkout intent
    if is_valid:
        # Check if there is already a pending claim
        existing_pending = db.query(CouponUsage).filter(
            CouponUsage.coupon_id == coupon.id,
            CouponUsage.user_id == request.user_id,
            CouponUsage.status == "pending"
        ).first()
        
        if existing_pending:
            existing_pending.discount_amount = discount_amount
        else:
            pending_usage = CouponUsage(
                coupon_id=coupon.id,
                user_id=request.user_id,
                discount_amount=discount_amount,
                status="pending"
            )
            db.add(pending_usage)
            
        try:
            db.commit()
        except Exception as e:
            logger.error(f"Error creating pending usage log: {e}")
            db.rollback()
                
    return {
        "valid": is_valid,
        "discount_amount": discount_amount,
        "final_amount": max(0.0, request.subtotal - discount_amount),
        "coupon_id": coupon.id if is_valid else None,
        "message": message
    }

def claim_coupon(db: Session, request: ClaimCouponRequest) -> dict:
    """
    Marks a coupon as successfully claimed after payment verification.
    """
    coupon = db.query(Coupon).filter(Coupon.id == request.coupon_id).first()
    if not coupon:
        raise CouponNotFoundException(str(request.coupon_id))
        
    if not request.payment_verified:
        raise CouponException("Payment not verified; coupon claim cancelled.")
        
    # Check if there is a pending usage for this user and coupon
    usage = db.query(CouponUsage).filter(
        CouponUsage.coupon_id == coupon.id,
        CouponUsage.user_id == request.user_id,
        CouponUsage.status == "pending"
    ).first()
    
    if usage:
        # Update existing pending record
        usage.order_id = request.order_id
        usage.status = "claimed"
    else:
        # Create a direct claimed record if no pending record was found
        # (Assuming standard fixed or default value if no validation context)
        default_discount = coupon.discount_value if coupon.discount_type == "fixed" else 0.0
        usage = CouponUsage(
            coupon_id=coupon.id,
            user_id=request.user_id,
            order_id=request.order_id,
            discount_amount=default_discount,
            status="claimed"
        )
        db.add(usage)
        
    # Increment used count
    coupon.used_count += 1
    
    try:
        db.commit()
        db.refresh(coupon)
        logger.info(f"Coupon {coupon.code} claimed by user {request.user_id} for order {request.order_id}")
        return {
            "status": "success",
            "message": "Coupon usage logged and claim completed"
        }
    except Exception as e:
        db.rollback()
        logger.error(f"Error logging coupon claim: {e}")
        raise CouponException(f"Database error claiming coupon: {str(e)}")
