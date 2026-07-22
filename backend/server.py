from dotenv import load_dotenv
from pathlib import Path

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / ".env")

import os
import logging
import asyncio
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Any

from fastapi import FastAPI, APIRouter, HTTPException, Depends, Request, Response, UploadFile, File, Form, Query, Header
from fastapi.responses import Response as FastAPIResponse
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from pydantic import BaseModel, EmailStr, Field
import bcrypt
import jwt
import httpx
import uuid
import secrets

# ------------------ DB ------------------
mongo_url = os.environ["MONGO_URL"]
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ["DB_NAME"]]

# ------------------ Constants ------------------
JWT_SECRET = os.environ["JWT_SECRET"]
JWT_ALGORITHM = "HS256"
STORAGE_URL = "https://integrations.emergentagent.com/objstore/api/v1/storage"
EMAIL_BASE_URL = "https://integrations.emergentagent.com"
EMERGENT_LLM_KEY = os.environ.get("EMERGENT_LLM_KEY", "")
EMERGENT_EMAIL_KEY = os.environ.get("EMERGENT_EMAIL_KEY", "")
EMAIL_FROM_NAME = os.environ.get("EMAIL_FROM_NAME", "Bela Berê Cosméticos")
APP_NAME = os.environ.get("APP_NAME", "portal-berezetes")

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="Portal Berezetes API")
api_router = APIRouter(prefix="/api")

# ------------------ Helpers ------------------
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False

def create_access_token(user_id: str, email: str, role: str) -> str:
    payload = {
        "sub": user_id, "email": email, "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=12), "type": "access",
    }
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def create_refresh_token(user_id: str) -> str:
    payload = {"sub": user_id, "exp": datetime.now(timezone.utc) + timedelta(days=30), "type": "refresh"}
    return jwt.encode(payload, JWT_SECRET, algorithm=JWT_ALGORITHM)

def set_auth_cookies(response: Response, access: str, refresh: str):
    response.set_cookie("access_token", access, httponly=True, secure=True, samesite="none", max_age=43200, path="/")
    response.set_cookie("refresh_token", refresh, httponly=True, secure=True, samesite="none", max_age=2592000, path="/")

def clean_user(u: dict) -> dict:
    if not u: return u
    u.pop("password_hash", None)
    u.pop("_id", None)
    return u

async def get_current_user(request: Request) -> dict:
    token = request.cookies.get("access_token")
    if not token:
        auth = request.headers.get("Authorization", "")
        if auth.startswith("Bearer "):
            token = auth[7:]
    if not token:
        raise HTTPException(status_code=401, detail="Não autenticado")
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        if payload.get("type") != "access":
            raise HTTPException(status_code=401, detail="Token inválido")
        user = await db.users.find_one({"id": payload["sub"]}, {"_id": 0})
        if not user:
            raise HTTPException(status_code=401, detail="Usuário não encontrado")
        user.pop("password_hash", None)
        return user
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Sessão expirada")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token inválido")

async def require_admin(user: dict = Depends(get_current_user)) -> dict:
    if user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Acesso restrito ao administrador")
    return user

def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

def month_start() -> datetime:
    n = datetime.now(timezone.utc)
    return n.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

# ------------------ Object Storage ------------------
_storage_key = None
def init_storage():
    global _storage_key
    if _storage_key:
        return _storage_key
    try:
        resp = httpx.post(f"{STORAGE_URL}/init", json={"emergent_key": EMERGENT_LLM_KEY}, timeout=30)
        resp.raise_for_status()
        _storage_key = resp.json()["storage_key"]
        logger.info("Object storage initialized")
        return _storage_key
    except Exception as e:
        logger.error(f"Storage init failed: {e}")
        return None

def put_object(path: str, data: bytes, content_type: str) -> dict:
    key = init_storage()
    if not key:
        raise HTTPException(500, "Storage indisponível")
    resp = httpx.put(f"{STORAGE_URL}/objects/{path}",
                     headers={"X-Storage-Key": key, "Content-Type": content_type},
                     content=data, timeout=120)
    resp.raise_for_status()
    return resp.json()

