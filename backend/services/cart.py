from typing import Any, Dict, Optional, Tuple
from flask import current_app, session
from backend.db import get_db
from backend.security import get_or_create_guest_session_id


class CartError(Exception):
    """Domain error raised for invalid cart operations."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _owner_filter(create_guest: bool = True) -> Tuple[str, Any, Optional[int], Optional[str]]:
    user_id = session.get("user_id")
    if user_id:
        return "c.user_id = ?", user_id, user_id, None
    sid = get_or_create_guest_session_id() if create_guest else session.get("guest_sid")
    return "c.session_id = ?", sid, None, sid


def calculate_totals(subtotal: int) -> Dict[str, int]:
    threshold = current_app.config.get("FREE_SHIPPING_THRESHOLD", 2000)
    standard_fee = current_app.config.get("STANDARD_SHIPPING_FEE", 99)
    if subtotal <= 0:
        return {
            "subtotal": 0,
            "shipping_fee": 0,
            "tax_amount": 0,
            "total_amount": 0,
            "free_shipping_threshold": threshold,
            "free_shipping_remaining": threshold,
        }
    shipping_fee = 0 if subtotal >= threshold else standard_fee
    # Prices are MRP-inclusive; extract included 5% apparel GST for invoice transparency
    tax_amount = round(subtotal * 5 / 105)
    return {
        "subtotal": subtotal,
        "shipping_fee": shipping_fee,
        "tax_amount": tax_amount,
        "total_amount": subtotal + shipping_fee,
        "free_shipping_threshold": threshold,
        "free_shipping_remaining": max(0, threshold - subtotal),
    }


def get_cart_summary() -> Dict[str, Any]:
    """Return current user or guest cart items with authoritative pricing and stock."""
    db = get_db()
    clause, owner_val, _uid, _sid = _owner_filter(create_guest=False)
    if owner_val is None:
        return {"items": [], "item_count": 0, **calculate_totals(0)}

    rows = db.execute(
        f"""
        SELECT
            c.id AS cart_item_id,
            c.quantity,
            v.id AS variant_id,
            v.size,
            v.color,
            v.color_hex,
            v.stock AS available_stock,
            v.sku_variant,
            p.id AS product_id,
            p.slug,
            p.name,
            p.category,
            p.price,
            p.image_url
        FROM cart_items c
        JOIN product_variants v ON v.id = c.variant_id
        JOIN products p ON p.id = v.product_id
        WHERE {clause} AND p.is_active = 1
        ORDER BY c.created_at DESC, c.id DESC
        """,
        (owner_val,),
    ).fetchall()

    items = []
    subtotal = 0
    item_count = 0

    for row in rows:
        line_total = row["price"] * row["quantity"]
        subtotal += line_total
        item_count += row["quantity"]
        items.append(
            {
                "id": row["cart_item_id"],
                "product_id": row["product_id"],
                "slug": row["slug"],
                "variant_id": row["variant_id"],
                "sku_variant": row["sku_variant"],
                "name": row["name"],
                "category": row["category"],
                "image_url": row["image_url"],
                "size": row["size"],
                "color": row["color"],
                "color_hex": row["color_hex"],
                "unit_price": row["price"],
                "quantity": row["quantity"],
                "line_total": line_total,
                "available_stock": row["available_stock"],
                "stock_ok": row["available_stock"] >= row["quantity"],
            }
        )

    return {
        "items": items,
        "item_count": item_count,
        **calculate_totals(subtotal),
    }


def _resolve_variant(
    variant_id: Optional[int], product_id: Optional[int], size: Optional[str], color: Optional[str]
):
    db = get_db()
    if variant_id is not None:
        return db.execute(
            """
            SELECT v.*, p.name AS product_name, p.is_active
            FROM product_variants v
            JOIN products p ON p.id = v.product_id
            WHERE v.id = ?
            """,
            (variant_id,),
        ).fetchone()
    if product_id is not None and size and color:
        return db.execute(
            """
            SELECT v.*, p.name AS product_name, p.is_active
            FROM product_variants v
            JOIN products p ON p.id = v.product_id
            WHERE v.product_id = ? AND v.size = ? AND v.color = ?
            """,
            (product_id, size, color),
        ).fetchone()
    return None


def add_to_cart(
    variant_id: Optional[int] = None,
    product_id: Optional[int] = None,
    size: Optional[str] = None,
    color: Optional[str] = None,
    quantity: int = 1,
) -> Dict[str, Any]:
    """Add a product variant to the active cart while enforcing stock limits."""
    if not isinstance(quantity, int) or quantity < 1 or quantity > 20:
        raise CartError("Quantity must be between 1 and 20.", 400)

    variant = _resolve_variant(variant_id, product_id, size, color)
    if not variant or not variant["is_active"]:
        raise CartError("Selected product variant was not found.", 404)

    if variant["stock"] <= 0:
        raise CartError(
            f"{variant['product_name']} ({variant['size']} / {variant['color']}) is currently out of stock.",
            409,
        )

    db = get_db()
    clause, owner_val, user_id, session_id = _owner_filter(create_guest=True)

    existing = db.execute(
        f"SELECT id, quantity FROM cart_items c WHERE {clause} AND c.variant_id = ?",
        (owner_val, variant["id"]),
    ).fetchone()

    new_qty = (existing["quantity"] if existing else 0) + quantity
    if new_qty > variant["stock"]:
        raise CartError(
            f"Only {variant['stock']} unit(s) available for {variant['product_name']} "
            f"({variant['size']} / {variant['color']}).",
            409,
        )

    if existing:
        db.execute(
            "UPDATE cart_items SET quantity = ?, updated_at = datetime('now') WHERE id = ?",
            (new_qty, existing["id"]),
        )
    else:
        db.execute(
            """
            INSERT INTO cart_items (user_id, session_id, variant_id, quantity)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, session_id, variant["id"], new_qty),
        )
    db.commit()
    return get_cart_summary()


