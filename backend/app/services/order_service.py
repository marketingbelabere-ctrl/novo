"""Order service."""

import uuid
from datetime import datetime, timezone
from app.repositories import order_repo


def list_orders(user: dict, q: str | None = None, status: str | None = None, limit: int = 100, offset: int = 0) -> list[dict]:
    berezete_id = user["id"] if user.get("role") == "berezete" else None
    return order_repo.list_orders(berezete_id=berezete_id, q=q, status=status, limit=limit, offset=offset)


def count_orders(user: dict, q: str | None = None, status: str | None = None) -> int:
    berezete_id = user["id"] if user.get("role") == "berezete" else None
    return order_repo.count_orders(berezete_id=berezete_id, q=q, status=status)


def create_order(data: dict) -> dict:
    data.setdefault("id", str(uuid.uuid4()))
    data.setdefault("created_at", datetime.now(timezone.utc).isoformat())
    data.setdefault("status", "confirmado")
    data.setdefault("irroba_id", None)
    return order_repo.create(data)


def update_order(order_id: str, fields: dict) -> None:
    order_repo.update(order_id, fields)
