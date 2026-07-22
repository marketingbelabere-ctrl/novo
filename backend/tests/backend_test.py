"""Portal Berezetes backend tests.

Order matters: lockout test uses a dummy email; ana's password change is
reverted; admin dedup tests use TEST_ prefixed emails.
"""
import os
import uuid
import pytest
import requests

BASE_URL = os.environ["REACT_APP_BACKEND_URL"].rstrip("/") if os.environ.get("REACT_APP_BACKEND_URL") else "https://portal-cosmetica.preview.emergentagent.com"
API = f"{BASE_URL}/api"

ADMIN = {"email": "marketingbelabere@gmail.com", "password": "BelaBere@2026"}
ANA = {"email": "ana@berezetes.com", "password": "Berezete@2026"}


def _login(session: requests.Session, creds):
    r = session.post(f"{API}/auth/login", json=creds)
    assert r.status_code == 200, f"login failed {r.status_code} {r.text}"
    return r.json()


@pytest.fixture(scope="session")
def admin_session():
    s = requests.Session()
    _login(s, ADMIN)
    return s


@pytest.fixture(scope="session")
def ana_session():
    s = requests.Session()
    _login(s, ANA)
    return s


# ---------------- AUTH ----------------
class TestAuth:
    def test_admin_login_and_me(self):
        s = requests.Session()
        data = _login(s, ADMIN)
        assert data["user"]["role"] == "admin"
        assert data["user"]["email"] == ADMIN["email"]
        assert "access_token" in s.cookies
        assert "refresh_token" in s.cookies
        me = s.get(f"{API}/auth/me")
        assert me.status_code == 200
        assert me.json()["email"] == ADMIN["email"]
        assert me.json()["role"] == "admin"

    def test_berezete_login_fields(self, ana_session):
        me = ana_session.get(f"{API}/auth/me").json()
        assert me["role"] == "berezete"
        assert me["coupon"] == "ANA10"
        assert me["commission_pct"] == 12

    def test_wrong_password_401(self):
        r = requests.post(f"{API}/auth/login", json={"email": ADMIN["email"], "password": "wrong-xxxx"})
        assert r.status_code == 401

    def test_bruteforce_lockout(self):
        # Use unique dummy email to avoid locking real accounts
        dummy = f"locktest_{uuid.uuid4().hex[:6]}@example.com"
        last = None
        for _ in range(6):
            last = requests.post(f"{API}/auth/login", json={"email": dummy, "password": "bad"})
        # After 5 failures the 6th (or 5th+) should be 429
        assert last.status_code == 429, f"expected 429 got {last.status_code}"


# ---------------- DASHBOARD ----------------
class TestDashboard:
    def test_berezete_dashboard(self, ana_session):
        r = ana_session.get(f"{API}/dashboard/berezete")
        assert r.status_code == 200
        d = r.json()
        assert d["coupon"] == "ANA10"
        s = d["stats"]
        for k in ("sales_month", "commission_month", "orders_month"):
            assert isinstance(s[k], (int, float))
        assert isinstance(d["daily"], list)

    def test_admin_dashboard(self, admin_session):
        r = admin_session.get(f"{API}/dashboard/admin")
        assert r.status_code == 200
        d = r.json()
        assert d["total_berezetes"] == 3
        assert d["total_orders_month"] >= 1
        assert d["total_sales_month"] > 0
        assert isinstance(d["top_berezetes"], list) and len(d["top_berezetes"]) >= 1
        top0 = d["top_berezetes"][0]
        assert "name" in top0 and "coupon" in top0 and "photo_url" in top0


# ---------------- ORDERS ----------------
class TestOrders:
    def test_berezete_sees_own_only(self, ana_session):
        r = ana_session.get(f"{API}/orders")
        assert r.status_code == 200
        rows = r.json()
        assert len(rows) > 0
        assert all(o["coupon"] == "ANA10" for o in rows)

    def test_admin_sees_all(self, admin_session):
        r = admin_session.get(f"{API}/orders")
        assert r.status_code == 200
        rows = r.json()
        coupons = {o["coupon"] for o in rows}
        assert len(coupons) >= 2  # multiple berezetes

    def test_filter_q_and_status(self, admin_session):
        r = admin_session.get(f"{API}/orders", params={"q": "ANA10"})
        assert r.status_code == 200
        assert all("ANA10" in (o.get("coupon") or "") or "ANA10" in (o.get("order_number") or "") for o in r.json())
        r = admin_session.get(f"{API}/orders", params={"status": "confirmado"})
        assert r.status_code == 200
        assert all(o["status"] == "confirmado" for o in r.json())


