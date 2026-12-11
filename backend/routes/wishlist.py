from flask import Blueprint, jsonify, request, session
from backend.db import get_db
from backend.security import get_or_create_guest_session_id

wishlist_bp = Blueprint("wishlist", __name__, url_prefix="/api/wishlist")


def _wishlist_payload():
    db = get_db()
    user_id = session.get("user_id")
    if user_id:
        clause, val = "w.user_id = ?", user_id
    else:
        sid = session.get("guest_sid")
        if not sid:
            return {"product_ids": [], "products": []}
        clause, val = "w.session_id = ?", sid

    rows = db.execute(
        f"""
        SELECT p.id, p.slug, p.name, p.category, p.price, p.image_url,
               COALESCE(SUM(v.stock), 0) AS total_stock
        FROM wishlist_items w
        JOIN products p ON p.id = w.product_id
        LEFT JOIN product_variants v ON v.product_id = p.id
        WHERE {clause} AND p.is_active = 1
        GROUP BY p.id
        ORDER BY w.created_at DESC
        """,
        (val,),
    ).fetchall()

    products = [
        {
            "id": r["id"],
            "slug": r["slug"],
            "name": r["name"],
            "category": r["category"],
            "price": r["price"],
            "image_url": r["image_url"],
            "total_stock": r["total_stock"],
        }
        for r in rows
    ]
    return {"product_ids": [p["id"] for p in products], "products": products}


@wishlist_bp.get("")
def get_wishlist():
    return jsonify(_wishlist_payload()), 200


@wishlist_bp.post("/toggle")
def toggle_wishlist():
    data = request.get_json(silent=True) or {}
    product_id = data.get("product_id")
    if not isinstance(product_id, int):
        return jsonify({"error": "Valid product_id is required."}), 400

    db = get_db()
    exists = db.execute(
        "SELECT id FROM products WHERE id = ? AND is_active = 1", (product_id,)
    ).fetchone()
    if not exists:
        return jsonify({"error": "Product not found."}), 404

    user_id = session.get("user_id")
    if user_id:
        existing = db.execute(
            "SELECT id FROM wishlist_items WHERE user_id = ? AND product_id = ?",
            (user_id, product_id),
        ).fetchone()
        if existing:
            db.execute("DELETE FROM wishlist_items WHERE id = ?", (existing["id"],))
            added = False
        else:
            db.execute(
                "INSERT INTO wishlist_items (user_id, product_id) VALUES (?, ?)",
                (user_id, product_id),
            )
            added = True
    else:
        sid = get_or_create_guest_session_id()
        existing = db.execute(
            "SELECT id FROM wishlist_items WHERE session_id = ? AND product_id = ?",
            (sid, product_id),
        ).fetchone()
        if existing:
            db.execute("DELETE FROM wishlist_items WHERE id = ?", (existing["id"],))
            added = False
        else:
            db.execute(
                "INSERT INTO wishlist_items (session_id, product_id) VALUES (?, ?)",
                (sid, product_id),
            )
            added = True

    db.commit()
    return jsonify({"added": added, **_wishlist_payload()}), 200