def update_cart_item(cart_item_id: int, quantity: int) -> Dict[str, Any]:
    """Update quantity for an existing cart item, or remove it if quantity is 0."""
    if not isinstance(quantity, int) or quantity < 0 or quantity > 50:
        raise CartError("Quantity must be a non-negative integer.", 400)

    db = get_db()
    clause, owner_val, _uid, _sid = _owner_filter(create_guest=False)
    if owner_val is None:
        raise CartError("Cart item not found.", 404)

    row = db.execute(
        f"""
        SELECT c.id, v.stock, v.size, v.color, p.name AS product_name
        FROM cart_items c
        JOIN product_variants v ON v.id = c.variant_id
        JOIN products p ON p.id = v.product_id
        WHERE c.id = ? AND {clause}
        """,
        (cart_item_id, owner_val),
    ).fetchone()

    if not row:
        raise CartError("Cart item not found.", 404)

    if quantity == 0:
        db.execute("DELETE FROM cart_items WHERE id = ?", (cart_item_id,))
        db.commit()
        return get_cart_summary()

    if quantity > row["stock"]:
        raise CartError(
            f"Only {row['stock']} unit(s) available for {row['product_name']} "
            f"({row['size']} / {row['color']}).",
            409,
        )

    db.execute(
        "UPDATE cart_items SET quantity = ?, updated_at = datetime('now') WHERE id = ?",
        (quantity, cart_item_id),
    )
    db.commit()
    return get_cart_summary()


def remove_cart_item(cart_item_id: int) -> Dict[str, Any]:
    """Remove an item from the active cart."""
    db = get_db()
    clause, owner_val, _uid, _sid = _owner_filter(create_guest=False)
    if owner_val is None:
        raise CartError("Cart item not found.", 404)

    cur = db.execute(
        f"DELETE FROM cart_items WHERE id = ? AND {clause.replace('c.', '')}",
        (cart_item_id, owner_val),
    )
    if cur.rowcount == 0:
        raise CartError("Cart item not found.", 404)
    db.commit()
    return get_cart_summary()


def clear_cart() -> Dict[str, Any]:
    """Empty all items from the active cart."""
    db = get_db()
    clause, owner_val, _uid, _sid = _owner_filter(create_guest=False)
    if owner_val is not None:
        db.execute(f"DELETE FROM cart_items WHERE {clause.replace('c.', '')}", (owner_val,))
        db.commit()
    return get_cart_summary()


def merge_guest_data_to_user(user_id: int, guest_sid: Optional[str]) -> None:
    """Merge guest cart and wishlist items into the authenticated user's account."""
    if not guest_sid:
        return

    db = get_db()
    guest_cart = db.execute(
        """
        SELECT c.id, c.variant_id, c.quantity, v.stock
        FROM cart_items c
        JOIN product_variants v ON v.id = c.variant_id
        WHERE c.session_id = ?
        """,
        (guest_sid,),
    ).fetchall()

    for g_item in guest_cart:
        if g_item["stock"] <= 0:
            continue
        existing = db.execute(
            "SELECT id, quantity FROM cart_items WHERE user_id = ? AND variant_id = ?",
            (user_id, g_item["variant_id"]),
        ).fetchone()
        if existing:
            merged_qty = min(g_item["stock"], existing["quantity"] + g_item["quantity"])
            db.execute(
                "UPDATE cart_items SET quantity = ?, updated_at = datetime('now') WHERE id = ?",
                (merged_qty, existing["id"]),
            )
        else:
            capped_qty = min(g_item["stock"], g_item["quantity"])
            db.execute(
                "INSERT INTO cart_items (user_id, variant_id, quantity) VALUES (?, ?, ?)",
                (user_id, g_item["variant_id"], capped_qty),
            )

    db.execute("DELETE FROM cart_items WHERE session_id = ?", (guest_sid,))

    guest_wish = db.execute(
        "SELECT product_id FROM wishlist_items WHERE session_id = ?", (guest_sid,)
    ).fetchall()
    for w_item in guest_wish:
        db.execute(
            "INSERT OR IGNORE INTO wishlist_items (user_id, product_id) VALUES (?, ?)",
            (user_id, w_item["product_id"]),
        )
    db.execute("DELETE FROM wishlist_items WHERE session_id = ?", (guest_sid,))
    db.commit()
