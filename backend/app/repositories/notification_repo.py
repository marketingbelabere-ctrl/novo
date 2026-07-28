"""Notification repository."""

from app.database import get_conn


def list_for_user(berezete_id: str) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT * FROM notifications
               WHERE berezete_id = %s OR berezete_id IS NULL
               ORDER BY created_at DESC LIMIT 200""",
            (berezete_id,),
        ).fetchall()
    return [dict(r) for r in rows]


def list_all() -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT * FROM notifications ORDER BY created_at DESC LIMIT 200"
        ).fetchall()
    return [dict(r) for r in rows]


def create(data: dict) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """INSERT INTO notifications (berezete_id, title, body, read)
               VALUES (%(berezete_id)s, %(title)s, %(body)s, false)
               RETURNING *""",
            data,
        ).fetchone()
    return dict(row)


def mark_read(notification_id: str) -> None:
    with get_conn() as conn:
        conn.execute("UPDATE notifications SET read = true WHERE id = %s", (notification_id,))
