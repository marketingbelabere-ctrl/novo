"""Dashboard service — berezete and admin dashboard data."""

from datetime import datetime, timezone, timedelta
from app.repositories import order_repo, user_repo


def berezete_dashboard(user: dict) -> dict:
    month_start = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    stats = order_repo.berezete_month_stats(user["id"], month_start)
    since = datetime.now(timezone.utc) - timedelta(days=30)
    daily = order_repo.daily_sales(user["id"], since)
    return {
        "stats": stats,
        "daily": daily,
        "coupon": user.get("coupon"),
        "commission_pct": user.get("commission_pct", 10),
    }


def admin_dashboard() -> dict:
    month_start = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    total_berezetes = user_repo.count_active_berezetes()
    stats = order_repo.admin_month_stats(month_start)
    top = order_repo.top_berezetes(month_start, limit=5)
    return {
        "total_berezetes": total_berezetes,
        "total_orders_month": stats["total_orders_month"],
        "total_sales_month": stats["total_sales_month"],
        "total_commission_month": stats["total_commission_month"],
        "top_berezetes": top,
    }
