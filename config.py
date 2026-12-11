import os
from datetime import timedelta
from dotenv import load_dotenv

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE_DIR, ".env"))


class Config:
    """Base application configuration."""

    SECRET_KEY = os.environ.get("SECRET_KEY", "modave-dev-secret-change-in-production")
    _IS_VERCEL = bool(os.environ.get("VERCEL"))
    DATABASE_PATH = (
        "/tmp/modave.db"
        if _IS_VERCEL
        else os.path.join(
            BASE_DIR, os.environ.get("DATABASE_PATH", os.path.join("instance", "modave.db"))
        )
    )
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
    SESSION_COOKIE_SECURE = (
        os.environ.get("SESSION_COOKIE_SECURE", "true" if _IS_VERCEL else "false").lower()
        == "true"
    )
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)
    FREE_SHIPPING_THRESHOLD = 2000
    STANDARD_SHIPPING_FEE = 99


class TestingConfig(Config):
    """Configuration used during automated pytest runs."""

    TESTING = True
    SECRET_KEY = "test-secret-key"
    SESSION_COOKIE_SECURE = False
