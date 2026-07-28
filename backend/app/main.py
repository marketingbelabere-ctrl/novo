"""FastAPI application factory."""

import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from app.config import settings
from app.middleware import RequestLoggingMiddleware
from app.bootstrap import bootstrap_admin
from app.routers import (
    auth_router, berezete_router, dashboard_router, order_router,
    campaign_router, material_router, payment_router, notification_router,
    report_router, file_router,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        bootstrap_admin()
        logger.info("Portal Berezetes API started")
    except Exception as e:
        logger.error(f"Startup error (database may not be configured): {e}")
    yield
    logger.info("Portal Berezetes API shutting down")


app = FastAPI(title="Portal Berezetes API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(RequestLoggingMiddleware)

routers = [
    auth_router.router,
    berezete_router.router,
    dashboard_router.router,
    order_router.router,
    campaign_router.router,
    material_router.router,
    payment_router.router,
    notification_router.router,
    report_router.router,
    file_router.router,
]
for r in routers:
    app.include_router(r)


@app.get("/api/")
def root():
    return {"service": "Portal Berezetes", "status": "ok"}
