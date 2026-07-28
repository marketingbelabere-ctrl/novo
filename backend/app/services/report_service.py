"""Report service — monthly aggregations."""

from datetime import datetime, timezone, timedelta
from app.repositories import order_repo


def monthly_summary(months: int = 6) -> dict:
    since = datetime.now(timezone.utc) - timedelta(days=months * 31)
    monthly = order_repo.monthly_stats(since=since)
    return {"monthly": monthly}
