"""Campaign repository."""

from app.database import get_conn


def list_campaigns(active_only: bool = False) -> list[dict]:
    if active_only:
        sql = "SELECT * FROM campaigns WHERE active = true ORDER BY starts_at DESC"
    else:
        sql = "SELECT * FROM campaigns ORDER BY starts_at DESC"
    with get_conn() as conn:
        rows = conn.execute(sql).fetchall()
    return [dict(r) for r in rows]


def create(data: dict) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """INSERT INTO campaigns (title, description, starts_at, ends_at, reward, banner_url, active)
               VALUES (%(title)s, %(description)s, %(starts_at)s, %(ends_at)s, %(reward)s, %(banner_url)s, %(active)s)
               RETURNING *""",
            data,
        ).fetchone()
    return dict(row)


def update(campaign_id: str, fields: dict) -> dict | None:
    if not fields:
        return get_by_id(campaign_id)
    set_parts = [f"{k} = %s" for k in fields]
    values = list(fields.values()) + [campaign_id]
    sql = f"UPDATE campaigns SET {', '.join(set_parts)} WHERE id = %s RETURNING *"
    with get_conn() as conn:
        row = conn.execute(sql, values).fetchone()
    return dict(row) if row else None


def delete(campaign_id: str) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM campaigns WHERE id = %s", (campaign_id,))


def get_by_id(campaign_id: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM campaigns WHERE id = %s", (campaign_id,)).fetchone()
    return dict(row) if row else None
