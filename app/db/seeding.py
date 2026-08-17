from app.db.session import SessionLocal
from app.models.coupon import Coupon
import logging
from datetime import datetime, timedelta, timezone

logger = logging.getLogger("coupon-service")

def seed_data():
    db = SessionLocal()
    try:
        if db.query(Coupon).count() == 0:
            logger.info("Seeding initial generic coupons...")
            
            now = datetime.now(timezone.utc)
            future = now + timedelta(days=365)
            
            coupons_data = [
                {
                    "code": "WELCOME10",
                    "description": "Welcome discount: 10% off on your first purchase",
                    "discount_type": "percentage",
                    "discount_value": 10.0,
                    "min_order_amount": 0.0,
                    "max_discount_amount": 200.0, # max discount capped at 200
                    "valid_from": now,
                    "valid_to": future,
                    "usage_limit": 1000,
                    "user_usage_limit": 1,
                    "app_restriction": "global",
                    "is_active": True
                },
                {
                    "code": "FIRSTORDER",
                    "description": "Flat ₹150 off on orders above ₹500",
                    "discount_type": "fixed",
                    "discount_value": 150.0,
                    "min_order_amount": 500.0,
                    "max_discount_amount": None,
                    "valid_from": now,
                    "valid_to": future,
                    "usage_limit": 500,
                    "user_usage_limit": 1,
                    "app_restriction": "global",
                    "is_active": True
                },
                {
                    "code": "LEARNMORE",
                    "description": "15% discount for LMS course checkouts",
                    "discount_type": "percentage",
                    "discount_value": 15.0,
                    "min_order_amount": 200.0,
                    "max_discount_amount": 500.0,
                    "valid_from": now,
                    "valid_to": future,
                    "usage_limit": 2000,
                    "user_usage_limit": 1,
                    "app_restriction": "lms",
                    "is_active": True
                },
                {
                    "code": "SUPERFIXED",
                    "description": "Flat ₹1000 off for special checkout values above ₹4000",
                    "discount_type": "fixed",
                    "discount_value": 1000.0,
                    "min_order_amount": 4000.0,
                    "max_discount_amount": None,
                    "valid_from": now,
                    "valid_to": future,
                    "usage_limit": 100,
                    "user_usage_limit": 1,
                    "app_restriction": "store",
                    "is_active": True
                }
            ]
            
            for item in coupons_data:
                coupon = Coupon(**item)
                db.add(coupon)
                
            db.commit()
            logger.info("Successfully seeded generic coupons.")
    except Exception as e:
        logger.error(f"Error seeding database: {e}")
        db.rollback()
    finally:
        db.close()
