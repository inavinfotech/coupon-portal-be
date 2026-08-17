from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base

class CouponUsage(Base):
    __tablename__ = "coupon_usages"

    id = Column(Integer, primary_key=True, index=True)
    coupon_id = Column(Integer, ForeignKey("coupons.id"), nullable=False)
    user_id = Column(String, index=True, nullable=False) # user email or user ID
    order_id = Column(String, nullable=True) # order ID or payment transaction ID
    discount_amount = Column(Float, default=0.0) # Calculated discount amount saved
    claimed_at = Column(DateTime(timezone=True), server_default=func.now())
    status = Column(String, default="pending") # "pending" (during checkout) or "claimed" (after payment success)
    
    # Relationships
    coupon = relationship("Coupon", back_populates="usages")
