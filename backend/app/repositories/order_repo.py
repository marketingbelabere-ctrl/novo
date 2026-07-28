"""Order repository — all database access for the orders table."""

from datetime import datetime
from typing import Optional
from app.database import get_conn


def list_orders(
    berezete_id: str | None = None,
    q: str | None = None,
    status: str | None = None,
    limit: int = 100,
    offset: int = 0,
) -> list[dict]:
    clauses = []
    params: list = []
    if berezete_id:
        clauses.append("berezete_id = %s")
        params.append(berezete_id)
    if q:
        clauses.append("(order_number ILIKE %s OR customer_name ILIKE %s OR coupon ILIKE %s)")
        pattern = f"%{q}%"
        params.extend([pattern, pattern, pattern])
    if status:
        clauses.append("status = %s")
        params.append(status)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    params.extend([limit, offset])
    sql = f"SELECT * FROM orders {where} ORDER BY created_at DESC LIMIT %s OFFSET %s"
    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def count_orders(
    berezete_id: str | None = None,
    q: str | None = None,
    status: str | None = None,
) -> int:
    clauses = []
    params: list = []
    if berezete_id:
        clauses.append("berezete_id = %s")
        params.append(berezete_id)
    if q:
        clauses.append("(order_number ILIKE %s OR customer_name ILIKE %s OR coupon ILIKE %s)")
        pattern = f"%{q}%"
        params.extend([pattern, pattern, pattern])
    if status:
        clauses.append("status = %s")
        params.append(status)
    where = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    sql = f"SELECT COUNT(*) as cnt FROM orders {where}"
    with get_conn() as conn:
        row = conn.execute(sql, params).fetchone()
    return row["cnt"]


def get_by_order_number(order_number: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM orders WHERE order_number = %s", (order_number,)
        ).fetchone()
    return dict(row) if row else None


def get_by_irroba_id(irroba_id: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute(
            "SELECT * FROM orders WHERE irroba_id = %s", (irroba_id,)
        ).fetchone()
    return dict(row) if row else None


def create(data: dict) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """INSERT INTO orders (order_number, berezete_id, coupon, customer_name,
               total, commission, status, irroba_id, created_at)
               VALUES (%(order_number)s, %(berezete_id)s, %(coupon)s, %(customer_name)s,
               %(total)s, %(commission)s, %(status)s, %(irroba_id)s, %(created_at)s)
               RETURNING *""",
            data,
        ).fetchone()
    return dict(row)


def update(order_id: str, fields: dict) -> None:
    if not fields:
        return
    set_parts = [f"{k} = %s" for k in fields]
    values = list(fields.values()) + [order_id]
    sql = f"UPDATE orders SET {', '.join(set_parts)} WHERE id = %s"
    with get_conn() as conn:
        conn.execute(sql, values)


def upsert_by_order_number(data: dict) -> dict:
    existing = get_by_order_number(data["order_number"])
    if existing:
        update(existing["id"], data)
        return get_by_id(existing["id"])
    return create(data)


def get_by_id(order_id: str) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM orders WHERE id = %s", (order_id,)).fetchone()
    return dict(row) if row else None


def monthly_stats(berezete_id: str | None = None, since: datetime | None = None) -> list[dict]:
    clauses = ["status != 'cancelado'"]
    params: list = []
    if berezete_id:
        clauses.append("berezete_id = %s")
        params.append(berezete_id)
    if since:
        clauses.append("created_at >= %s")
        params.append(since)
    where = " AND ".join(clauses)
    sql = f"""
        SELECT to_char(date_trunc('month', created_at), 'YYYY-MM') as month,
               COALESCE(SUM(total), 0) as sales,
               COALESCE(SUM(commission), 0) as commission,
               COUNT(*) as orders
        FROM orders WHERE {where}
        GROUP BY date_trunc('month', created_at)
        ORDER BY date_trunc('month', created_at)
    """
    with get_conn() as conn:
        rows = conn.execute(sql, params).fetchall()
    return [dict(r) for r in rows]


def berezete_month_stats(berezete_id: str, month_start: datetime) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """SELECT COALESCE(SUM(total), 0) as sales,
                      COALESCE(SUM(commission), 0) as commission,
                      COUNT(*) as count
               FROM orders
               WHERE berezete_id = %s AND created_at >= %s AND status != 'cancelado'""",
            (berezete_id, month_start),
        ).fetchone()
    return {
        "sales_month": float(row["sales"]),
        "commission_month": float(row["commission"]),
        "orders_month": row["count"],
    }


def daily_sales(berezete_id: str, since: datetime) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT to_char(created_at::date, 'YYYY-MM-DD') as date,
                      COALESCE(SUM(total), 0) as sales,
                      COALESCE(SUM(commission), 0) as commission
               FROM orders
               WHERE berezete_id = %s AND created_at >= %s AND status != 'cancelado'
               GROUP BY created_at::date
               ORDER BY created_at::date""",
            (berezete_id, since),
        ).fetchall()
    return [dict(r) for r in rows]


def admin_month_stats(month_start: datetime) -> dict:
    with get_conn() as conn:
        row = conn.execute(
            """SELECT COUNT(*) as total_orders,
                      COALESCE(SUM(total), 0) as total_sales,
                      COALESCE(SUM(commission), 0) as total_commission
               FROM orders
               WHERE created_at >= %s AND status != 'cancelado'""",
            (month_start,),
        ).fetchone()
    return {
        "total_orders_month": row["total_orders"],
        "total_sales_month": float(row["total_sales"]),
        "total_commission_month": float(row["total_commission"]),
    }


def top_berezetes(month_start: datetime, limit: int = 5) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT o.berezete_id, COALESCE(SUM(o.total), 0) as sales, COUNT(*) as orders,
                      u.name, u.coupon, u.photo_url
               FROM orders o
               JOIN users u ON u.id = o.berezete_id
               WHERE o.created_at >= %s AND o.status != 'cancelado'
               GROUP BY o.berezete_id, u.name, u.coupon, u.photo_url
               ORDER BY sales DESC
               LIMIT %s""",
            (month_start, limit),
        ).fetchall()
    return [dict(r) for r in rows]


def ranking(month_start: datetime, limit: int = 100) -> list[dict]:
    with get_conn() as conn:
        rows = conn.execute(
            """SELECT o.berezete_id, COALESCE(SUM(o.total), 0) as sales,
                      COUNT(*) as orders,
                      COALESCE(SUM(o.commission), 0) as commission,
                      u.name, u.coupon, u.photo_url
               FROM orders o
               JOIN users u ON u.id = o.berezete_id
               WHERE o.created_at >= %s AND o.status != 'cancelado'
               GROUP BY o.berezete_id, u.name, u.coupon, u.photo_url
               ORDER BY sales DESC
               LIMIT %s""",
            (month_start, limit),
        ).fetchall()
    return [dict(r) for r in rows]
