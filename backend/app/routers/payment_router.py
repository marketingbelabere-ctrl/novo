"""Payment router — list and create."""

from fastapi import APIRouter, Depends
from app.models import PaymentIn
from app.security import get_current_user, require_admin
from app.services import payment_service

router = APIRouter(prefix="/api/payments", tags=["payments"])


@router.get("")
def list_payments(user: dict = Depends(get_current_user)):
    return payment_service.list_payments(user)


@router.post("")
def create_payment(payload: PaymentIn, user: dict = Depends(require_admin)):
    return payment_service.create_payment(payload.model_dump())
