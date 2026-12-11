from flask import Blueprint, jsonify, request
from backend.services.cart import (
    CartError,
    add_to_cart,
    clear_cart,
    get_cart_summary,
    remove_cart_item,
    update_cart_item,
)

cart_bp = Blueprint("cart", __name__, url_prefix="/api/cart")


@cart_bp.get("")
def get_cart():
    return jsonify(get_cart_summary()), 200


@cart_bp.post("/items")
def add_item():
    data = request.get_json(silent=True) or {}
    variant_id = data.get("variant_id")
    product_id = data.get("product_id")
    size = data.get("size")
    color = data.get("color")
    quantity = data.get("quantity", 1)

    try:
        summary = add_to_cart(
            variant_id=variant_id,
            product_id=product_id,
            size=size,
            color=color,
            quantity=quantity,
        )
        return jsonify(summary), 200
    except CartError as err:
        return jsonify({"error": err.message}), err.status_code


@cart_bp.patch("/items/<int:item_id>")
def patch_item(item_id: int):
    data = request.get_json(silent=True) or {}
    quantity = data.get("quantity")
    try:
        summary = update_cart_item(item_id, quantity)
        return jsonify(summary), 200
    except CartError as err:
        return jsonify({"error": err.message}), err.status_code


@cart_bp.delete("/items/<int:item_id>")
def delete_item(item_id: int):
    try:
        summary = remove_cart_item(item_id)
        return jsonify(summary), 200
    except CartError as err:
        return jsonify({"error": err.message}), err.status_code


@cart_bp.delete("")
def empty_cart():
    return jsonify(clear_cart()), 200
