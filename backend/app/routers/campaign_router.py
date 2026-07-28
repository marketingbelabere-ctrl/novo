"""Campaign router — CRUD."""

from fastapi import APIRouter, Depends
from app.models import CampaignIn, CampaignUpdate
from app.security import get_current_user, require_admin
from app.services import campaign_service

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])


@router.get("")
def list_campaigns(user: dict = Depends(get_current_user), active_only: bool = False):
    return campaign_service.list_campaigns(active_only)


@router.post("")
def create_campaign(payload: CampaignIn, user: dict = Depends(require_admin)):
    return campaign_service.create_campaign(payload.model_dump())


@router.patch("/{cid}")
def update_campaign(cid: str, payload: CampaignUpdate, user: dict = Depends(require_admin)):
    fields = {k: v for k, v in payload.model_dump().items() if v is not None}
    return campaign_service.update_campaign(cid, fields)


@router.delete("/{cid}")
def delete_campaign(cid: str, user: dict = Depends(require_admin)):
    return campaign_service.delete_campaign(cid)
