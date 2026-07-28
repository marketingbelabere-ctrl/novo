"""File router — authenticated file download."""

from fastapi import APIRouter, Depends, Request, Query, HTTPException
from typing import Optional
from fastapi.responses import Response as FastAPIResponse
from app.security import decode_token
from app.config import settings
from app.repositories import file_repo
from app.services.external import get_object

router = APIRouter(prefix="/api/files", tags=["files"])


@router.get("/{path:path}")
def download_file(path: str, request: Request, auth: Optional[str] = Query(None)):
    token = request.cookies.get("access_token") or auth
    if not token:
        h = request.headers.get("Authorization", "")
        if h.startswith("Bearer "):
            token = h[7:]
    if not token:
        raise HTTPException(401, "Não autenticado")
    try:
        decode_token(token)
    except Exception:
        raise HTTPException(401, "Token inválido")

    rec = file_repo.get_by_storage_path(path)
    if not rec:
        raise HTTPException(404, "Arquivo não encontrado")

    data, ct = get_object(path)
    return FastAPIResponse(content=data, media_type=rec.get("content_type") or ct)
