import re
import uuid
from functools import wraps
from typing import Optional
from flask import jsonify, session
from werkzeug.security import check_password_hash, generate_password_hash

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^[6-9]\d{9}$")
PIN_RE = re.compile(r"^\d{6}$")


def hash_password(password: str) -> str:
    """Hash a plaintext password using Werkzeug's secure PBKDF2/scrypt implementation."""
    return generate_password_hash(password)


def verify_password(password_hash: str, password: str) -> bool:
    """Verify a plaintext password against a stored password hash."""
    return check_password_hash(password_hash, password)


def validate_email(email: str) -> Optional[str]:
    cleaned = (email or "").strip().lower()
    if not cleaned:
        return "Email address is required."
    if len(cleaned) > 120 or not EMAIL_RE.match(cleaned):
        return "Please enter a valid email address."
    return None


def validate_password(password: str) -> Optional[str]:
    if not password:
        return "Password is required."
    if len(password) < 8:
        return "Password must be at least 8 characters long."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "Password must include at least one letter and one number."
    return None


def validate_phone(phone: str, required: bool = False) -> Optional[str]:
    cleaned = re.sub(r"[\s\-+]", "", (phone or "").strip())
    if cleaned.startswith("91") and len(cleaned) == 12:
        cleaned = cleaned[2:]
    if not cleaned:
        return "Mobile number is required." if required else None
    if not PHONE_RE.match(cleaned):
        return "Please enter a valid 10-digit Indian mobile number."
    return None


def normalize_phone(phone: str) -> str:
    cleaned = re.sub(r"[\s\-+]", "", (phone or "").strip())
    if cleaned.startswith("91") and len(cleaned) == 12:
        cleaned = cleaned[2:]
    return cleaned


def validate_postal_code(pin: str, required: bool = False) -> Optional[str]:
    cleaned = (pin or "").strip()
    if not cleaned:
        return "6-digit PIN code is required." if required else None
    if not PIN_RE.match(cleaned):
        return "Please enter a valid 6-digit Indian PIN code."
    return None


def get_or_create_guest_session_id() -> str:
    """Return a stable anonymous session identifier for guest cart and wishlist continuity."""
    sid = session.get("guest_sid")
    if not sid:
        sid = uuid.uuid4().hex
        session["guest_sid"] = sid
        session.permanent = True
    return sid


def login_required(view):
    """Require an authenticated user session for protected API endpoints."""

    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("user_id"):
            return jsonify({"error": "Authentication required. Please sign in to continue."}), 401
        return view(*args, **kwargs)

    return wrapped
