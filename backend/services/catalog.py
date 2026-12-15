import json
from typing import Any, Dict, List, Optional
from backend.db import get_db

VALID_CATEGORIES = ("Men", "Women", "Kids", "Accessories")
SIZE_ORDER = {
    "XS": 1,
    "S": 2,
    "M": 3,
    "L": 4,
    "XL": 5,
    "4-6Y": 6,
    "6-8Y": 7,
    "8-10Y": 8,
    "10-12Y": 9,
    "UK 4": 10,
    "UK 5": 11,
    "UK 6": 12,
    "UK 7": 13,
    "One Size": 14,
}


def _stock_status(total_stock: int) -> str:
    if total_stock <= 0:
        return "Out of Stock"
    if total_stock <= 10:
        return "Low Stock"
    return "In Stock"


def _parse_gallery(raw: Optional[str], fallback_url: str) -> List[str]:
    if raw:
        try:
            parsed = json.loads(raw)
            if isinstance(parsed, list) and parsed:
                return [str(u) for u in parsed if u]
        except (TypeError, ValueError):
            pass
    return [fallback_url]


def list_products(
    category: Optional[str] = None,
    query: Optional[str] = None,
    sort: str = "featured",
    in_stock_only: bool = False,
) -> List[Dict[str, Any]]:
    """Return filtered and sorted catalog products with aggregated stock and swatch metadata."""
    db = get_db()
    conditions = ["p.is_active = 1"]
    params: List[Any] = []

    if category and category != "All":
        if category not in VALID_CATEGORIES:
            return []
        conditions.append("p.category = ?")
        params.append(category)

    if query and query.strip():
        like = f"%{query.strip()}%"
        conditions.append(
            "(p.name LIKE ? OR p.short_description LIKE ? OR p.description LIKE ? "
            "OR p.category LIKE ? OR p.sku LIKE ?)"
        )
        params.extend([like, like, like, like, like])

    having_clause = "HAVING COALESCE(SUM(v.stock), 0) > 0" if in_stock_only else ""

    order_map = {
        "featured": "p.id ASC",
        "trending": "CASE WHEN p.badge = 'TRENDING' THEN 0 ELSE 1 END ASC, p.id DESC",
        "price_asc": "p.price ASC, p.id ASC",
        "price_desc": "p.price DESC, p.id ASC",
        "newest": "p.id DESC",
    }
    order_by = order_map.get(sort, "p.id ASC")

    sql = f"""
        SELECT
            p.id, p.slug, p.sku, p.name, p.category, p.price, p.original_price,
            p.short_description, p.image_url, p.gallery_images, p.badge,
            COALESCE(SUM(v.stock), 0) AS total_stock,
            COUNT(DISTINCT CASE WHEN v.stock > 0 THEN v.color END) AS available_colors
        FROM products p
        LEFT JOIN product_variants v ON v.product_id = p.id
        WHERE {' AND '.join(conditions)}
        GROUP BY p.id
        {having_clause}
        ORDER BY {order_by}
    """
    rows = db.execute(sql, params).fetchall()

    variant_rows = db.execute(
        "SELECT id, product_id, size, color, color_hex, stock FROM product_variants ORDER BY id ASC"
    ).fetchall()
    colors_by_product: Dict[int, List[Dict[str, str]]] = {}
    seen_colors_by_product: Dict[int, set] = {}
    variants_by_product: Dict[int, List[Dict[str, Any]]] = {}
    for vr in variant_rows:
        pid = vr["product_id"]
        seen = seen_colors_by_product.setdefault(pid, set())
        if vr["color"] not in seen:
            seen.add(vr["color"])
            colors_by_product.setdefault(pid, []).append(
                {"name": vr["color"], "hex": vr["color_hex"]}
            )
        variants_by_product.setdefault(pid, []).append(
            {
                "id": vr["id"],
                "size": vr["size"],
                "color": vr["color"],
                "color_hex": vr["color_hex"],
                "stock": vr["stock"],
            }
        )

    for pid, vlist in variants_by_product.items():
        vlist.sort(key=lambda v: (SIZE_ORDER.get(v["size"], 99), v["color"]))

    return [
        {
            "id": row["id"],
            "slug": row["slug"],
            "sku": row["sku"],
            "name": row["name"],
            "category": row["category"],
            "price": row["price"],
            "original_price": row["original_price"],
            "short_description": row["short_description"],
            "image_url": row["image_url"],
            "gallery_images": _parse_gallery(row["gallery_images"], row["image_url"]),
            "badge": row["badge"],
            "total_stock": row["total_stock"],
            "available_colors": row["available_colors"],
            "colors": colors_by_product.get(row["id"], []),
            "variants": variants_by_product.get(row["id"], []),
            "stock_status": _stock_status(row["total_stock"]),
        }
        for row in rows
    ]


def get_category_counts() -> Dict[str, int]:
    """Return active product counts per category plus total."""
    db = get_db()
    rows = db.execute(
        "SELECT category, COUNT(*) AS cnt FROM products WHERE is_active = 1 GROUP BY category"
    ).fetchall()
    counts = {cat: 0 for cat in VALID_CATEGORIES}
    total = 0
    for row in rows:
        counts[row["category"]] = row["cnt"]
        total += row["cnt"]
    return {"All": total, **counts}


def get_product_detail(identifier: str) -> Optional[Dict[str, Any]]:
    """Fetch a single active product by numeric ID or slug along with variant matrix."""
    db = get_db()
    if str(identifier).isdigit():
        product = db.execute(
            "SELECT * FROM products WHERE id = ? AND is_active = 1", (int(identifier),)
        ).fetchone()
    else:
        product = db.execute(
            "SELECT * FROM products WHERE slug = ? AND is_active = 1", (identifier,)
        ).fetchone()

    if not product:
        return None

    variants = db.execute(
        """
        SELECT id, size, color, color_hex, stock, sku_variant
        FROM product_variants
        WHERE product_id = ?
        """,
        (product["id"],),
    ).fetchall()

    variant_list = sorted(
        [
            {
                "id": v["id"],
                "size": v["size"],
                "color": v["color"],
                "color_hex": v["color_hex"],
                "stock": v["stock"],
                "sku_variant": v["sku_variant"],
            }
            for v in variants
        ],
        key=lambda v: (SIZE_ORDER.get(v["size"], 99), v["color"]),
    )

    seen_sizes: List[str] = []
    color_map: Dict[str, Dict[str, Any]] = {}
    total_stock = 0

    for v in variant_list:
        total_stock += v["stock"]
        if v["size"] not in seen_sizes:
            seen_sizes.append(v["size"])
        if v["color"] not in color_map:
            color_map[v["color"]] = {
                "name": v["color"],
                "hex": v["color_hex"],
                "has_stock": v["stock"] > 0,
            }
        elif v["stock"] > 0:
            color_map[v["color"]]["has_stock"] = True

    return {
        "id": product["id"],
        "slug": product["slug"],
        "sku": product["sku"],
        "name": product["name"],
        "category": product["category"],
        "price": product["price"],
        "original_price": product["original_price"],
        "short_description": product["short_description"],
        "description": product["description"],
        "fabric_care": product["fabric_care"],
        "fit_notes": product["fit_notes"],
        "image_url": product["image_url"],
        "gallery_images": _parse_gallery(product["gallery_images"], product["image_url"]),
        "badge": product["badge"],
        "total_stock": total_stock,
        "stock_status": _stock_status(total_stock),
        "sizes": seen_sizes,
        "colors": list(color_map.values()),
        "variants": variant_list,
    }