# ---------------- CAMPAIGNS ----------------
class TestCampaigns:
    def test_list_active(self, ana_session):
        r = ana_session.get(f"{API}/campaigns", params={"active_only": "true"})
        assert r.status_code == 200
        assert len(r.json()) >= 3

    def test_admin_create(self, admin_session):
        payload = {
            "title": "TEST_Campaign", "description": "desc",
            "starts_at": "2026-01-01T00:00:00+00:00",
            "ends_at": "2026-02-01T00:00:00+00:00",
            "reward": "brinde", "active": True,
        }
        r = admin_session.post(f"{API}/campaigns", json=payload)
        assert r.status_code == 200
        assert r.json()["title"] == "TEST_Campaign"
        # cleanup
        cid = r.json()["id"]
        admin_session.delete(f"{API}/campaigns/{cid}")

    def test_berezete_cannot_create(self, ana_session):
        r = ana_session.post(f"{API}/campaigns", json={
            "title": "x", "description": "d", "starts_at": "2026-01-01T00:00:00+00:00",
            "ends_at": "2026-02-01T00:00:00+00:00",
        })
        assert r.status_code == 403


# ---------------- MATERIALS ----------------
class TestMaterials:
    def test_list_materials(self, ana_session):
        r = ana_session.get(f"{API}/materials")
        assert r.status_code == 200
        cats = {m["category"] for m in r.json()}
        expected = {"photo", "video", "story", "logo", "banner", "caption", "pdf"}
        # at least these categories present in seed (video may not be seeded)
        assert {"photo", "story", "logo", "banner", "caption", "pdf"}.issubset(cats), f"missing categories, got {cats}"

    def test_berezete_cannot_post(self, ana_session):
        r = ana_session.post(f"{API}/materials", json={"title": "x", "category": "photo"})
        assert r.status_code == 403


# ---------------- PAYMENTS ----------------
class TestPayments:
    def test_berezete_sees_own(self, ana_session):
        r = ana_session.get(f"{API}/payments")
        assert r.status_code == 200
        rows = r.json()
        assert len(rows) > 0
        # can't check berezete_id directly without id, but ensure all match ana coupon after enrichment or all have same berezete_id
        ids = {p["berezete_id"] for p in rows}
        assert len(ids) == 1

    def test_admin_sees_all_with_names(self, admin_session):
        r = admin_session.get(f"{API}/payments")
        assert r.status_code == 200
        rows = r.json()
        assert len(rows) >= 3
        assert all("berezete_name" in p and "berezete_coupon" in p for p in rows)

    def test_admin_create_payment_creates_notification(self, admin_session, ana_session):
        me = ana_session.get(f"{API}/auth/me").json()
        before = len(ana_session.get(f"{API}/notifications").json())
        payload = {
            "berezete_id": me["id"], "amount": 123.45,
            "reference_month": "2026-01", "method": "PIX", "notes": "TEST_payment"
        }
        r = admin_session.post(f"{API}/payments", json=payload)
        assert r.status_code == 200
        assert r.json()["status"] == "pago"
        after = ana_session.get(f"{API}/notifications").json()
        assert len(after) == before + 1
        assert any("Pagamento" in n["title"] for n in after)


# ---------------- RANKING ----------------
class TestRanking:
    def test_ranking_structure(self, ana_session):
        r = ana_session.get(f"{API}/ranking")
        assert r.status_code == 200
        rows = r.json()
        assert len(rows) >= 1
        for i, row in enumerate(rows[:3]):
            for k in ("position", "badge", "sales", "orders", "commission"):
                assert k in row
            assert row["position"] == i + 1
        badges = [r["badge"] for r in rows[:3]]
        assert badges[0] == "gold"
        if len(rows) > 1: assert badges[1] == "silver"
        if len(rows) > 2: assert badges[2] == "bronze"


# ---------------- NOTIFICATIONS ----------------
class TestNotifications:
    def test_list_and_mark_read(self, ana_session):
        r = ana_session.get(f"{API}/notifications")
        assert r.status_code == 200
        rows = r.json()
        assert len(rows) >= 1
        nid = rows[0]["id"]
        r2 = ana_session.post(f"{API}/notifications/{nid}/read")
        assert r2.status_code == 200
        rows2 = ana_session.get(f"{API}/notifications").json()
        target = next(n for n in rows2 if n["id"] == nid)
        assert target["read"] is True

    def test_admin_broadcast(self, admin_session, ana_session):
        before = len(ana_session.get(f"{API}/notifications").json())
        r = admin_session.post(f"{API}/notifications", json={
            "target": "all", "title": "TEST_Broadcast", "body": "hello", "send_email": False
        })
        assert r.status_code == 200
        assert r.json()["sent"] >= 3
        after = ana_session.get(f"{API}/notifications").json()
        assert len(after) > before


