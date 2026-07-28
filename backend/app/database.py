"""Database connection pool using psycopg.

The pool is created lazily on first query. If the database URL is not
configured or unreachable, queries will raise a clear error.
"""

from psycopg_pool import ConnectionPool
from psycopg.rows import dict_row
from app.config import settings
import logging

logger = logging.getLogger(__name__)

_pool: ConnectionPool | None = None


def get_pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        if not settings.database_url:
            raise RuntimeError("SUPABASE_DB_URL is not configured")
        _pool = ConnectionPool(
            conninfo=settings.database_url,
            min_size=1,
            max_size=10,
            kwargs={"autocommit": False, "row_factory": dict_row},
            open=False,
        )
        _pool.open(wait=True, timeout=30)
        logger.info("Database connection pool created")
    return _pool


def get_conn():
    return get_pool().getconn()


def put_conn(conn):
    if _pool is not None:
        _pool.putconn(conn)
