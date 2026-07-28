"""Order router — list, create, update."""

from fastapi import APIRouter, Depends, Query
from app.models import OrderIn
from app.security import get_current_user, require_admin
from app.services import order_service

router = APIRouter(prefix="/api/orders", tags=["orders"])


@router.get("")
def list_orders(
    user: dict = Depends(get_current_user),
    q: str | None = Query(None),
    status: str | None = Query(None),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    return order_service.list_orders(user, q=q, status=status, limit=limit, offset=offset)


@router.post("")
def create_order(payload: OrderIn, user: dict = Depends(require_admin)):
    return order_service.create_order(payload.model_dump())


@router.patch("/{oid}")
def update_order(oid: str, payload: dict, user: dict = Depends(require_admin)):
    order_service.update_order(oid, payload)
    return {"ok": True}
