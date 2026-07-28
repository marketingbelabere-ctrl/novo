"""Application configuration loaded from environment variables."""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    # Database
    database_url: str
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_hours: int = 12
    refresh_token_days: int = 30

    # App
    app_name: str = "portal-berezetes"
    frontend_url: str = "http://localhost:3000"
    cors_origins: list = None

    # External services
    storage_url: str = "https://integrations.emergentagent.com/objstore/api/v1/storage"
    email_base_url: str = "https://integrations.emergentagent.com"
    emergent_llm_key: str = ""
    emergent_email_key: str = ""
    email_from_name: str = "Bela Berê Cosméticos"

    # Admin bootstrap
    admin_email: str = ""
    admin_password: str = ""

    @classmethod
    def from_env(cls) -> "Settings":
        frontend = os.getenv("FRONTEND_URL", "http://localhost:3000").rstrip("/")
        origins = [frontend, "http://localhost:3000", "http://localhost:3001"]
        return cls(
            database_url=os.getenv("SUPABASE_DB_URL", ""),
            jwt_secret=os.getenv("JWT_SECRET", "change-me-in-production"),
            app_name=os.getenv("APP_NAME", "portal-berezetes"),
            frontend_url=frontend,
            cors_origins=origins,
            storage_url=os.getenv("STORAGE_URL", "https://integrations.emergentagent.com/objstore/api/v1/storage"),
            email_base_url=os.getenv("EMAIL_BASE_URL", "https://integrations.emergentagent.com"),
            emergent_llm_key=os.getenv("EMERGENT_LLM_KEY", ""),
            emergent_email_key=os.getenv("EMERGENT_EMAIL_KEY", ""),
            email_from_name=os.getenv("EMAIL_FROM_NAME", "Bela Berê Cosméticos"),
            admin_email=os.getenv("ADMIN_EMAIL", ""),
            admin_password=os.getenv("ADMIN_PASSWORD", ""),
        )


settings = Settings.from_env()
