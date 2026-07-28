"""Pydantic models for request validation."""

from typing import Optional
from pydantic import BaseModel, EmailStr, Field, field_validator


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=1)


class ForgotIn(BaseModel):
    email: EmailStr


class ResetIn(BaseModel):
    token: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=6, max_length=128)


class PasswordChange(BaseModel):
    current: str = Field(..., min_length=1)
    new: str = Field(..., min_length=6, max_length=128)


class BerezeteIn(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    email: EmailStr
    password: Optional[str] = Field(None, min_length=6, max_length=128)
    phone: Optional[str] = ""
    instagram: Optional[str] = ""
    pix_key: Optional[str] = ""
    coupon: str = Field(..., min_length=1, max_length=50)
    commission_pct: float = Field(10.0, ge=0, le=100)
    photo_url: Optional[str] = ""


class BerezeteUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    phone: Optional[str] = None
    instagram: Optional[str] = None
    pix_key: Optional[str] = None
    coupon: Optional[str] = Field(None, min_length=1, max_length=50)
    commission_pct: Optional[float] = Field(None, ge=0, le=100)
    photo_url: Optional[str] = None
    active: Optional[bool] = None


class CampaignIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=1, max_length=2000)
    starts_at: str
    ends_at: str
    reward: Optional[str] = ""
    banner_url: Optional[str] = ""
    active: bool = True


class CampaignUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, min_length=1, max_length=2000)
    starts_at: Optional[str] = None
    ends_at: Optional[str] = None
    reward: Optional[str] = None
    banner_url: Optional[str] = None
    active: Optional[bool] = None


class MaterialIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    category: str = Field(..., pattern="^(photo|video|story|logo|banner|caption|pdf)$")
    description: Optional[str] = ""
    url: Optional[str] = ""
    caption_text: Optional[str] = ""
    thumbnail_url: Optional[str] = ""


class MaterialUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    category: Optional[str] = Field(None, pattern="^(photo|video|story|logo|banner|caption|pdf)$")
    description: Optional[str] = None
    url: Optional[str] = None
    caption_text: Optional[str] = None
    thumbnail_url: Optional[str] = None


class PaymentIn(BaseModel):
    berezete_id: str = Field(..., min_length=1)
    amount: float = Field(..., ge=0)
    reference_month: str = Field(..., pattern=r"^\d{4}-\d{2}$")
    method: str = "PIX"
    notes: Optional[str] = ""


class OrderIn(BaseModel):
    order_number: str = Field(..., min_length=1, max_length=100)
    berezete_id: str = Field(..., min_length=1)
    coupon: str = ""
    customer_name: str = ""
    total: float = Field(0, ge=0)
    commission: float = Field(0, ge=0)
    status: str = "confirmado"
    created_at: Optional[str] = None


class NotificationIn(BaseModel):
    target: str = Field(..., min_length=1)
    title: str = Field(..., min_length=1, max_length=200)
    body: str = Field(..., min_length=1, max_length=2000)
    send_email: bool = False