# ---------------- PROFILE ----------------
class TestProfile:
    def test_patch_me(self, ana_session):
        new_phone = f"+55 11 9{uuid.uuid4().int % 100000000:08d}"
        r = ana_session.patch(f"{API}/me", json={
            "phone": new_phone, "instagram": "@ana_updated",
            "pix_key": "ana@pix.com", "photo_url": "https://example.com/a.jpg"
        })
        assert r.status_code == 200
        me = ana_session.get(f"{API}/auth/me").json()
        assert me["phone"] == new_phone
        assert me["instagram"] == "@ana_updated"


# ---------------- CHANGE PASSWORD ----------------
class TestChangePassword:
    def test_wrong_current(self, ana_session):
        r = ana_session.post(f"{API}/auth/change-password", json={"current": "WRONG", "new": "Whatever@2026"})
        assert r.status_code == 400

    def test_success_and_restore(self):
        s = requests.Session()
        _login(s, ANA)
        new_pwd = "NewPass@2026"
        r = s.post(f"{API}/auth/change-password", json={"current": ANA["password"], "new": new_pwd})
        assert r.status_code == 200
        # login with new
        s2 = requests.Session()
        r2 = s2.post(f"{API}/auth/login", json={"email": ANA["email"], "password": new_pwd})
        assert r2.status_code == 200
        # restore
        r3 = s2.post(f"{API}/auth/change-password", json={"current": new_pwd, "new": ANA["password"]})
        assert r3.status_code == 200


# ---------------- REPORTS ----------------
class TestReports:
    def test_reports_summary(self, admin_session):
        r = admin_session.get(f"{API}/reports/summary")
        assert r.status_code == 200
        d = r.json()
        assert "monthly" in d
        for m in d["monthly"]:
            for k in ("sales", "commission", "orders"):
                assert isinstance(m[k], (int, float))

    def test_reports_forbidden_for_berezete(self, ana_session):
        r = ana_session.get(f"{API}/reports/summary")
        assert r.status_code == 403


# ---------------- IRROBA (real integration) ----------------
class TestIrroba:
    def test_webhook_non_order_event_ignored(self):
        r = requests.post(f"{API}/irroba/webhook", json={"id": "999", "event": "product"})
        assert r.status_code == 200
        body = r.json()
        assert body.get("ok") is True and body.get("ignored") is True

    def test_webhook_bogus_order_does_not_500(self):
        # event=order with a bogus id must not raise 500; must return ok:false OR ok:true
        r = requests.post(f"{API}/irroba/webhook", json={"id": "999999999", "event": "order"})
        assert r.status_code == 200, f"expected 200 got {r.status_code} body={r.text}"
        body = r.json()
        assert "ok" in body

    def test_webhook_missing_event_or_id_ignored(self):
        r = requests.post(f"{API}/irroba/webhook", json={})
        assert r.status_code == 200
        assert r.json().get("ignored") is True

    def test_irroba_sync_admin(self, admin_session):
        r = admin_session.post(f"{API}/irroba/sync")
        assert r.status_code == 200, r.text
        d = r.json()
        assert d.get("ok") is True, d
        assert isinstance(d.get("scanned"), int)
        assert d["scanned"] > 0, f"expected scanned>0, got {d}"
        assert isinstance(d.get("matched"), int)

    def test_irroba_sync_forbidden_for_berezete(self, ana_session):
        r = ana_session.post(f"{API}/irroba/sync")
        assert r.status_code == 403


