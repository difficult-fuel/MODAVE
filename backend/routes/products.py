from flask import Blueprint, jsonify, request
from backend.services.catalog import (
    get_category_counts,
    get_product_detail,
    list_products,
)

products_bp = Blueprint("products", __name__, url_prefix="/api/products")


@products_bp.get("")
def get_products():
    category = request.args.get("category", "All")
    query = request.args.get("q", "")
    sort = request.args.get("sort", "featured")
    in_stock_only = request.args.get("in_stock", "").lower() in ("1", "true", "yes")

    products = list_products(
        category=category,
        query=query,
        sort=sort,
        in_stock_only=in_stock_only,
    )
    counts = get_category_counts()
    return jsonify({"products": products, "counts": counts}), 200


@products_bp.get("/<identifier>")
def get_product(identifier: str):
    product = get_product_detail(identifier)
    if not product:
        return jsonify({"error": "Product not found."}), 404
    return jsonify({"product": product}), 200
