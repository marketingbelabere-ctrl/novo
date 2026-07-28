"""Material router — CRUD + file upload."""

from fastapi import APIRouter, Depends, UploadFile, File
from app.models import MaterialIn, MaterialUpdate
from app.security import require_admin, get_current_user
from app.services import material_service

router = APIRouter(prefix="/api/materials", tags=["materials"])


@router.get("")
def list_materials(user: dict = Depends(get_current_user), category: str | None = None):
    return material_service.list_materials(category)


@router.post("")
def create_material(payload: MaterialIn, user: dict = Depends(require_admin)):
    return material_service.create_material(payload.model_dump())


@router.patch("/{mid}")
def update_material(mid: str, payload: MaterialUpdate, user: dict = Depends(require_admin)):
    fields = {k: v for k, v in payload.model_dump().items() if v is not None}
    return material_service.update_material(mid, fields)


@router.delete("/{mid}")
def delete_material(mid: str, user: dict = Depends(require_admin)):
    return material_service.delete_material(mid)


@router.post("/upload")
async def upload_material(file: UploadFile = File(...), user: dict = Depends(require_admin)):
    content = await file.read()
    content_type = file.content_type or "application/octet-stream"
    return material_service.upload_file(file.filename, content, content_type)
