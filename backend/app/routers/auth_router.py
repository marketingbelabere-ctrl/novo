"""Auth router — login, logout, refresh, change password, forgot/reset password."""

from fastapi import APIRouter, Depends, Request, Response
from app.models import LoginIn, ForgotIn, ResetIn, PasswordChange
from app.security import get_current_user
from app.services import auth_service

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
def login(payload: LoginIn, response: Response):
    return auth_service.login(payload.email, payload.password, response)


@router.post("/logout")
def logout(response: Response):
    return auth_service.logout(response)


@router.get("/me")
def me(user: dict = Depends(get_current_user)):
    return user


@router.post("/refresh")
def refresh_token(request: Request, response: Response):
    return auth_service.refresh_access_token(request, response)


@router.post("/change-password")
def change_password(payload: PasswordChange, user: dict = Depends(get_current_user)):
    return auth_service.change_password(payload.current, payload.new, user["id"])


@router.post("/forgot-password")
def forgot_password(payload: ForgotIn):
    return auth_service.forgot_password(payload.email)


@router.post("/reset-password")
def reset_password(payload: ResetIn):
    return auth_service.reset_password(payload.token, payload.new_password)
