"""User repository — all database access for the users table."""

from typing import Optional
from app.database import get_conn


def _clean(row: dict | None) -> dict | None:
    if row is None:
        return None
    row.pop("password_hash", None)
    return row


def get_by_id(user_id: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE id = %s", (user_id,)).fetchone()
    return row


def get_by_email(email: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE email = %s", (email,)).fetchone()
    return row


def get_by_coupon(coupon: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM users WHERE coupon = %s", (coupon,)).fetchone()
    return row


def list_berezetes() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM users WHERE role = 'berezete' ORDER BY created_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def list_active_berezetes() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM users WHERE role = 'berezete' AND active = true ORDER BY created_at DESC"
        ).fetchall()
    return [dict(r) for r in rows]


def count_active_berezetes() -> int:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT COUNT(*) as cnt FROM users WHERE role = 'berezete' AND active = true"
        ).fetchone()
    return row["cnt"]


def create(data: dict) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """INSERT INTO users (email, password_hash, role, name, phone, instagram,
               pix_key, coupon, commission_pct, photo_url, active)
               VALUES (%(email)s, %(password_hash)s, %(role)s, %(name)s, %(phone)s,
               %(instagram)s, %(pix_key)s, %(coupon)s, %(commission_pct)s, %(photo_url)s, true)
               RETURNING *""",
            data,
        ).fetchone()
    return dict(row)


def update(user_id: str, fields: dict) -> dict | None:
    if not fields:
        return get_by_id(user_id)
    set_parts = [f"{k} = %s" for k in fields]
    values = list(fields.values()) + [user_id]
    sql = f"UPDATE users SET {', '.join(set_parts)} WHERE id = %s RETURNING *"
    with get_conn() as conn:
        row = conn.execute(sql, values).fetchone()
    return dict(row) if row else None


def update_password(user_id: str, password_hash: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "UPDATE users SET password_hash = %s WHERE id = %s",
            (password_hash, user_id),
        )


def deactivate(user_id: str) -> None:
    with get_conn() as conn:
        conn.execute("UPDATE users SET active = false WHERE id = %s", (user_id,))
