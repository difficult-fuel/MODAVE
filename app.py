import os
from flask import Flask, jsonify
from config import Config
from backend.db import close_db, init_db, seed_db
from backend.routes.auth import auth_bp
from backend.routes.cart import cart_bp
from backend.routes.orders import orders_bp
from backend.routes.pages import pages_bp
from backend.routes.products import products_bp
from backend.routes.wishlist import wishlist_bp


def create_app(config_class=Config) -> Flask:
    """Create and configure the MODAVÉ Flask application."""
    app = Flask(
        __name__,
        template_folder="templates",
        static_folder="static",
    )
    app.config.from_object(config_class)

    app.teardown_appcontext(close_db)

    app.register_blueprint(pages_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)
    app.register_blueprint(wishlist_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(orders_bp)

    @app.errorhandler(404)
    def not_found(_err):
        return jsonify({"error": "Requested resource was not found."}), 404

    @app.errorhandler(500)
    def internal_error(_err):
        return jsonify({"error": "An unexpected server error occurred."}), 500

    with app.app_context():
        init_db()
        seed_db()

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_ENV", "development") == "development"
    app.run(host="0.0.0.0", port=port, debug=debug)
