"""File repository — metadata for uploaded files."""

from app.database import get_conn


def create(data: dict) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """INSERT INTO files (storage_path, original_filename, content_type, size, is_deleted)
               VALUES (%(storage_path)s, %(original_filename)s, %(content_type)s, %(size)s, false)
               RETURNING *""",
            data,
        ).fetchone()
    return dict(row)


def get_by_storage_path(path: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM files WHERE storage_path = %s AND is_deleted = false",
            (path,),
        ).fetchone()
    return dict(row) if row else None
