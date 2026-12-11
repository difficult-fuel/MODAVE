from flask import Blueprint, jsonify, request, session
from backend.security import login_required
from backend.services.orders import (
    OrderError,
    get_user_order,
    list_user_orders,
    place_order,
)

orders_bp = Blueprint("orders", __name__, url_prefix="/api/orders")


@orders_bp.get("")
@login_required
def get_orders():
    orders = list_user_orders(session["user_id"])
    return jsonify({"orders": orders}), 200


@orders_bp.get("/<order_number>")
@login_required
def get_order(order_number: str):
    order = get_user_order(session["user_id"], order_number)
    if not order:
        return jsonify({"error": "Order not found."}), 404
    return jsonify({"order": order}), 200


@orders_bp.post("")
@login_required
def create_order():
    data = request.get_json(silent=True) or {}
    try:
        order = place_order(session["user_id"], data)
        return jsonify({"order": order}), 201
    except OrderError as err:
        return jsonify({"error": err.message}), err.status_code
