from datetime import datetime, timezone
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.coupon import Coupon
from app.models.coupon_usage import CouponUsage
from app.schemas.validation import ValidateCouponRequest
import logging

logger = logging.getLogger("coupon-service")

def validate_coupon_rules(
    db: Session,
    coupon: Coupon,
    request: ValidateCouponRequest,
    client_app = None
) -> tuple[bool, float, str]:
    """
    Validates rules for a coupon and returns (is_valid, discount_amount, message).
    """
    # 1. Check active flag
    if not coupon.is_active:
        return False, 0.0, "Coupon is inactive"

    # 2. Check validity dates (timezone-aware comparison)
    now = datetime.now(timezone.utc)
    
    # Standardise coupon datetime objects as timezone aware (UTC) if they aren't
    valid_from = coupon.valid_from
    if valid_from and valid_from.tzinfo is None:
        valid_from = valid_from.replace(tzinfo=timezone.utc)
        
    valid_to = coupon.valid_to
    if valid_to and valid_to.tzinfo is None:
        valid_to = valid_to.replace(tzinfo=timezone.utc)

    if valid_from and now < valid_from:
        return False, 0.0, "Coupon is not active yet"
        
    if valid_to and now > valid_to:
        return False, 0.0, "Coupon has expired"

    # 3. Check global usage limit
    if coupon.usage_limit is not None and coupon.used_count >= coupon.usage_limit:
        return False, 0.0, "Coupon overall usage limit reached"

    # 4. Check subtotal requirement
    if request.subtotal < coupon.min_order_amount:
        return False, 0.0, f"Subtotal is less than minimum required amount of {coupon.min_order_amount}"

    # 5. Check app restrictions (standalone app_id validation)
    coupon_app = coupon.app_restriction
    if coupon_app and coupon_app.lower() != "global":
        allowed = False
        # Match client_app's ID or API Key
        if client_app:
            if str(client_app.id) == coupon_app or client_app.api_key == coupon_app:
                allowed = True
            
        if not allowed:
            return False, 0.0, "Coupon is only valid for authorized application checkouts"

    # 6. Check per-user limit
    user_usages = db.query(CouponUsage).filter(
        CouponUsage.coupon_id == coupon.id,
        CouponUsage.user_id == request.user_id,
        CouponUsage.status == "claimed"
    ).count()
    
    if coupon.user_usage_limit is not None and user_usages >= coupon.user_usage_limit:
        return False, 0.0, f"You have reached the maximum usage limit of {coupon.user_usage_limit} for this coupon"

    # 7. Check restricted items if any
    # restricted_items format could be e.g. {"courses": [12, 13]} or {"products": ["prod_abc"]}
    if coupon.restricted_items:
        # Check if the cart has items and matches
        if not request.items:
            return False, 0.0, "Coupon is restricted to specific items, but no items were supplied"
        
        # Parse restricted items keys and values
        # e.g., if any of the items in request.items matches restricted IDs
        # For simplicity, we search for item.id in any lists defined inside restricted_items
        restricted_ids = []
        if isinstance(coupon.restricted_items, dict):
            for key, val in coupon.restricted_items.items():
                if isinstance(val, list):
                    restricted_ids.extend([str(v) for v in val])
                elif isinstance(val, (str, int)):
                    restricted_ids.append(str(val))
        
        if restricted_ids:
            has_matching_item = False
            for item in request.items:
                if str(item.id) in restricted_ids:
                    has_matching_item = True
                    break
            if not has_matching_item:
                return False, 0.0, "None of the items in your cart qualify for this coupon"

    # 8. Calculate discount amount
    discount_amount = 0.0
    if coupon.discount_type == "percentage":
        discount_amount = request.subtotal * (coupon.discount_value / 100.0)
        # Apply cap if max_discount_amount is set
        if coupon.max_discount_amount is not None:
            discount_amount = min(discount_amount, coupon.max_discount_amount)
    elif coupon.discount_type == "fixed":
        discount_amount = min(coupon.discount_value, request.subtotal) # Discount cannot exceed total price
        
    return True, round(discount_amount, 2), "Coupon applied successfully"
