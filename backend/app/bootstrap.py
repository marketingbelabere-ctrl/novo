"""Admin bootstrap — ensures an admin account exists on startup.

No demo data is created. Only the admin account from environment variables
is created if it doesn't already exist.
"""

import logging
from app.security import hash_password, verify_password
from app.repositories import user_repo
from app.config import settings

logger = logging.getLogger(__name__)


def bootstrap_admin():
    if not settings.admin_email or not settings.admin_password:
        logger.warning("ADMIN_EMAIL or ADMIN_PASSWORD not set — skipping admin bootstrap")
        return

    email = settings.admin_email.lower()
    admin = user_repo.get_by_email(email)
    if not admin:
        user_repo.create({
            "email": email,
            "password_hash": hash_password(settings.admin_password),
            "role": "admin",
            "name": "Bela Berê Admin",
        })
        logger.info(f"Admin account created: {email}")
    else:
        if not verify_password(settings.admin_password, admin["password_hash"]):
            user_repo.update_password(admin["id"], hash_password(settings.admin_password))
            logger.info(f"Admin password updated for: {email}")
