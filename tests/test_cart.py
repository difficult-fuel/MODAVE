def test_cart_stock_validation_and_guest_merge(client):
    # Find an out-of-stock variant and an in-stock variant
    tote = client.get("/api/products/structured-leather-tote").get_json()["product"]
    beige_oos = next(v for v in tote["variants"] if v["color"] == "Beige")
    noir_ok = next(v for v in tote["variants"] if v["color"] == "Noir")

    # Cannot add out-of-stock variant
    res_oos = client.post("/api/cart/items", json={"variant_id": beige_oos["id"], "quantity": 1})
    assert res_oos.status_code == 409

    # Add valid guest item (subtotal 1999 -> shipping 99)
    res_add = client.post("/api/cart/items", json={"variant_id": noir_ok["id"], "quantity": 1})
    assert res_add.status_code == 200
    cart = res_add.get_json()
    assert cart["item_count"] == 1
    assert cart["subtotal"] == 1999
    assert cart["shipping_fee"] == 99
    assert cart["total_amount"] == 2098

    # Exceeding stock rejected
    res_over = client.post(
        "/api/cart/items",
        json={"variant_id": noir_ok["id"], "quantity": noir_ok["stock"]},
    )
    assert res_over.status_code == 409

    # Update quantity to 2 -> free shipping unlocked (3998 >= 2000)
    item_id = cart["items"][0]["id"]
    res_patch = client.patch(f"/api/cart/items/{item_id}", json={"quantity": 2})
    assert res_patch.status_code == 200
    updated = res_patch.get_json()
    assert updated["shipping_fee"] == 0
    assert updated["total_amount"] == 3998

    # Guest cart merges cleanly upon user registration
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Kabir Nair",
            "email": "kabir@example.com",
            "password": "Password123",
        },
    )
    assert reg.status_code == 201
    merged_cart = reg.get_json()["cart"]
    assert merged_cart["item_count"] == 2
    assert merged_cart["total_amount"] == 3998

    # Remove item
    merged_item_id = merged_cart["items"][0]["id"]
    after_del = client.delete(f"/api/cart/items/{merged_item_id}").get_json()
    assert after_del["item_count"] == 0
