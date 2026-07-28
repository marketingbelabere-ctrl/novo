"""Material repository."""

from app.database import get_conn


def list_materials(category: str | None = None) -> list[dict]:
    if category:
        sql = "SELECT * FROM materials WHERE category = %s ORDER BY created_at DESC"
        params = (category,)
    else:
        sql = "SELECT * FROM materials ORDER BY created_at DESC"
        params = ()
    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def create(data: dict) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """INSERT INTO materials (title, category, description, url, caption_text, thumbnail_url)
               VALUES (%(title)s, %(category)s, %(description)s, %(url)s, %(caption_text)s, %(thumbnail_url)s)
               RETURNING *""",
            data,
        ).fetchone()
    return dict(row)


def update(material_id: str, fields: dict) -> dict | None:
    if not fields:
        return get_by_id(material_id)
    set_parts = [f"{k} = %s" for k in fields]
    values = list(fields.values()) + [material_id]
    sql = f"UPDATE materials SET {', '.join(set_parts)} WHERE id = %s RETURNING *"
    with get_conn() as conn:
        row = conn.execute(sql, values).fetchone()
    return dict(row) if row else None


def delete(material_id: str) -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM materials WHERE id = %s", (material_id,))


def get_by_id(material_id: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM materials WHERE id = %s", (material_id,)).fetchone()
    return dict(row) if row else None