# ---------------- PASSWORD RESET ----------------
class TestPasswordReset:
    def _get_token_for(self, email: str) -> str:
        """Trigger forgot-password and read token from MongoDB."""
        # Use pymongo synchronously
        import pymongo
        r = requests.post(f"{API}/auth/forgot-password", json={"email": email})
        assert r.status_code == 200 and r.json() == {"ok": True}
        mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
        db_name = os.environ.get("DB_NAME", "portal_berezetes")
        client = pymongo.MongoClient(mongo_url)
        db = client[db_name]
        # Find latest unused token for this user
        user = db.users.find_one({"email": email.lower()})
        assert user is not None, "user not found"
        rec = db.password_reset_tokens.find_one(
            {"user_id": user["id"], "used": False},
            sort=[("created_at", pymongo.DESCENDING)],
        )
        assert rec is not None, "reset token not created"
        assert "expires_at" in rec
        return rec["token"]

    def test_forgot_password_valid_email_creates_token(self):
        import pymongo
        from datetime import datetime, timezone, timedelta
        mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
        db_name = os.environ.get("DB_NAME", "portal_berezetes")
        client = pymongo.MongoClient(mongo_url)
        db = client[db_name]
        user = db.users.find_one({"email": ANA["email"]})
        assert user is not None
        before = db.password_reset_tokens.count_documents({"user_id": user["id"]})
        r = requests.post(f"{API}/auth/forgot-password", json={"email": ANA["email"]})
        assert r.status_code == 200 and r.json() == {"ok": True}
        after = db.password_reset_tokens.count_documents({"user_id": user["id"]})
        assert after == before + 1
        rec = db.password_reset_tokens.find_one(
            {"user_id": user["id"], "used": False},
            sort=[("created_at", pymongo.DESCENDING)],
        )
        assert rec["used"] is False
        assert isinstance(rec["token"], str) and len(rec["token"]) > 20
        # expires_at ~ 1h in future
        exp = rec["expires_at"]
        if exp.tzinfo is None:
            exp = exp.replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        diff = (exp - now).total_seconds()
        assert 3300 < diff < 3900, f"expected ~1h, got {diff}s"

    def test_forgot_password_nonexistent_email_no_token(self):
        import pymongo
        mongo_url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
        db_name = os.environ.get("DB_NAME", "portal_berezetes")
        client = pymongo.MongoClient(mongo_url)
        db = client[db_name]
        before = db.password_reset_tokens.count_documents({})
        bogus = f"nobody_{uuid.uuid4().hex[:6]}@nowhere.com"
        r = requests.post(f"{API}/auth/forgot-password", json={"email": bogus})
        assert r.status_code == 200 and r.json() == {"ok": True}
        after = db.password_reset_tokens.count_documents({})
        assert after == before, "no token must be created for non-existent email"

    def test_reset_password_short_password(self):
        token = self._get_token_for(ANA["email"])
        r = requests.post(f"{API}/auth/reset-password", json={"token": token, "new_password": "abc"})
        assert r.status_code == 400

    def test_reset_password_bogus_token(self):
        r = requests.post(f"{API}/auth/reset-password", json={
            "token": "totally-bogus-token-xyz-" + uuid.uuid4().hex,
            "new_password": "SomePwd@2026",
        })
        assert r.status_code == 400

    def test_reset_password_full_flow_and_restore(self):
        """Reset ana's password, verify login works, then restore via change-password."""
        new_pwd = f"Reset@{uuid.uuid4().hex[:6]}"
        token = self._get_token_for(ANA["email"])
        # Reset with valid token
        r = requests.post(f"{API}/auth/reset-password", json={"token": token, "new_password": new_pwd})
        assert r.status_code == 200 and r.json() == {"ok": True}
        # Old password no longer works
        r_old = requests.post(f"{API}/auth/login", json={"email": ANA["email"], "password": ANA["password"]})
        assert r_old.status_code == 401
        # New password works
        s = requests.Session()
        r_new = s.post(f"{API}/auth/login", json={"email": ANA["email"], "password": new_pwd})
        assert r_new.status_code == 200
        # Same token cannot be reused
        r_reuse = requests.post(f"{API}/auth/reset-password", json={"token": token, "new_password": "OtherPwd@2026"})
        assert r_reuse.status_code == 400
        assert "usado" in r_reuse.json().get("detail", "").lower() or "inválido" in r_reuse.json().get("detail", "").lower()
        # Restore original password via change-password
        r_restore = s.post(f"{API}/auth/change-password", json={"current": new_pwd, "new": ANA["password"]})
        assert r_restore.status_code == 200
        # Verify original works again
        r_final = requests.post(f"{API}/auth/login", json={"email": ANA["email"], "password": ANA["password"]})
        assert r_final.status_code == 200


# ---------------- BEREZETES CRUD ----------------
class TestBerezetesCRUD:
    def test_berezete_list_forbidden(self, ana_session):
        r = ana_session.get(f"{API}/berezetes")
        assert r.status_code == 403

    def test_create_and_duplicate_errors(self, admin_session):
        email = f"TEST_new_{uuid.uuid4().hex[:6]}@berezetes.com"
        coupon = f"TST{uuid.uuid4().hex[:4].upper()}"
        r = admin_session.post(f"{API}/berezetes", json={
            "name": "TEST Nova", "email": email, "coupon": coupon,
            "commission_pct": 8.0, "password": "Berezete@2026"
        })
        assert r.status_code == 200, r.text
        bid = r.json()["id"]

        # duplicate email
        r2 = admin_session.post(f"{API}/berezetes", json={
            "name": "dup", "email": email, "coupon": f"OTHER{uuid.uuid4().hex[:4].upper()}"
        })
        assert r2.status_code == 400

        # duplicate coupon
        r3 = admin_session.post(f"{API}/berezetes", json={
            "name": "dup", "email": f"other_{uuid.uuid4().hex[:6]}@x.com", "coupon": coupon
        })
        assert r3.status_code == 400

        # cleanup: soft delete
        admin_session.delete(f"{API}/berezetes/{bid}")
