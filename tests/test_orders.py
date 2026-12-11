def test_checkout_atomic_stock_deduction_and_order_history(client):
    # Unauthenticated checkout blocked
    assert client.post("/api/orders", json={}).status_code == 401

    # Login using seeded demo account
    login = client.post(
        "/api/auth/login",
        json={"email": "demo@modave.in", "password": "Modave@2026"},
    )
    assert login.status_code == 200

    # Add Classic Crew Tee (stock 14)
    tee = client.get("/api/products/classic-crew-tee").get_json()["product"]
    variant = next(v for v in tee["variants"] if v["size"] == "M" and v["color"] == "Obsidian")
    initial_stock = variant["stock"]

    client.post("/api/cart/items", json={"variant_id": variant["id"], "quantity": 3})

    # Invalid PIN code rejected
    bad_order = client.post(
        "/api/orders",
        json={
            "shipping_name": "Aarav Mehta",
            "shipping_email": "demo@modave.in",
            "shipping_phone": "9876543210",
            "shipping_address_line1": "42 Linking Road",
            "shipping_city": "Mumbai",
            "shipping_state": "Maharashtra",
            "shipping_postal_code": "4000",
            "payment_method": "UPI",
        },
    )
    assert bad_order.status_code == 400

    # Valid order placement
    ok_order = client.post(
        "/api/orders",
        json={
            "shipping_name": "Aarav Mehta",
            "shipping_email": "demo@modave.in",
            "shipping_phone": "9876543210",
            "shipping_address_line1": "42 Linking Road, Bandra West",
            "shipping_city": "Mumbai",
            "shipping_state": "Maharashtra",
            "shipping_postal_code": "400050",
            "payment_method": "UPI",
        },
    )
    assert ok_order.status_code == 201
    order = ok_order.get_json()["order"]
    assert order["order_number"].startswith("MDV-")
    assert order["subtotal"] == 899 * 3
    assert order["shipping_fee"] == 0
    assert order["total_amount"] == 899 * 3
    assert order["payment_status"] == "Paid (Simulated)"

    # Cart cleared after order
    assert client.get("/api/cart").get_json()["item_count"] == 0

    # Variant stock atomically decremented
    updated_tee = client.get("/api/products/classic-crew-tee").get_json()["product"]
    updated_variant = next(v for v in updated_tee["variants"] if v["id"] == variant["id"])
    assert updated_variant["stock"] == initial_stock - 3

    # Order appears in customer order history
    history = client.get("/api/orders").get_json()["orders"]
    assert len(history) == 1
    assert history[0]["order_number"] == order["order_number"]
