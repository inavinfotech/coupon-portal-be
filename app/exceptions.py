from fastapi import HTTPException, status

class CouponException(HTTPException):
    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        super().__init__(status_code=status_code, detail=detail)

class CouponNotFoundException(CouponException):
    def __init__(self, code_or_id: str):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Coupon with identifier '{code_or_id}' was not found"
        )

class InvalidCouponRulesException(CouponException):
    def __init__(self, reason: str):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Coupon rules not satisfied: {reason}"
        )
