from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.session import Base

class Coupon(Base):
    __tablename__ = "coupons"

    id = Column(Integer, primary_key=True, index=True)
    code = Column(String, unique=True, index=True, nullable=False) # e.g. "WELCOME10"
    description = Column(String, nullable=True)
    
    discount_type = Column(String, default="percentage") # "percentage" or "fixed"
    discount_value = Column(Float, nullable=False) # e.g. 10.0 for 10% or 100.0 for flat 100 off
    
    # Validation Rules
    min_order_amount = Column(Float, default=0.0) # Subtotal must be >= this
    max_discount_amount = Column(Float, nullable=True) # Cap for percentage discount (e.g. Max ₹500 off)
    
    valid_from = Column(DateTime(timezone=True), nullable=True)
    valid_to = Column(DateTime(timezone=True), nullable=True)
    
    usage_limit = Column(Integer, nullable=True) # Max global coupon uses (e.g. First 100 users)
    used_count = Column(Integer, default=0) # Tracks global uses
    
    user_usage_limit = Column(Integer, default=1) # How many times a single user can use it
    
    # Scope restrictions
    app_restriction = Column(String, default="global") # "store", "lms", or "global"
    application_id = Column(String, ForeignKey("applications.id"), nullable=True) # Registered application
    
    # JSON containing allowed product/course IDs: e.g., {"courses": [1, 2], "products": ["prod_abc"]}
    restricted_items = Column(JSON, nullable=True)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    # Relationships
    application = relationship("Application", back_populates="coupons")
    usages = relationship("CouponUsage", back_populates="coupon", cascade="all, delete-orphan")
