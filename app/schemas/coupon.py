from pydantic import BaseModel, Field
from typing import Optional, Any
from datetime import datetime

class CouponBase(BaseModel):
    code: str = Field(..., description="Unique coupon code, e.g. WELCOME10")
    description: Optional[str] = None
    discount_type: str = Field("percentage", description="'percentage' or 'fixed'")
    discount_value: float = Field(..., description="Discount percentage (e.g. 10.0) or flat amount (e.g. 150.0)")
    min_order_amount: float = 0.0
    max_discount_amount: Optional[float] = None
    valid_from: Optional[datetime] = None
    valid_to: Optional[datetime] = None
    usage_limit: Optional[int] = None
    user_usage_limit: Optional[int] = 1
    app_restriction: str = "global"
    application_id: Optional[str] = None
    restricted_items: Optional[Any] = None
    is_active: bool = True

class CouponCreate(CouponBase):
    pass

class CouponUpdate(BaseModel):
    code: Optional[str] = None
    description: Optional[str] = None
    discount_type: Optional[str] = None
    discount_value: Optional[float] = None
    min_order_amount: Optional[float] = None
    max_discount_amount: Optional[float] = None
    valid_from: Optional[datetime] = None
    valid_to: Optional[datetime] = None
    usage_limit: Optional[int] = None
    user_usage_limit: Optional[int] = None
    app_restriction: Optional[str] = None
    application_id: Optional[str] = None
    restricted_items: Optional[Any] = None
    is_active: Optional[bool] = None

class CouponStatusUpdate(BaseModel):
    is_active: bool

class CouponResponse(CouponBase):
    id: int
    used_count: int
    created_at: datetime

    class Config:
        from_attributes = True