def get_object(path: str):
    key = init_storage()
    if not key:
        raise HTTPException(500, "Storage indisponível")
    resp = httpx.get(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": key}, timeout=60)
    resp.raise_for_status()
    return resp.content, resp.headers.get("Content-Type", "application/octet-stream")

# ------------------ Email ------------------
async def send_notification_email(to: str, subject: str, html: str):
    if not EMERGENT_EMAIL_KEY:
        return
    payload = {"to": [to], "subject": subject, "html": html, "from_name": EMAIL_FROM_NAME}
    try:
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(f"{EMAIL_BASE_URL}/api/v1/email/send",
                             headers={"X-Email-Key": EMERGENT_EMAIL_KEY}, json=payload)
            if r.status_code >= 400:
                logger.error(f"Email failed: {r.status_code} {r.text}")
    except Exception as e:
        logger.error(f"Email error: {e}")

# ------------------ Models ------------------
class LoginIn(BaseModel):
    email: EmailStr
    password: str

class BerezeteIn(BaseModel):
    name: str
    email: EmailStr
    password: Optional[str] = None
    phone: Optional[str] = ""
    instagram: Optional[str] = ""
    pix_key: Optional[str] = ""
    coupon: str
    commission_pct: float = 10.0
    photo_url: Optional[str] = ""

class BerezeteUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    instagram: Optional[str] = None
    pix_key: Optional[str] = None
    coupon: Optional[str] = None
    commission_pct: Optional[float] = None
    photo_url: Optional[str] = None
    active: Optional[bool] = None

class PasswordChange(BaseModel):
    current: str
    new: str

class CampaignIn(BaseModel):
    title: str
    description: str
    starts_at: str
    ends_at: str
    reward: Optional[str] = ""
    banner_url: Optional[str] = ""
    active: bool = True

class MaterialIn(BaseModel):
    title: str
    category: str  # video, photo, story, logo, banner, caption, pdf
    description: Optional[str] = ""
    url: Optional[str] = ""
    caption_text: Optional[str] = ""
    thumbnail_url: Optional[str] = ""

class PaymentIn(BaseModel):
    berezete_id: str
    amount: float
    reference_month: str  # YYYY-MM
    method: str = "PIX"
    notes: Optional[str] = ""

class OrderIn(BaseModel):
    order_number: str
    berezete_id: str
    coupon: str
    customer_name: str
    total: float
    commission: float
    status: str = "confirmado"
    created_at: Optional[str] = None

class NotificationIn(BaseModel):
    target: str  # "all" or berezete_id
    title: str
    body: str
    send_email: bool = False

# ------------------ AUTH ------------------
@api_router.post("/auth/login")
async def login(payload: LoginIn, response: Response):
    email = payload.email.lower().strip()
    ident = f"login:{email}"
    attempts = await db.login_attempts.find_one({"identifier": ident}) or {}
    if attempts.get("locked_until"):
        lu = datetime.fromisoformat(attempts["locked_until"])
        if lu > datetime.now(timezone.utc):
            raise HTTPException(429, "Muitas tentativas. Tente novamente em alguns minutos.")
    user = await db.users.find_one({"email": email}, {"_id": 0})
    if not user or not verify_password(payload.password, user.get("password_hash", "")):
        count = attempts.get("count", 0) + 1
        upd = {"identifier": ident, "count": count}
        if count >= 5:
            upd["locked_until"] = (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat()
        await db.login_attempts.update_one({"identifier": ident}, {"$set": upd}, upsert=True)
        raise HTTPException(401, "Credenciais inválidas")
    await db.login_attempts.delete_one({"identifier": ident})
    access = create_access_token(user["id"], user["email"], user["role"])
    refresh = create_refresh_token(user["id"])
    set_auth_cookies(response, access, refresh)
    return {"user": clean_user(user), "access_token": access}

@api_router.post("/auth/logout")
async def logout(response: Response):
    response.delete_cookie("access_token", path="/")
    response.delete_cookie("refresh_token", path="/")
    return {"ok": True}

@api_router.get("/auth/me")
async def me(user: dict = Depends(get_current_user)):
    return user

@api_router.post("/auth/refresh")
async def refresh_token(request: Request, response: Response):
    tok = request.cookies.get("refresh_token")
    if not tok:
        raise HTTPException(401, "Sem refresh token")
    try:
        payload = jwt.decode(tok, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        if payload.get("type") != "refresh":
            raise HTTPException(401, "Token inválido")
        user = await db.users.find_one({"id": payload["sub"]}, {"_id": 0})
        if not user:
            raise HTTPException(401, "Usuário não encontrado")
        access = create_access_token(user["id"], user["email"], user["role"])
        response.set_cookie("access_token", access, httponly=True, secure=True, samesite="none", max_age=43200, path="/")
        return {"ok": True}
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Token inválido")

@api_router.post("/auth/change-password")
async def change_password(payload: PasswordChange, user: dict = Depends(get_current_user)):
    row = await db.users.find_one({"id": user["id"]}, {"_id": 0})
    if not verify_password(payload.current, row["password_hash"]):
        raise HTTPException(400, "Senha atual incorreta")
    await db.users.update_one({"id": user["id"]}, {"$set": {"password_hash": hash_password(payload.new)}})
    return {"ok": True}

# ------------------ Password Reset ------------------
class ForgotIn(BaseModel):
    email: EmailStr

class ResetIn(BaseModel):
    token: str
    new_password: str

FRONTEND_URL_ENV = os.environ.get("FRONTEND_URL", "").rstrip("/")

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

@api_router.post("/auth/forgot-password")
async def forgot_password(payload: ForgotIn):
    email = payload.email.lower().strip()
    user = await db.users.find_one({"email": email}, {"_id": 0})
    # Always respond ok to prevent user enumeration.
    if user and user.get("active", True):
        token = secrets.token_urlsafe(32)
        await db.password_reset_tokens.insert_one({
            "token": token,
            "user_id": user["id"],
            "used": False,
            "created_at": now_iso(),
            "expires_at": datetime.now(timezone.utc) + timedelta(hours=1),
        })
        link = f"{FRONTEND_URL_ENV}/reset-password?token={token}"
        html = _reset_email_html(user.get("name", "Berezete"), link)
        asyncio.create_task(send_notification_email(email, "Redefinir sua senha - Portal Berezetes", html))
        logger.info(f"Password reset link generated for {email}: {link}")
    return {"ok": True}

@api_router.post("/auth/reset-password")
async def reset_password(payload: ResetIn):
    if len(payload.new_password) < 6:
        raise HTTPException(400, "A nova senha precisa ter no mínimo 6 caracteres")
    rec = await db.password_reset_tokens.find_one({"token": payload.token}, {"_id": 0})
    if not rec or rec.get("used"):
        raise HTTPException(400, "Link inválido ou já usado")
    exp = rec.get("expires_at")
    if isinstance(exp, str):
        exp = datetime.fromisoformat(exp)
    if isinstance(exp, datetime) and exp.tzinfo is None:
        exp = exp.replace(tzinfo=timezone.utc)
    if exp and exp < datetime.now(timezone.utc):
        raise HTTPException(400, "Link expirado. Solicite um novo.")
    await db.users.update_one({"id": rec["user_id"]}, {"$set": {"password_hash": hash_password(payload.new_password)}})
    await db.password_reset_tokens.update_one({"token": payload.token}, {"$set": {"used": True}})
    await db.login_attempts.delete_many({"identifier": {"$regex": f".*{rec['user_id']}.*"}})
    return {"ok": True}

# ------------------ BEREZETES (Admin CRUD + self-view) ------------------
@api_router.get("/berezetes")
async def list_berezetes(user: dict = Depends(require_admin)):
    rows = await db.users.find({"role": "berezete"}, {"_id": 0, "password_hash": 0}).to_list(1000)
    for r in rows:
        stats = await compute_berezete_stats(r["id"])
        r.update(stats)
    return rows

@api_router.post("/berezetes")
async def create_berezete(payload: BerezeteIn, user: dict = Depends(require_admin)):
    email = payload.email.lower().strip()
    existing = await db.users.find_one({"email": email})
    if existing:
        raise HTTPException(400, "Email já cadastrado")
    dup = await db.users.find_one({"coupon": payload.coupon.upper()})
    if dup:
        raise HTTPException(400, "Cupom já em uso")
    pwd = payload.password or "Berezete@2026"
    doc = {
        "id": str(uuid.uuid4()),
        "email": email,
        "password_hash": hash_password(pwd),
        "role": "berezete",
        "name": payload.name,
        "phone": payload.phone or "",
        "instagram": payload.instagram or "",
        "pix_key": payload.pix_key or "",
        "coupon": payload.coupon.upper(),
        "commission_pct": payload.commission_pct,
        "photo_url": payload.photo_url or "",
        "active": True,
        "created_at": now_iso(),
    }
    await db.users.insert_one(doc)
    doc.pop("password_hash", None)
    doc.pop("_id", None)
    return doc

@api_router.patch("/berezetes/{bid}")
async def update_berezete(bid: str, payload: BerezeteUpdate, user: dict = Depends(require_admin)):
    upd = {k: v for k, v in payload.model_dump().items() if v is not None}
    if "coupon" in upd:
        upd["coupon"] = upd["coupon"].upper()
    if upd:
        await db.users.update_one({"id": bid}, {"$set": upd})
    row = await db.users.find_one({"id": bid}, {"_id": 0, "password_hash": 0})
    return row

@api_router.delete("/berezetes/{bid}")
async def delete_berezete(bid: str, user: dict = Depends(require_admin)):
    await db.users.update_one({"id": bid}, {"$set": {"active": False}})
    return {"ok": True}

@api_router.patch("/me")
async def update_me(payload: BerezeteUpdate, user: dict = Depends(get_current_user)):
    allowed = {"phone", "instagram", "pix_key", "photo_url"}
    upd = {k: v for k, v in payload.model_dump().items() if v is not None and k in allowed}
    if upd:
        await db.users.update_one({"id": user["id"]}, {"$set": upd})
    row = await db.users.find_one({"id": user["id"]}, {"_id": 0, "password_hash": 0})
    return row

# ------------------ STATS ------------------
async def compute_berezete_stats(bid: str) -> dict:
    ms = month_start().isoformat()
    pipeline = [
        {"$match": {"berezete_id": bid, "created_at": {"$gte": ms}, "status": {"$ne": "cancelado"}}},
        {"$group": {"_id": None, "sales": {"$sum": "$total"}, "commissions": {"$sum": "$commission"}, "count": {"$sum": 1}}},
    ]
    r = await db.orders.aggregate(pipeline).to_list(1)
    if r:
        d = r[0]
        return {"sales_month": d.get("sales", 0), "commission_month": d.get("commissions", 0), "orders_month": d.get("count", 0)}
    return {"sales_month": 0, "commission_month": 0, "orders_month": 0}

@api_router.get("/dashboard/berezete")
async def berezete_dashboard(user: dict = Depends(get_current_user)):
    if user.get("role") != "berezete":
        raise HTTPException(403, "Rota de Berezete")
    stats = await compute_berezete_stats(user["id"])
    # daily sales for chart (last 30 days)
    since = (datetime.now(timezone.utc) - timedelta(days=30)).isoformat()
    pipeline = [
        {"$match": {"berezete_id": user["id"], "created_at": {"$gte": since}, "status": {"$ne": "cancelado"}}},
        {"$group": {"_id": {"$substr": ["$created_at", 0, 10]}, "sales": {"$sum": "$total"}, "commission": {"$sum": "$commission"}}},
        {"$sort": {"_id": 1}},
    ]
    daily = await db.orders.aggregate(pipeline).to_list(100)
    daily = [{"date": d["_id"], "sales": d["sales"], "commission": d["commission"]} for d in daily]
    return {"stats": stats, "daily": daily, "coupon": user.get("coupon"), "commission_pct": user.get("commission_pct", 10)}

@api_router.get("/dashboard/admin")
async def admin_dashboard(user: dict = Depends(require_admin)):
    ms = month_start().isoformat()
    total_berezetes = await db.users.count_documents({"role": "berezete", "active": True})
    total_orders = await db.orders.count_documents({"created_at": {"$gte": ms}})
    agg = await db.orders.aggregate([
        {"$match": {"created_at": {"$gte": ms}, "status": {"$ne": "cancelado"}}},
        {"$group": {"_id": None, "sales": {"$sum": "$total"}, "commission": {"$sum": "$commission"}}},
    ]).to_list(1)
    total_sales = agg[0]["sales"] if agg else 0
    total_commission = agg[0]["commission"] if agg else 0
    # top berezetes
    top = await db.orders.aggregate([
        {"$match": {"created_at": {"$gte": ms}, "status": {"$ne": "cancelado"}}},
        {"$group": {"_id": "$berezete_id", "sales": {"$sum": "$total"}, "orders": {"$sum": 1}}},
        {"$sort": {"sales": -1}},
        {"$limit": 5},
    ]).to_list(5)
    for t in top:
        u = await db.users.find_one({"id": t["_id"]}, {"_id": 0, "name": 1, "coupon": 1, "photo_url": 1})
        if u:
            t.update(u)
    return {
        "total_berezetes": total_berezetes,
        "total_orders_month": total_orders,
        "total_sales_month": total_sales,
        "total_commission_month": total_commission,
        "top_berezetes": top,
    }

# ------------------ ORDERS ------------------
@api_router.get("/orders")
async def list_orders(
    user: dict = Depends(get_current_user),
    q: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 100,
):
    filt: dict = {}
    if user.get("role") == "berezete":
        filt["berezete_id"] = user["id"]
    if q:
        filt["$or"] = [
            {"order_number": {"$regex": q, "$options": "i"}},
            {"customer_name": {"$regex": q, "$options": "i"}},
            {"coupon": {"$regex": q, "$options": "i"}},
        ]
    if status:
        filt["status"] = status
    rows = await db.orders.find(filt, {"_id": 0}).sort("created_at", -1).limit(limit).to_list(limit)
    return rows

@api_router.post("/orders")
async def create_order(payload: OrderIn, user: dict = Depends(require_admin)):
    doc = payload.model_dump()
    doc["id"] = str(uuid.uuid4())
    doc["created_at"] = doc.get("created_at") or now_iso()
    await db.orders.insert_one(doc)
    doc.pop("_id", None)
    return doc

@api_router.patch("/orders/{oid}")
async def update_order(oid: str, payload: dict, user: dict = Depends(require_admin)):
    await db.orders.update_one({"id": oid}, {"$set": payload})
    return {"ok": True}

# ------------------ CAMPAIGNS ------------------
@api_router.get("/campaigns")
async def list_campaigns(user: dict = Depends(get_current_user), active_only: bool = False):
    filt = {"active": True} if active_only else {}
    rows = await db.campaigns.find(filt, {"_id": 0}).sort("starts_at", -1).to_list(200)
    return rows

@api_router.post("/campaigns")
async def create_campaign(payload: CampaignIn, user: dict = Depends(require_admin)):
    doc = payload.model_dump()
    doc["id"] = str(uuid.uuid4())
    doc["created_at"] = now_iso()
    await db.campaigns.insert_one(doc)
    doc.pop("_id", None)
    return doc

@api_router.patch("/campaigns/{cid}")
async def update_campaign(cid: str, payload: dict, user: dict = Depends(require_admin)):
    await db.campaigns.update_one({"id": cid}, {"$set": payload})
    return {"ok": True}

@api_router.delete("/campaigns/{cid}")
async def delete_campaign(cid: str, user: dict = Depends(require_admin)):
    await db.campaigns.delete_one({"id": cid})
    return {"ok": True}

# ------------------ MATERIALS ------------------
@api_router.get("/materials")
async def list_materials(user: dict = Depends(get_current_user), category: Optional[str] = None):
    filt: dict = {}
    if category:
        filt["category"] = category
    rows = await db.materials.find(filt, {"_id": 0}).sort("created_at", -1).to_list(500)
    return rows

@api_router.post("/materials")
async def create_material(payload: MaterialIn, user: dict = Depends(require_admin)):
    doc = payload.model_dump()
    doc["id"] = str(uuid.uuid4())
    doc["created_at"] = now_iso()
    await db.materials.insert_one(doc)
    doc.pop("_id", None)
    return doc

@api_router.delete("/materials/{mid}")
async def delete_material(mid: str, user: dict = Depends(require_admin)):
    await db.materials.delete_one({"id": mid})
    return {"ok": True}

@api_router.post("/materials/upload")
async def upload_material(file: UploadFile = File(...), user: dict = Depends(require_admin)):
    ext = (file.filename or "").rsplit(".", 1)[-1].lower() or "bin"
    path = f"{APP_NAME}/materials/{uuid.uuid4()}.{ext}"
    data = await file.read()
    content_type = file.content_type or "application/octet-stream"
    result = put_object(path, data, content_type)
    doc = {
        "id": str(uuid.uuid4()),
        "storage_path": result["path"],
        "original_filename": file.filename,
        "content_type": content_type,
        "size": result.get("size", len(data)),
        "created_at": now_iso(),
        "is_deleted": False,
    }
    await db.files.insert_one(doc)
    doc.pop("_id", None)
    return doc

@api_router.get("/files/{path:path}")
async def download_file(path: str, request: Request, auth: Optional[str] = Query(None)):
    # Support cookie auth OR ?auth=<token> query param OR Authorization header
    token = request.cookies.get("access_token") or auth
    if not token:
        h = request.headers.get("Authorization", "")
        if h.startswith("Bearer "):
            token = h[7:]
    if not token:
        raise HTTPException(401, "Não autenticado")
    try:
        jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.InvalidTokenError:
        raise HTTPException(401, "Token inválido")
    rec = await db.files.find_one({"storage_path": path, "is_deleted": False}, {"_id": 0})
    if not rec:
        raise HTTPException(404, "Arquivo não encontrado")
    data, ct = get_object(path)
    return FastAPIResponse(content=data, media_type=rec.get("content_type") or ct)

# ------------------ PAYMENTS ------------------
@api_router.get("/payments")
async def list_payments(user: dict = Depends(get_current_user)):
    filt: dict = {}
    if user.get("role") == "berezete":
        filt["berezete_id"] = user["id"]
    rows = await db.payments.find(filt, {"_id": 0}).sort("created_at", -1).to_list(500)
    for r in rows:
        b = await db.users.find_one({"id": r["berezete_id"]}, {"_id": 0, "name": 1, "coupon": 1})
        if b:
            r["berezete_name"] = b.get("name")
            r["berezete_coupon"] = b.get("coupon")
    return rows

@api_router.post("/payments")
async def create_payment(payload: PaymentIn, user: dict = Depends(require_admin)):
    doc = payload.model_dump()
    doc["id"] = str(uuid.uuid4())
    doc["created_at"] = now_iso()
    doc["status"] = "pago"
    await db.payments.insert_one(doc)
    # notify berezete
    b = await db.users.find_one({"id": doc["berezete_id"]}, {"_id": 0})
    if b:
        await db.notifications.insert_one({
            "id": str(uuid.uuid4()),
            "berezete_id": doc["berezete_id"],
            "title": "Pagamento recebido",
            "body": f"Você recebeu R$ {doc['amount']:.2f} referente a {doc['reference_month']}.",
            "read": False, "created_at": now_iso(),
        })
        asyncio.create_task(send_notification_email(
            b["email"], "Pagamento recebido - Portal Berezetes",
            f"<div style='font-family:sans-serif'><h2>Olá {b['name']}!</h2><p>Você recebeu <b>R$ {doc['amount']:.2f}</b> referente a {doc['reference_month']}.</p><p>Acesse o Portal Berezetes para ver os detalhes.</p></div>"))
    doc.pop("_id", None)
    return doc

# ------------------ RANKING ------------------
@api_router.get("/ranking")
async def ranking(user: dict = Depends(get_current_user)):
    ms = month_start().isoformat()
    pipeline = [
        {"$match": {"created_at": {"$gte": ms}, "status": {"$ne": "cancelado"}}},
        {"$group": {"_id": "$berezete_id", "sales": {"$sum": "$total"}, "orders": {"$sum": 1}, "commission": {"$sum": "$commission"}}},
        {"$sort": {"sales": -1}},
    ]
    rows = await db.orders.aggregate(pipeline).to_list(100)
    out = []
    for i, r in enumerate(rows):
        u = await db.users.find_one({"id": r["_id"]}, {"_id": 0, "name": 1, "coupon": 1, "photo_url": 1})
        if not u: continue
        badge = "gold" if i == 0 else "silver" if i == 1 else "bronze" if i == 2 else "star" if i < 10 else "none"
        out.append({
            "position": i + 1, "berezete_id": r["_id"], "name": u.get("name"),
            "coupon": u.get("coupon"), "photo_url": u.get("photo_url"),
            "sales": r["sales"], "orders": r["orders"], "commission": r["commission"], "badge": badge,
        })
    return out

# ------------------ NOTIFICATIONS ------------------
@api_router.get("/notifications")
async def my_notifications(user: dict = Depends(get_current_user)):
    if user.get("role") == "admin":
        rows = await db.notifications.find({}, {"_id": 0}).sort("created_at", -1).limit(200).to_list(200)
    else:
        rows = await db.notifications.find({"$or": [{"berezete_id": user["id"]}, {"berezete_id": "all"}]}, {"_id": 0}).sort("created_at", -1).limit(200).to_list(200)
    return rows

@api_router.post("/notifications/{nid}/read")
async def mark_read(nid: str, user: dict = Depends(get_current_user)):
    await db.notifications.update_one({"id": nid}, {"$set": {"read": True}})
    return {"ok": True}

@api_router.post("/notifications")
async def send_notification(payload: NotificationIn, user: dict = Depends(require_admin)):
    targets: List[dict] = []
    if payload.target == "all":
        users = await db.users.find({"role": "berezete", "active": True}, {"_id": 0}).to_list(1000)
        targets = users
    else:
        u = await db.users.find_one({"id": payload.target}, {"_id": 0})
        if u: targets = [u]
    for t in targets:
        await db.notifications.insert_one({
            "id": str(uuid.uuid4()),
            "berezete_id": t["id"],
            "title": payload.title,
            "body": payload.body,
            "read": False,
            "created_at": now_iso(),
        })
        if payload.send_email:
            asyncio.create_task(send_notification_email(
                t["email"], payload.title,
                f"<div style='font-family:sans-serif'><h2>{payload.title}</h2><p>{payload.body}</p></div>"))
    return {"ok": True, "sent": len(targets)}

# ------------------ REPORTS ------------------
@api_router.get("/reports/summary")
async def report_summary(user: dict = Depends(require_admin), months: int = 6):
    since = (datetime.now(timezone.utc) - timedelta(days=months * 31)).isoformat()
    pipeline = [
        {"$match": {"created_at": {"$gte": since}, "status": {"$ne": "cancelado"}}},
        {"$group": {"_id": {"$substr": ["$created_at", 0, 7]}, "sales": {"$sum": "$total"}, "commission": {"$sum": "$commission"}, "orders": {"$sum": 1}}},
        {"$sort": {"_id": 1}},
    ]
    monthly = await db.orders.aggregate(pipeline).to_list(24)
    monthly = [{"month": m["_id"], "sales": m["sales"], "commission": m["commission"], "orders": m["orders"]} for m in monthly]
    return {"monthly": monthly}

# ------------------ IRROBA Integration ------------------
# Irroba orders API — auth via /getToken (POST username+password), token valid 30 min.
# We keep a cached token + expiry and refetch when needed.
IRROBA_API_URL = os.environ.get("IRROBA_API_URL", "").rstrip("/")
IRROBA_USERNAME = os.environ.get("IRROBA_USERNAME", "")
IRROBA_PASSWORD = os.environ.get("IRROBA_PASSWORD", "")
IRROBA_STORE_ID = os.environ.get("IRROBA_STORE_ID", "")

_irroba_token = {"value": None, "expires": datetime.now(timezone.utc)}

# Irroba order_status_id → friendly PT-BR label used across our UI.
IRROBA_STATUS_MAP = {
    3: "em transporte", 5: "pagamento aprovado", 7: "cancelado",
    17: "aguardando pagamento", 20: "entregue", 21: "negado",
    22: "em análise", 23: "emissão nota fiscal", 27: "preparando envio",
    28: "em produção", 29: "aguardando retirada", 30: "devolvido",
    32: "processando", 34: "aguardando retirada", 35: "estornado",
    36: "pronto para envio", 41: "saiu para entrega", 42: "postado",
    43: "entrega não efetuada",
}

async def irroba_get_token() -> Optional[str]:
    if not (IRROBA_API_URL and IRROBA_USERNAME and IRROBA_PASSWORD):
        return None
    now = datetime.now(timezone.utc)
    if _irroba_token["value"] and _irroba_token["expires"] > now:
        return _irroba_token["value"]
    try:
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.post(f"{IRROBA_API_URL}/getToken",
                             json={"username": IRROBA_USERNAME, "password": IRROBA_PASSWORD})
            r.raise_for_status()
            data = r.json()
            tok = (data.get("data") or {}).get("authorization")
            if not tok:
                logger.error(f"Irroba token missing: {data}")
                return None
            _irroba_token["value"] = tok
            _irroba_token["expires"] = now + timedelta(minutes=25)  # refresh 5 min early
            logger.info("Irroba token refreshed")
            return tok
    except Exception as e:
        logger.error(f"Irroba token error: {e}")
        return None

def _extract_coupon(order: dict) -> str:
    """Try common field names Irroba may use for the applied coupon."""
    for k in ("coupon_code", "coupon", "voucher_code", "voucher"):
        v = order.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip().upper()
        if isinstance(v, dict):
            code = v.get("code") or v.get("name")
            if code: return str(code).strip().upper()
    return ""

def _extract_customer_name(order: dict) -> str:
    for k in ("customer_name", "firstname"):
        v = order.get(k)
        if isinstance(v, str) and v: return v
    cust = order.get("customer") or {}
    if isinstance(cust, dict):
        fn = (cust.get("firstname") or "").strip()
        ln = (cust.get("lastname") or "").strip()
        if fn or ln: return f"{fn} {ln}".strip()
    return ""

def _extract_total(order: dict) -> float:
    for k in ("total", "grand_total", "value_total", "amount"):
        v = order.get(k)
        try:
            if v is not None: return float(v)
        except Exception:
            pass
    return 0.0

def _extract_status(order: dict) -> str:
    sid = order.get("order_status_id") or order.get("status_id")
    try:
        sid = int(sid) if sid is not None else None
    except Exception:
        sid = None
    if sid and sid in IRROBA_STATUS_MAP:
        return IRROBA_STATUS_MAP[sid]
    s = order.get("status") or order.get("order_status")
    return str(s).lower() if s else "confirmado"

async def _upsert_irroba_order(order: dict) -> bool:
    coupon = _extract_coupon(order)
    if not coupon:
        return False
    bere = await db.users.find_one({"coupon": coupon, "role": "berezete"}, {"_id": 0})
    if not bere:
        return False
    total = _extract_total(order)
    commission = round(total * (bere.get("commission_pct", 10) / 100), 2)
    order_number = str(order.get("order_id") or order.get("order_number") or order.get("id") or "")
    if not order_number:
        return False
    doc = {
        "order_number": order_number,
        "berezete_id": bere["id"],
        "coupon": coupon,
        "customer_name": _extract_customer_name(order),
        "total": total,
        "commission": commission,
        "status": _extract_status(order),
        "created_at": order.get("date_added") or order.get("created_at") or now_iso(),
        "irroba_id": order.get("order_id") or order.get("id"),
    }
    existing = await db.orders.find_one({"order_number": order_number}, {"_id": 0, "id": 1})
    if existing:
        await db.orders.update_one({"order_number": order_number}, {"$set": doc})
    else:
        doc["id"] = str(uuid.uuid4())
        await db.orders.insert_one(doc)
    return True

async def irroba_fetch_order_detail(order_id: str) -> Optional[dict]:
    tok = await irroba_get_token()
    if not tok:
        return None
    try:
        async with httpx.AsyncClient(timeout=30) as c:
            r = await c.get(f"{IRROBA_API_URL}/order/{order_id}",
                            headers={"Authorization": tok, "Content-Type": "application/json"})
            if r.status_code == 401:
                _irroba_token["value"] = None
                tok = await irroba_get_token()
                if not tok: return None
                r = await c.get(f"{IRROBA_API_URL}/order/{order_id}",
                                headers={"Authorization": tok, "Content-Type": "application/json"})
            r.raise_for_status()
            body = r.json()
            data = body.get("data")
            if isinstance(data, list) and data:
                return data[0]
            if isinstance(data, dict):
                return data
    except Exception as e:
        logger.error(f"Irroba fetch order {order_id} error: {e}")
    return None

async def irroba_sync_recent(limit: int = 50) -> dict:
    """List recent orders and fetch detail for each (coupon_code lives only in detail)."""
    tok = await irroba_get_token()
    if not tok:
        return {"ok": False, "reason": "sem token"}
    matched = 0
    scanned = 0
    try:
        async with httpx.AsyncClient(timeout=45) as c:
            r = await c.get(f"{IRROBA_API_URL}/order",
                            headers={"Authorization": tok, "Content-Type": "application/json"},
                            params={"limit": limit, "sort": "date_added", "order": "DESC"})
            if r.status_code == 401:
                _irroba_token["value"] = None
                tok = await irroba_get_token()
                if not tok: return {"ok": False, "reason": "sem token após 401"}
                r = await c.get(f"{IRROBA_API_URL}/order",
                                headers={"Authorization": tok, "Content-Type": "application/json"},
                                params={"limit": limit, "sort": "date_added", "order": "DESC"})
            r.raise_for_status()
            body = r.json()
            orders = body.get("data") or []
            scanned = len(orders)
            for basic in orders:
                oid = basic.get("order_id") or basic.get("id")
                if not oid: continue
                # If we already have this order and status hasn't obviously changed, skip detail fetch
                existing = await db.orders.find_one({"irroba_id": oid}, {"_id": 0, "status": 1, "created_at": 1})
                if existing and existing.get("created_at"):
                    continue  # keep existing (already imported); webhook handles updates
                detail = await irroba_fetch_order_detail(str(oid))
                if not detail: continue
                if await _upsert_irroba_order(detail):
                    matched += 1
    except Exception as e:
        logger.error(f"Irroba sync error: {e}")
        return {"ok": False, "reason": str(e)}
    return {"ok": True, "scanned": scanned, "matched": matched}

async def irroba_sync_loop():
    while True:
        try:
            if IRROBA_API_URL and IRROBA_USERNAME and IRROBA_PASSWORD:
                result = await irroba_sync_recent(limit=50)
                logger.info(f"Irroba periodic sync: {result}")
        except Exception as e:
            logger.error(f"Irroba loop error: {e}")
        await asyncio.sleep(1800)  # 30 min

@api_router.post("/irroba/sync")
async def irroba_manual_sync(user: dict = Depends(require_admin)):
    return await irroba_sync_recent(limit=50)

@api_router.post("/irroba/webhook")
async def irroba_webhook(payload: dict):
    """Webhook receiver. Irroba sends {id, event, operation, store_id}. Fetch detail then upsert."""
    event = payload.get("event")
    order_id = payload.get("id")
    if event != "order" or not order_id:
        return {"ok": True, "ignored": True}
    detail = await irroba_fetch_order_detail(str(order_id))
    if not detail:
        return {"ok": False, "reason": "order não encontrado na Irroba"}
    ok = await _upsert_irroba_order(detail)
    return {"ok": ok}

# ------------------ SEED ------------------
async def seed_data():
    # Ensure admin exists
    admin_email = os.environ["ADMIN_EMAIL"].lower()
    admin_pwd = os.environ["ADMIN_PASSWORD"]
    admin = await db.users.find_one({"email": admin_email})
    if not admin:
        await db.users.insert_one({
            "id": str(uuid.uuid4()),
            "email": admin_email,
            "password_hash": hash_password(admin_pwd),
            "role": "admin",
            "name": "Bela Berê Admin",
            "active": True,
            "created_at": now_iso(),
        })
        logger.info(f"Admin criado: {admin_email}")
    else:
        if not verify_password(admin_pwd, admin["password_hash"]):
            await db.users.update_one({"email": admin_email}, {"$set": {"password_hash": hash_password(admin_pwd)}})

    # Seed berezetes if none
    count = await db.users.count_documents({"role": "berezete"})
    if count == 0:
        demo = [
            ("Ana Souza", "ana@berezetes.com", "ANA10", 12.0, "@anasouza", "https://images.unsplash.com/photo-1494790108377-be9c29b29330?crop=entropy&cs=srgb&fm=jpg&w=400"),
            ("Julia Ribeiro", "julia@berezetes.com", "JULIA10", 10.0, "@juliaribeiro", "https://images.unsplash.com/photo-1549317079-75d70028e3a5?crop=entropy&cs=srgb&fm=jpg&w=400"),
            ("Camila Ferreira", "camila@berezetes.com", "CAMILA10", 15.0, "@camilaf", "https://images.unsplash.com/photo-1626818590114-00e1cb5297c1?crop=entropy&cs=srgb&fm=jpg&w=400"),
        ]
        for name, email, coupon, pct, ig, photo in demo:
            await db.users.insert_one({
                "id": str(uuid.uuid4()),
                "email": email,
                "password_hash": hash_password("Berezete@2026"),
                "role": "berezete",
                "name": name,
                "instagram": ig,
                "phone": "+55 11 99999-0000",
                "pix_key": email,
                "coupon": coupon,
                "commission_pct": pct,
                "photo_url": photo,
                "active": True,
                "created_at": now_iso(),
            })
        # seed orders (last 30 days) — use SystemRandom (secrets-backed CSPRNG)
        import secrets as _sec
        _rng = _sec.SystemRandom()
        berezetes = await db.users.find({"role": "berezete"}, {"_id": 0}).to_list(100)
        customers = ["Maria Silva", "João Pereira", "Beatriz Lima", "Rafael Costa", "Larissa Alves", "Bruno Rocha", "Carla Nunes", "Pedro Souza", "Isabela Martins", "Gustavo Dias"]
        for b in berezetes:
            n_orders = _rng.randint(8, 20)
            for _ in range(n_orders):
                days_ago = _rng.randint(0, 28)
                total = round(_rng.uniform(80, 450), 2)
                commission = round(total * b["commission_pct"] / 100, 2)
                await db.orders.insert_one({
                    "id": str(uuid.uuid4()),
                    "order_number": f"IRB-{_rng.randint(100000, 999999)}",
                    "berezete_id": b["id"],
                    "coupon": b["coupon"],
                    "customer_name": _rng.choice(customers),
                    "total": total, "commission": commission,
                    "status": _rng.choice(["confirmado", "confirmado", "confirmado", "entregue", "processando"]),
                    "created_at": (datetime.now(timezone.utc) - timedelta(days=days_ago, hours=_rng.randint(0, 23))).isoformat(),
                })
        # seed payments
        for b in berezetes:
            await db.payments.insert_one({
                "id": str(uuid.uuid4()),
                "berezete_id": b["id"],
                "amount": round(_rng.uniform(200, 800), 2),
                "reference_month": (datetime.now(timezone.utc) - timedelta(days=35)).strftime("%Y-%m"),
                "method": "PIX", "status": "pago", "notes": "Pagamento mensal",
                "created_at": (datetime.now(timezone.utc) - timedelta(days=5)).isoformat(),
            })
        # seed campaigns
        campaigns = [
            {"title": "Campanha de Verão 2026", "description": "Ganhe 5% extra em vendas de protetores solares durante todo o mês.", "reward": "5% extra em comissão", "banner_url": "https://images.unsplash.com/photo-1583209814683-c023dd293cc6?w=800"},
            {"title": "Lançamento Sérum Vitamina C", "description": "Divulgue o novo sérum e concorra a um kit exclusivo.", "reward": "Kit premium Bela Berê", "banner_url": "https://images.unsplash.com/photo-1667266543254-505cf5b16ec4?w=800"},
            {"title": "Desafio Reels", "description": "Poste 5 reels usando produtos Bela Berê e ganhe bônus.", "reward": "R$ 200 em produtos", "banner_url": "https://images.unsplash.com/photo-1714479140002-62d1824fffb5?w=800"},
        ]
        for c in campaigns:
            await db.campaigns.insert_one({
                "id": str(uuid.uuid4()),
                **c,
                "starts_at": datetime.now(timezone.utc).isoformat(),
                "ends_at": (datetime.now(timezone.utc) + timedelta(days=30)).isoformat(),
                "active": True, "created_at": now_iso(),
            })
        # seed materials
        mats = [
            {"title": "Logo Oficial Bela Berê", "category": "logo", "url": "https://images.unsplash.com/photo-1583209814683-c023dd293cc6?w=400", "description": "Logo em alta resolução."},
            {"title": "Banner Verão", "category": "banner", "url": "https://images.unsplash.com/photo-1667266543254-505cf5b16ec4?w=800", "description": "Banner para stories."},
            {"title": "Foto Produto Sérum", "category": "photo", "url": "https://images.unsplash.com/photo-1714479140002-62d1824fffb5?w=600"},
            {"title": "Foto Produto Hidratante", "category": "photo", "url": "https://images.unsplash.com/photo-1730823736080-023eff349118?w=600"},
            {"title": "Story Lançamento", "category": "story", "url": "https://images.unsplash.com/photo-1626818590114-00e1cb5297c1?w=600"},
            {"title": "Legenda Reels", "category": "caption", "caption_text": "✨ Descobri o segredo pra pele iluminada! O novo Sérum Vitamina C da @belaberecosmeticos é MARAVILHOSO 💛 Usem meu cupom para desconto exclusivo!"},
            {"title": "PDF Kit Divulgação", "category": "pdf", "url": "https://example.com/kit.pdf", "description": "Guia completo de divulgação."},
        ]
        for m in mats:
            await db.materials.insert_one({"id": str(uuid.uuid4()), **m, "created_at": now_iso()})
        # notifications
        for b in berezetes:
            await db.notifications.insert_one({
                "id": str(uuid.uuid4()), "berezete_id": b["id"],
                "title": "Bem-vinda ao Portal Berezetes!",
                "body": "Explore seu painel, cupom e materiais exclusivos.",
                "read": False, "created_at": now_iso(),
            })
        logger.info(f"Seed complete: {len(berezetes)} berezetes")

# ------------------ Startup ------------------
@app.on_event("startup")
async def startup():
    await db.users.create_index("email", unique=True)
    await db.users.create_index("coupon")
    await db.orders.create_index("berezete_id")
    await db.orders.create_index("order_number")
    await db.payments.create_index("berezete_id")
    await db.notifications.create_index("berezete_id")
    await db.login_attempts.create_index("identifier")
    await db.password_reset_tokens.create_index("token", unique=True)
    await db.password_reset_tokens.create_index("expires_at", expireAfterSeconds=0)
    init_storage()
    await seed_data()
    asyncio.create_task(irroba_sync_loop())
    logger.info("Portal Berezetes API started")

@app.on_event("shutdown")
async def shutdown():
    client.close()

# ------------------ Health ------------------
@api_router.get("/")
async def root():
    return {"service": "Portal Berezetes", "status": "ok"}

app.include_router(api_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[os.environ.get("FRONTEND_URL", "*"), "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
