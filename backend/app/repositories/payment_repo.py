"""Payment repository."""

from app.database import get_conn


def list_payments(berezete_id: str | None = None) -> list[dict]:
    if berezete_id:
        sql = """SELECT p.*, u.name as berezete_name, u.coupon as berezete_coupon
                FROM payments p JOIN users u ON u.id = p.berezete_id
                WHERE p.berezete_id = %s ORDER BY p.created_at DESC"""
        params = (berezete_id,)
    else:
        sql = """SELECT p.*, u.name as berezete_name, u.coupon as berezete_coupon
                FROM payments p JOIN users u ON u.id = p.berezete_id
                ORDER BY p.created_at DESC"""
        params = ()
    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def create(data: dict) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """INSERT INTO payments (berezete_id, amount, reference_month, method, status, notes)
               VALUES (%(berezete_id)s, %(amount)s, %(reference_month)s, %(method)s, 'pago', %(notes)s)
               RETURNING *""",
            data,
        ).fetchone()
    return dict(row)
