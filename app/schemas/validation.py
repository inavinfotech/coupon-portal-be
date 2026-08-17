from pydantic import BaseModel, Field
from typing import List, Optional, Any

class CartItem(BaseModel):
    id: str = Field(..., description="ID of product/course")
    price: float = Field(..., description="Individual price of item")
    quantity: int = Field(1, description="Quantity")

class ValidateCouponRequest(BaseModel):
    code: str
    user_id: str
    app: Optional[str] = "global"  # e.g., "store", "lms"
    subtotal: float
    items: Optional[List[CartItem]] = None

class ValidateCouponResponse(BaseModel):
    valid: bool
    discount_amount: float
    final_amount: float
    coupon_id: Optional[int] = None
    message: str

class ClaimCouponRequest(BaseModel):
    coupon_id: int
    user_id: str
    order_id: str
    payment_verified: bool = True

class ClaimCouponResponse(BaseModel):
    status: str
    message: str
