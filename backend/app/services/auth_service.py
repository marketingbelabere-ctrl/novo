"""Authentication service — login, logout, password change, password reset."""

import asyncio
from datetime import datetime, timezone, timedelta
from fastapi import HTTPException, Response
from app.config import settings
from app.security import (
    hash_password, verify_password, create_access_token, create_refresh_token,
    decode_token, generate_reset_token,
)
from app.repositories import user_repo, auth_repo
from app.services.external import send_email
import logging

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 5
LOCKOUT_MINUTES = 15


def _set_auth_cookies(response: Response, access: str, refresh: str) -> None:
    response.set_cookie("access_token", access, httponly=True, secure=True, samesite="none", max_age=43200, path="/")
    response.set_cookie("refresh_token", refresh, httponly=True, secure=True, samesite="none", max_age=2592000, path="/")


def login(email: str, password: str, response: Response) -> dict:
    email = email.lower().strip()
    identifier = f"login:{email}"

    attempts = auth_repo.get_login_attempts(identifier)
    if attempts and attempts.get("locked_until"):
        locked_until = attempts["locked_until"]
        if isinstance(locked_until, str):
            locked_until = datetime.fromisoformat(locked_until)
        if locked_until and locked_until.tzinfo is None:
            locked_until = locked_until.replace(tzinfo=timezone.utc)
        if locked_until and locked_until > datetime.now(timezone.utc):
            raise HTTPException(429, "Muitas tentativas. Tente novamente em alguns minutos.")

    user = user_repo.get_by_email(email)
    if not user or not verify_password(password, user.get("password_hash", "")):
        count = (attempts.get("count", 0) if attempts else 0) + 1
        locked_until = None
        if count >= MAX_ATTEMPTS:
            locked_until = datetime.now(timezone.utc) + timedelta(minutes=LOCKOUT_MINUTES)
        auth_repo.upsert_login_attempt(identifier, count, locked_until)
        raise HTTPException(401, "Credenciais inválidas")

    auth_repo.delete_login_attempt(identifier)
    access = create_access_token(user["id"], user["email"], user["role"])
    refresh = create_refresh_token(user["id"])
    _set_auth_cookies(response, access, refresh)
    user.pop("password_hash", None)
    return {"user": user, "access_token": access}


def logout(response: Response) -> dict:
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/")
    return {"ok": True}


def refresh_access_token(request, response: Response) -> dict:
    from app.repositories import user_repo as ur
    tok = request.cookies.get("refresh_token")
    if not tok:
        raise HTTPException(401, "Sem refresh token")
    try:
        payload = decode_token(tok)
        if payload.get("type") != "refresh":
            raise HTTPException(401, "Token inválido")
        user = ur.get_by_id(payload["sub"])
        if not user:
            raise HTTPException(401, "Usuário não encontrado")
        access = create_access_token(user["id"], user["email"], user["role"])
        response.set_cookie("access_token", access, httponly=True, secure=True, samesite="none", max_age=43200, path="/")
        return {"ok": True}
    except Exception:
        raise HTTPException(401, "Token inválido")


def change_password(current: str, new: str, user_id: str) -> dict:
    user = user_repo.get_by_id(user_id)
    if not user or not verify_password(current, user["password_hash"]):
        raise HTTPException(400, "Senha atual incorreta")
    if len(new) < 6:
        raise HTTPException(400, "A nova senha precisa ter no mínimo 6 caracteres")
    user_repo.update_password(user_id, hash_password(new))
    return {"ok": True}


def forgot_password(email: str) -> dict:
    email = email.lower().strip()
    user = user_repo.get_by_email(email)
    if user and user.get("active", True):
        token = generate_reset_token()
        expires_at = datetime.now(timezone.utc) + timedelta(hours=1)
        auth_repo.create_reset_token(user["id"], token, expires_at)
        link = f"{settings.frontend_url}/reset-password?token={token}"
        html = _reset_email_html(user.get("name", "Berezete"), link)
        asyncio.create_task(send_email(email, "Redefinir sua senha - Portal Berezetes", html))
        logger.info(f"Password reset link generated for {email}")
    return {"ok": True}


def reset_password(token: str, new_password: str) -> dict:
    if len(new_password) < 6:
        raise HTTPException(400, "A nova senha precisa ter no mínimo 6 caracteres")
    rec = auth_repo.get_reset_token(token)
    if not rec or rec.get("used"):
        raise HTTPException(400, "Link inválido ou já usado")
    expires_at = rec.get("expires_at")
    if isinstance(expires_at, str):
        expires_at = datetime.fromisoformat(expires_at)
    if isinstance(expires_at, datetime) and expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at and expires_at < datetime.now(timezone.utc):
        raise HTTPException(400, "Link expirado. Solicite um novo.")
    user_repo.update_password(rec["user_id"], hash_password(new_password))
    auth_repo.mark_token_used(token)
    auth_repo.delete_login_attempts_for_user(rec["user_id"])
    return {"ok": True}


def _reset_email_html(name: str, link: str) -> str:
    return f"""
<div style="font-family:Arial,sans-serif;max-width:560px;margin:0 auto;padding:24px;background:#F9F9FB;">
  <div style="background:#ffffff;border-radius:20px;padding:32px;">
    <div style="font-size:12px;letter-spacing:2px;text-transform:uppercase;color:#6B7280;font-weight:bold;">Portal Berezetes</div>
    <h1 style="font-size:24px;color:#1A1A1A;margin:12px 0 8px 0;">Olá {name},</h1>
    <p style="color:#4B5563;line-height:1.6;">Recebemos um pedido para redefinir sua senha. Clique no botão abaixo para escolher uma nova senha. O link expira em <b>1 hora</b>.</p>
    <p style="margin:24px 0;"><a href="{link}" style="display:inline-block;background:#C8B6FF;color:#1A1A1A;padding:14px 28px;border-radius:999px;text-decoration:none;font-weight:bold;">Redefinir minha senha</a></p>
    <p style="color:#6B7280;font-size:13px;">Se você não solicitou, ignore este email — sua senha continua a mesma.</p>
    <p style="color:#9CA3AF;font-size:12px;margin-top:24px;">Link direto: <a href="{link}" style="color:#9F84D1;word-break:break-all;">{link}</a></p>
  </div>
  <div style="text-align:center;color:#9CA3AF;font-size:12px;margin-top:16px;">Bela Berê Cosméticos</div>
</div>
"""
