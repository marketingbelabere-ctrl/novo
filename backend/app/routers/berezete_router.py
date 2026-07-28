"""Berezete router — admin CRUD + self-update."""

from fastapi import APIRouter, Depends
from app.models import BerezeteIn, BerezeteUpdate
from app.security import get_current_user, require_admin
from app.services import berezete_service

router = APIRouter(prefix="/api", tags=["berezetes"])


@router.get("/berezetes")
def list_berezetes(user: dict = Depends(require_admin)):
    return berezete_service.list_all()


@router.post("/berezetes")
def create_berezete(payload: BerezeteIn, user: dict = Depends(require_admin)):
    return berezete_service.create(payload.model_dump())


@router.patch("/berezetes/{bid}")
def update_berezete(bid: str, payload: BerezeteUpdate, user: dict = Depends(require_admin)):
    fields = {k: v for k, v in payload.model_dump().items() if v is not None}
    return berezete_service.update(bid, fields)


@router.delete("/berezetes/{bid}")
def delete_berezete(bid: str, user: dict = Depends(require_admin)):
    return berezete_service.deactivate(bid)


@router.patch("/me")
def update_me(payload: BerezeteUpdate, user: dict = Depends(get_current_user)):
    fields = {k: v for k, v in payload.model_dump().items() if v is not None}
    return berezete_service.update_me(user["id"], fields)
