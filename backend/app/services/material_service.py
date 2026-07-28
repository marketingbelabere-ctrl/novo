"""Material service — including file upload."""

import uuid
from app.repositories import material_repo, file_repo
from app.services.external import put_object
from app.config import settings


def list_materials(category: str | None = None) -> list[dict]:
    return material_repo.list_materials(category)


def create_material(data: dict) -> dict:
    return material_repo.create(data)


def update_material(material_id: str, fields: dict) -> dict:
    updated = material_repo.update(material_id, fields)
    if not updated:
        from fastapi import HTTPException
        raise HTTPException(404, "Material não encontrado")
    return updated


def delete_material(material_id: str) -> dict:
    material_repo.delete(material_id)
    return {"ok": True}


def upload_file(filename: str, content: bytes, content_type: str) -> dict:
    ext = (filename or "").rsplit(".", 1)[-1].lower() or "bin"
    path = f"{settings.app_name}/materials/{uuid.uuid4()}.{ext}"
    result = put_object(path, content, content_type)
    file_record = file_repo.create({
        "storage_path": result["path"],
        "original_filename": filename,
        "content_type": content_type,
        "size": result.get("size", len(content)),
    })
    return file_record
