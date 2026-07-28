"""Dashboard router — berezete and admin dashboard data + ranking."""

from fastapi import APIRouter, Depends
from app.security import get_current_user, require_admin
from app.services import dashboard_service
from app.repositories import order_repo
from datetime import datetime, timezone

router = APIRouter(prefix="/api", tags=["dashboard"])


@router.get("/dashboard/berezete")
def berezete_dashboard(user: dict = Depends(get_current_user)):
    if user.get("role") != "berezete":
        from fastapi import HTTPException
        raise HTTPException(403, "Rota de Berezete")
    return dashboard_service.berezete_dashboard(user)


@router.get("/dashboard/admin")
def admin_dashboard(user: dict = Depends(require_admin)):
    return dashboard_service.admin_dashboard()


@router.get("/ranking")
def ranking(user: dict = Depends(get_current_user)):
    month_start = datetime.now(timezone.utc).replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    rows = order_repo.ranking(month_start, limit=100)
    for i, r in enumerate(rows):
        r["position"] = i + 1
        if i == 0: r["badge"] = "gold"
        elif i == 1: r["badge"] = "silver"
        elif i == 2: r["badge"] = "bronze"
        elif i < 10: r["badge"] = "star"
        else: r["badge"] = "none"
    return rows
