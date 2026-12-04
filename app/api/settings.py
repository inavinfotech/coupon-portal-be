from typing import Any, Dict

from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth.deps import verify_dashboard_auth
from app.db.session import get_db
from app.shared.settings_store import get_settings_map_sync, upsert_settings_map_sync

router = APIRouter()

DEFAULT_COUPON_SETTINGS: Dict[str, Any] = {
    "global_coupons_enabled": True,
    "allow_stacking": False,
    "auto_uppercase_codes": True,
    "default_rate_limit_rpm": 300,
    "pending_claim_ttl_minutes": 30,
}


class CouponSettingsUpdate(BaseModel):
    global_coupons_enabled: bool | None = None
    allow_stacking: bool | None = None
    auto_uppercase_codes: bool | None = None
    default_rate_limit_rpm: int | None = None
    pending_claim_ttl_minutes: int | None = None


@router.get("/", response_model=Dict[str, Any])
def get_coupon_settings(
    db: Session = Depends(get_db),
    _auth=Depends(verify_dashboard_auth),
):
    return get_settings_map_sync(db, DEFAULT_COUPON_SETTINGS)


@router.put("/", response_model=Dict[str, Any])
def update_coupon_settings(
    payload: CouponSettingsUpdate,
    db: Session = Depends(get_db),
    _auth=Depends(verify_dashboard_auth),
):
    return upsert_settings_map_sync(db, payload.model_dump(exclude_none=True), DEFAULT_COUPON_SETTINGS)

