"""Notification router — list, mark read, broadcast."""

from fastapi import APIRouter, Depends
from app.models import NotificationIn
from app.security import get_current_user, require_admin
from app.services import notification_service

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


@router.get("")
def list_notifications(user: dict = Depends(get_current_user)):
    return notification_service.list_notifications(user)


@router.post("/{nid}/read")
def mark_read(nid: str, user: dict = Depends(get_current_user)):
    return notification_service.mark_read(nid)


@router.post("")
def send_notification(payload: NotificationIn, user: dict = Depends(require_admin)):
    return notification_service.send_notification(
        payload.target, payload.title, payload.body, payload.send_email
    )
