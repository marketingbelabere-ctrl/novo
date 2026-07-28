"""Auth repository — login attempts and password reset tokens."""

from datetime import datetime, timezone, timedelta
from app.database import get_conn


def get_login_attempts(identifier: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM login_attempts WHERE identifier = %s", (identifier,)
        ).fetchone()
    return dict(row) if row else None


def upsert_login_attempt(identifier: str, count: int, locked_until: datetime | None = None) -> None:
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO login_attempts (identifier, count, locked_until)
               VALUES (%s, %s, %s)
               ON CONFLICT (identifier) DO UPDATE SET count = EXCLUDED.count, locked_until = EXCLUDED.locked_until""",
            (identifier, count, locked_until),
        )


def delete_login_attempt(identifier: str) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM login_attempts WHERE identifier = %s", (identifier,))


def create_reset_token(user_id: str, token: str, expires_at: datetime) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """INSERT INTO password_reset_tokens (token, user_id, used, expires_at)
               VALUES (%s, %s, false, %s) RETURNING *""",
            (token, user_id, expires_at),
        ).fetchone()
    return dict(row)


def get_reset_token(token: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM password_reset_tokens WHERE token = %s", (token,)
        ).fetchone()
    return dict(row) if row else None


def mark_token_used(token: str) -> None:
    with get_conn() as conn:
        conn.execute("UPDATE password_reset_tokens SET used = true WHERE token = %s", (token,))


def delete_login_attempts_for_user(user_id: str) -> None:
    with get_conn() as conn:
        conn.execute(
            "DELETE FROM login_attempts WHERE identifier LIKE %s",
            (f"%{user_id}%",),
        )


def cleanup_expired_tokens() -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM password_reset_tokens WHERE expires_at < now()")
