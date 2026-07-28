"""Report router — monthly summary."""

from fastapi import APIRouter, Depends, Query
from app.security import require_admin
from app.services import report_service

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.get("/summary")
def report_summary(user: dict = Depends(require_admin), months: int = Query(6, ge=1, le=24)):
    return report_service.monthly_summary(months)
