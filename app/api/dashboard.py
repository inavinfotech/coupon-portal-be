from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.db.session import get_db
from app.auth.deps import verify_dashboard_auth
from app.models.coupon import Coupon
from app.models.coupon_usage import CouponUsage
from datetime import datetime, timedelta, timezone

router = APIRouter()

@router.get("/summary", tags=["Dashboard"])
def get_dashboard_summary(
    db: Session = Depends(get_db),
    auth: bool = Depends(verify_dashboard_auth)
):
    """
    Returns metrics and historical usage charts for the dashboard dashboard.
    """
    # 1. Basic counts
    total_coupons = db.query(Coupon).count()
    active_coupons = db.query(Coupon).filter(Coupon.is_active == True).count()
    
    # Usages metrics
    total_usages = db.query(CouponUsage).filter(CouponUsage.status == "claimed").count()
    
    # Total discount value saved
    total_saved_query = db.query(func.sum(CouponUsage.discount_amount)).filter(
        CouponUsage.status == "claimed"
    ).scalar()
    total_saved = round(total_saved_query or 0.0, 2)
    
    # 2. Coupon usages over the last 30 days
    thirty_days_ago = datetime.now(timezone.utc) - timedelta(days=30)
    
    daily_usages = db.query(
        func.date(CouponUsage.claimed_at).label("day"),
        func.count(CouponUsage.id).label("count"),
        func.sum(CouponUsage.discount_amount).label("amount")
    ).filter(
        CouponUsage.status == "claimed",
        CouponUsage.claimed_at >= thirty_days_ago
    ).group_by(
        func.date(CouponUsage.claimed_at)
    ).all()
    
    usage_trends = [
        {
            "date": str(row.day),
            "count": row.count,
            "amount": round(row.amount or 0.0, 2)
        } for row in daily_usages
    ]
    
    # 3. Top Coupons used
    top_coupons_query = db.query(
        Coupon.code,
        Coupon.discount_type,
        Coupon.discount_value,
        func.count(CouponUsage.id).label("usages_count"),
        func.sum(CouponUsage.discount_amount).label("total_saved")
    ).join(
        CouponUsage, CouponUsage.coupon_id == Coupon.id
    ).filter(
        CouponUsage.status == "claimed"
    ).group_by(
        Coupon.code
    ).order_by(
        func.count(CouponUsage.id).desc()
    ).limit(5).all()
    
    top_coupons = [
        {
            "code": row.code,
            "discount_type": row.discount_type,
            "discount_value": row.discount_value,
            "usages_count": row.usages_count,
            "total_saved": round(row.total_saved or 0.0, 2)
        } for row in top_coupons_query
    ]
    
    # 4. App restriction split
    app_split_query = db.query(
        Coupon.app_restriction,
        func.count(CouponUsage.id).label("count")
    ).join(
        CouponUsage, CouponUsage.coupon_id == Coupon.id
    ).filter(
        CouponUsage.status == "claimed"
    ).group_by(
        Coupon.app_restriction
    ).all()
    
    app_split = [
        {
            "app": row.app_restriction,
            "count": row.count
        } for row in app_split_query
    ]
    
    return {
        "metrics": {
            "total_coupons": total_coupons,
            "active_coupons": active_coupons,
            "total_usages": total_usages,
            "total_saved": total_saved
        },
        "trends": usage_trends,
        "top_coupons": top_coupons,
        "app_split": app_split
    }
