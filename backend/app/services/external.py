"""External service integrations: object storage and email."""

import httpx
import logging
from app.config import settings

logger = logging.getLogger(__name__)

_storage_key: str | None = None


def init_storage() -> str | None:
    global _storage_key
    if _storage_key:
        return _storage_key
    try:
        resp = httpx.post(
            f"{settings.storage_url}/init",
            json={"emergent_key": settings.emergent_llm_key},
            timeout=30,
        )
        resp.raise_for_status()
        _storage_key = resp.json()["storage_key"]
        logger.info("Object storage initialized")
        return _storage_key
    except Exception as e:
        logger.error(f"Storage init failed: {e}")
        return None


def put_object(path: str, data: bytes, content_type: str) -> dict:
    key = init_storage()
    if not key:
        raise RuntimeError("Storage indisponível")
    resp = httpx.put(
        f"{settings.storage_url}/objects/{path}",
        headers={"X-Storage-Key": key, "Content-Type": content_type},
        content=data,
        timeout=120,
    )
    resp.raise_for_status()
    return resp.json()


def get_object(path: str) -> tuple[bytes, str]:
    key = init_storage()
    if not key:
        raise RuntimeError("Storage indisponível")
    resp = httpx.get(
        f"{settings.storage_url}/objects/{path}",
        headers={"X-Storage-Key": key},
        timeout=60,
    )
    resp.raise_for_status()
    return resp.content, resp.headers.get("Content-Type", "application/octet-stream")


async def send_email(to: str, subject: str, html: str) -> None:
    if not settings.emergent_email_key:
        logger.warning("Email key not configured, skipping email send")
        return
    payload = {"to": [to], "subject": subject, "html": html, "from_name": settings.email_from_name}
    try:
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(
                f"{settings.email_base_url}/api/v1/email/send",
                headers={"X-Email-Key": settings.emergent_email_key},
                json=payload,
            )
            if r.status_code >= 400:
                logger.error(f"Email send failed: {r.status_code} {r.text}")
    except Exception as e:
        logger.error(f"Email send error: {e}")
