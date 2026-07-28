"""Backend tests — verifies that the app imports and routes are registered."""

import pytest
from app.main import app


def test_app_imports():
    assert app is not None
    assert app.title == "Portal Berezetes API"


def test_routes_registered():
    routes = [r.path for r in app.routes]
    assert "/api/" in routes
    assert "/api/auth/login" in routes
    assert "/api/auth/logout" in routes
    assert "/api/auth/me" in routes
    assert "/api/auth/refresh" in routes
    assert "/api/auth/change-password" in routes
    assert "/api/auth/forgot-password" in routes
    assert "/api/auth/reset-password" in routes
    assert "/api/berezetes" in routes
    assert "/api/me" in routes
    assert "/api/dashboard/berezete" in routes
    assert "/api/dashboard/admin" in routes
    assert "/api/ranking" in routes
    assert "/api/orders" in routes
    assert "/api/campaigns" in routes
    assert "/api/materials" in routes
    assert "/api/payments" in routes
    assert "/api/notifications" in routes
    assert "/api/reports/summary" in routes


def test_config_loads():
    from app.config import settings
    assert settings.app_name == "portal-berezetes"
    assert settings.jwt_algorithm == "HS256"
    assert settings.access_token_hours == 12
    assert settings.refresh_token_days == 30


def test_security_functions():
    from app.security import hash_password, verify_password, create_access_token, decode_token
    h = hash_password("test123")
    assert h != "test123"
    assert verify_password("test123", h)
    assert not verify_password("wrong", h)
    token = create_access_token("user-id", "test@test.com", "berezete")
    payload = decode_token(token)
    assert payload["sub"] == "user-id"
    assert payload["email"] == "test@test.com"
    assert payload["role"] == "berezete"
    assert payload["type"] == "access"


def test_models_validate():
    from app.models import LoginIn, BerezeteIn, PaymentIn
    login = LoginIn(email="test@test.com", password="pass")
    assert login.email == "test@test.com"
    payment = PaymentIn(berezete_id="uuid", amount=100.50, reference_month="2026-01")
    assert payment.method == "PIX"
