"""Berezete management service."""

import uuid
from fastapi import HTTPException
from app.security import hash_password
from app.repositories import user_repo, order_repo


def list_all() -> list[dict]:
    berezetes = user_repo.list_berezetes()
    for b in berezetes:
        b.pop("password_hash", None)
        stats = order_repo.berezete_month_stats(b["id"], _month_start())
        b.update(stats)
    return berezetes


def create(data: dict) -> dict:
    email = data["email"].lower().strip()
    if user_repo.get_by_email(email):
        raise HTTPException(400, "Email já cadastrado")
    coupon = data["coupon"].upper()
    if user_repo.get_by_coupon(coupon):
        raise HTTPException(400, "Cupom já em uso")
    password = data.get("password") or _generate_password()
    doc = {
        "email": email,
        "password_hash": hash_password(password),
        "role": "berezete",
        "name": data["name"],
        "phone": data.get("phone", ""),
        "instagram": data.get("instagram", ""),
        "pix_key": data.get("pix_key", ""),
        "coupon": coupon,
        "commission_pct": data.get("commission_pct", 10.0),
        "photo_url": data.get("photo_url", ""),
    }
    created = user_repo.create(doc)
    created.pop("password_hash", None)
    return created


def update(berezete_id: str, fields: dict) -> dict:
    if "coupon" in fields and fields["coupon"]:
        fields["coupon"] = fields["coupon"].upper()
    if "email" in fields:
        fields.pop("email")
    updated = user_repo.update(berezete_id, fields)
    if not updated:
        raise HTTPException(404, "Berezete não encontrada")
    updated.pop("password_hash", None)
    return updated


def deactivate(berezete_id: str) -> dict:
    user_repo.deactivate(berezete_id)
    return {"ok": True}


def update_me(user_id: str, fields: dict) -> dict:
    allowed = {"phone", "instagram", "pix_key", "photo_url"}
    filtered = {k: v for k, v in fields.items() if v is not None and k in allowed}
    if filtered:
        updated = user_repo.update(user_id, filtered)
    else:
        updated = user_repo.get_by_id(user_id)
    updated.pop("password_hash", None)
    return updated


def _month_start():
    from datetime import datetime, timezone
    n = datetime.now(timezone.utc)
    return n.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def _generate_password() -> str:
    import secrets as _s
    import string
    alphabet = string.ascii_letters + string.digits
    return "BZ" + "".join(_s.choice(alphabet) for _ in range(10))
