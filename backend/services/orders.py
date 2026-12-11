import secrets
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from backend.db import get_db
from backend.security import (
    normalize_phone,
    validate_email,
    validate_phone,
    validate_postal_code,
)
from backend.services.cart import calculate_totals

VALID_PAYMENT_METHODS = ("COD", "UPI", "CARD")


class OrderError(Exception):
    """Domain error raised for checkout and order failures."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _validate_shipping_payload(data: Dict[str, Any]) -> Dict[str, str]:
    name = (data.get("shipping_name") or "").strip()
    email = (data.get("shipping_email") or "").strip().lower()
    phone = (data.get("shipping_phone") or "").strip()
    line1 = (data.get("shipping_address_line1") or "").strip()
    line2 = (data.get("shipping_address_line2") or "").strip()
    city = (data.get("shipping_city") or "").strip()
    state = (data.get("shipping_state") or "").strip()
    pin = (data.get("shipping_postal_code") or "").strip()
    payment_method = (data.get("payment_method") or "COD").strip().upper()

    if len(name) < 2:
        raise OrderError("Recipient full name must be at least 2 characters.")
    if err := validate_email(email):
        raise OrderError(err)
    if err := validate_phone(phone, required=True):
        raise OrderError(err)
    if len(line1) < 6:
        raise OrderError("Street address must be at least 6 characters.")
    if len(city) < 2:
        raise OrderError("City is required.")
    if len(state) < 2:
        raise OrderError("State is required.")
    if err := validate_postal_code(pin, required=True):
        raise OrderError(err)
    if payment_method not in VALID_PAYMENT_METHODS:
        raise OrderError("Payment method must be COD, UPI, or CARD.")

    return {
        "shipping_name": name,
        "shipping_email": email,
        "shipping_phone": normalize_phone(phone),
        "shipping_address_line1": line1,
        "shipping_address_line2": line2,
        "shipping_city": city,
        "shipping_state": state,
        "shipping_postal_code": pin,
        "payment_method": payment_method,
    }


def _generate_order_number() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = secrets.token_hex(3).upper()
    return f"MDV-{stamp}-{suffix}"


def _serialize_order(order_row, item_rows) -> Dict[str, Any]:
    return {
        "id": order_row["id"],
        "order_number": order_row["order_number"],
        "status": order_row["status"],
        "payment_method": order_row["payment_method"],
        "payment_status": order_row["payment_status"],
        "shipping": {
            "name": order_row["shipping_name"],
            "email": order_row["shipping_email"],
            "phone": order_row["shipping_phone"],
            "address_line1": order_row["shipping_address_line1"],
            "address_line2": order_row["shipping_address_line2"],
            "city": order_row["shipping_city"],
            "state": order_row["shipping_state"],
            "postal_code": order_row["shipping_postal_code"],
        },
        "subtotal": order_row["subtotal"],
        "shipping_fee": order_row["shipping_fee"],
        "tax_amount": order_row["tax_amount"],
        "total_amount": order_row["total_amount"],
        "created_at": order_row["created_at"],
        "items": [
            {
                "product_id": item["product_id"],
                "variant_id": item["variant_id"],
                "product_name": item["product_name"],
                "product_image": item["product_image"],
                "size": item["size"],
                "color": item["color"],
                "unit_price": item["unit_price"],
                "quantity": item["quantity"],
                "line_total": item["line_total"],
            }
            for item in item_rows
        ],
    }


def place_order(user_id: int, payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate shipping info, verify & deduct stock atomically, and persist the order."""
    shipping = _validate_shipping_payload(payload)
    save_address = bool(payload.get("save_address", False))

    db = get_db()
    try:
        db.execute("BEGIN IMMEDIATE")

        cart_rows = db.execute(
            """
            SELECT
                c.id AS cart_item_id,
                c.quantity,
                v.id AS variant_id,
                v.product_id,
                v.size,
                v.color,
                v.stock,
                p.name AS product_name,
                p.price,
                p.image_url,
                p.is_active
            FROM cart_items c
            JOIN product_variants v ON v.id = c.variant_id
            JOIN products p ON p.id = v.product_id
            WHERE c.user_id = ?
            """,
            (user_id,),
        ).fetchall()

        if not cart_rows:
            raise OrderError("Your shopping bag is empty.", 400)

        subtotal = 0
        for row in cart_rows:
            if not row["is_active"]:
                raise OrderError(f"{row['product_name']} is no longer available.", 409)
            if row["stock"] < row["quantity"]:
                raise OrderError(
                    f"Insufficient stock for {row['product_name']} ({row['size']} / {row['color']}). "
                    f"Available: {row['stock']}, requested: {row['quantity']}.",
                    409,
                )
            subtotal += row["price"] * row["quantity"]

        totals = calculate_totals(subtotal)
        order_number = _generate_order_number()
        payment_status = "Pending (Cash on Delivery)" if shipping["payment_method"] == "COD" else "Paid (Simulated)"

        cur = db.execute(
            """
            INSERT INTO orders (
                order_number, user_id, status, payment_method, payment_status,
                shipping_name, shipping_email, shipping_phone,
                shipping_address_line1, shipping_address_line2,
                shipping_city, shipping_state, shipping_postal_code,
                subtotal, shipping_fee, tax_amount, total_amount
            ) VALUES (?, ?, 'Confirmed', ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                order_number,
                user_id,
                shipping["payment_method"],
                payment_status,
                shipping["shipping_name"],
                shipping["shipping_email"],
                shipping["shipping_phone"],
                shipping["shipping_address_line1"],
                shipping["shipping_address_line2"],
                shipping["shipping_city"],
                shipping["shipping_state"],
                shipping["shipping_postal_code"],
                totals["subtotal"],
                totals["shipping_fee"],
                totals["tax_amount"],
                totals["total_amount"],
            ),
        )
        order_id = cur.lastrowid

        for row in cart_rows:
            updated = db.execute(
                "UPDATE product_variants SET stock = stock - ? WHERE id = ? AND stock >= ?",
                (row["quantity"], row["variant_id"], row["quantity"]),
            )
            if updated.rowcount != 1:
                raise OrderError(
                    f"Stock changed during checkout for {row['product_name']}. Please try again.",
                    409,
                )

            db.execute(
                """
                INSERT INTO order_items (
                    order_id, product_id, variant_id, product_name, product_image,
                    size, color, unit_price, quantity, line_total
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    order_id,
                    row["product_id"],
                    row["variant_id"],
                    row["product_name"],
                    row["image_url"],
                    row["size"],
                    row["color"],
                    row["price"],
                    row["quantity"],
                    row["price"] * row["quantity"],
                ),
            )

        if save_address:
            db.execute(
                """
                UPDATE users
                SET default_address_line1 = ?, default_address_line2 = ?,
                    default_city = ?, default_state = ?, default_postal_code = ?,
                    phone = CASE WHEN phone = '' THEN ? ELSE phone END,
                    updated_at = datetime('now')
                WHERE id = ?
                """,
                (
                    shipping["shipping_address_line1"],
                    shipping["shipping_address_line2"],
                    shipping["shipping_city"],
                    shipping["shipping_state"],
                    shipping["shipping_postal_code"],
                    shipping["shipping_phone"],
                    user_id,
                ),
            )

        db.execute("DELETE FROM cart_items WHERE user_id = ?", (user_id,))
        db.commit()
    except Exception:
        db.rollback()
        raise

    return get_user_order(user_id, order_number)  # type: ignore[return-value]


def list_user_orders(user_id: int) -> List[Dict[str, Any]]:
    """Return all orders placed by the authenticated user, newest first."""
    db = get_db()
    order_rows = db.execute(
        "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC, id DESC",
        (user_id,),
    ).fetchall()

    results = []
    for order_row in order_rows:
        item_rows = db.execute(
            "SELECT * FROM order_items WHERE order_id = ? ORDER BY id ASC",
            (order_row["id"],),
        ).fetchall()
        results.append(_serialize_order(order_row, item_rows))
    return results


def get_user_order(user_id: int, order_number: str) -> Optional[Dict[str, Any]]:
    """Return a single order belonging to the authenticated user."""
    db = get_db()
    order_row = db.execute(
        "SELECT * FROM orders WHERE user_id = ? AND order_number = ?",
        (user_id, order_number),
    ).fetchone()
    if not order_row:
        return None
    item_rows = db.execute(
        "SELECT * FROM order_items WHERE order_id = ? ORDER BY id ASC",
        (order_row["id"],),
    ).fetchall()
    return _serialize_order(order_row, item_rows)
