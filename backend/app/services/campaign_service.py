"""Campaign service."""

from app.repositories import campaign_repo


def list_campaigns(active_only: bool = False) -> list[dict]:
    return campaign_repo.list_campaigns(active_only)


def create_campaign(data: dict) -> dict:
    return campaign_repo.create(data)


def update_campaign(campaign_id: str, fields: dict) -> dict:
    updated = campaign_repo.update(campaign_id, fields)
    if not updated:
        from fastapi import HTTPException
        raise HTTPException(404, "Campanha não encontrada")
    return updated


def delete_campaign(campaign_id: str) -> dict:
    campaign_repo.delete(campaign_id)
    return {"ok": True}
