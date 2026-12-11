from flask import Blueprint, jsonify, request, session
from backend.db import get_db
from backend.security import (
    hash_password,
    login_required,
    normalize_phone,
    validate_email,
    validate_password,
    validate_phone,
    validate_postal_code,
    verify_password,
)
from backend.services.cart import get_cart_summary, merge_guest_data_to_user

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


def _serialize_user(row) -> dict:
    return {
        "id": row["id"],
        "full_name": row["full_name"],
        "email": row["email"],
        "phone": row["phone"],
        "default_address_line1": row["default_address_line1"],
        "default_address_line2": row["default_address_line2"],
        "default_city": row["default_city"],
        "default_state": row["default_state"],
        "default_postal_code": row["default_postal_code"],
        "created_at": row["created_at"],
    }


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    phone = (data.get("phone") or "").strip()
    password = data.get("password") or ""

    if len(full_name) < 2:
        return jsonify({"error": "Full name must be at least 2 characters."}), 400
    if err := validate_email(email):
        return jsonify({"error": err}), 400
    if err := validate_phone(phone, required=False):
        return jsonify({"error": err}), 400
    if err := validate_password(password):
        return jsonify({"error": err}), 400

    db = get_db()
    if db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone():
        return jsonify({"error": "An account with this email already exists."}), 409

    cur = db.execute(
        """
        INSERT INTO users (full_name, email, phone, password_hash)
        VALUES (?, ?, ?, ?)
        """,
        (full_name, email, normalize_phone(phone), hash_password(password)),
    )
    user_id = cur.lastrowid
    db.commit()

    guest_sid = session.pop("guest_sid", None)
    session["user_id"] = user_id
    session.permanent = True
    merge_guest_data_to_user(user_id, guest_sid)

    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return jsonify({"user": _serialize_user(user), "cart": get_cart_summary()}), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if err := validate_email(email):
        return jsonify({"error": err}), 400
    if not password:
        return jsonify({"error": "Password is required."}), 400

    db = get_db()
    user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if not user or not verify_password(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    guest_sid = session.pop("guest_sid", None)
    session["user_id"] = user["id"]
    session.permanent = True
    merge_guest_data_to_user(user["id"], guest_sid)

    return jsonify({"user": _serialize_user(user), "cart": get_cart_summary()}), 200


@auth_bp.post("/logout")
def logout():
    session.pop("user_id", None)
    return jsonify({"ok": True, "cart": get_cart_summary()}), 200


@auth_bp.get("/me")
def me():
    user_id = session.get("user_id")
    if not user_id:
        return jsonify({"user": None}), 200
    db = get_db()
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        session.pop("user_id", None)
        return jsonify({"user": None}), 200
    return jsonify({"user": _serialize_user(user)}), 200


@auth_bp.put("/profile")
@login_required
def update_profile():
    data = request.get_json(silent=True) or {}
    full_name = (data.get("full_name") or "").strip()
    phone = (data.get("phone") or "").strip()
    line1 = (data.get("default_address_line1") or "").strip()
    line2 = (data.get("default_address_line2") or "").strip()
    city = (data.get("default_city") or "").strip()
    state = (data.get("default_state") or "").strip()
    pin = (data.get("default_postal_code") or "").strip()

    if len(full_name) < 2:
        return jsonify({"error": "Full name must be at least 2 characters."}), 400
    if err := validate_phone(phone, required=False):
        return jsonify({"error": err}), 400
    if err := validate_postal_code(pin, required=False):
        return jsonify({"error": err}), 400

    db = get_db()
    user_id = session["user_id"]
    db.execute(
        """
        UPDATE users
        SET full_name = ?, phone = ?,
            default_address_line1 = ?, default_address_line2 = ?,
            default_city = ?, default_state = ?, default_postal_code = ?,
            updated_at = datetime('now')
        WHERE id = ?
        """,
        (full_name, normalize_phone(phone), line1, line2, city, state, pin, user_id),
    )
    db.commit()

    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return jsonify({"user": _serialize_user(user)}), 200


@auth_bp.put("/password")
@login_required
def change_password():
    data = request.get_json(silent=True) or {}
    current_password = data.get("current_password") or ""
    new_password = data.get("new_password") or ""

    if not current_password:
        return jsonify({"error": "Current password is required."}), 400
    if err := validate_password(new_password):
        return jsonify({"error": err}), 400
    if current_password == new_password:
        return jsonify({"error": "New password must differ from current password."}), 400

    db = get_db()
    user_id = session["user_id"]
    user = db.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user or not verify_password(user["password_hash"], current_password):
        return jsonify({"error": "Current password is incorrect."}), 401

    db.execute(
        "UPDATE users SET password_hash = ?, updated_at = datetime('now') WHERE id = ?",
        (hash_password(new_password), user_id),
    )
    db.commit()
    return jsonify({"ok": True, "message": "Password updated successfully."}), 200
