from flask import Blueprint, jsonify, render_template

pages_bp = Blueprint("pages", __name__)


@pages_bp.get("/")
def home():
    return render_template("index.html")


@pages_bp.get("/product/<identifier>")
def product_page(identifier: str):
    """Serve the application shell for direct product deep-links."""
    return render_template("index.html")


@pages_bp.get("/health")
def health():
    return jsonify({"status": "ok", "service": "modave-ecommerce"}), 200
