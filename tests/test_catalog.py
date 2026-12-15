def test_catalog_categories_search_sort_and_variants(client):
    res = client.get("/api/products")
    assert res.status_code == 200
    payload = res.get_json()
    assert len(payload["products"]) == 42
    assert len(payload["products"][0]["variants"]) > 0
    assert set(payload["counts"].keys()) == {"All", "Men", "Women", "Kids", "Accessories"}

    # Category filter
    women = client.get("/api/products?category=Women").get_json()["products"]
    assert len(women) == 12
    assert all(p["category"] == "Women" for p in women)

    men = client.get("/api/products?category=Men").get_json()["products"]
    assert len(men) == 12

    # Trending sort surfaces TRENDING items first
    trending = client.get("/api/products?sort=trending").get_json()["products"]
    assert trending[0]["badge"] == "TRENDING"

    # Search
    linen = client.get("/api/products?q=Linen").get_json()["products"]
    assert any(p["slug"] == "linen-resort-shirt" for p in linen)

    # Sort low to high
    sorted_low = client.get("/api/products?sort=price_asc").get_json()["products"]
    prices = [p["price"] for p in sorted_low]
    assert prices == sorted(prices)

    # Detail, gallery images & variant availability (including explicit 0-stock Beige tote)
    tote = client.get("/api/products/structured-leather-tote").get_json()["product"]
    assert tote["sizes"] == ["One Size"]
    assert len(tote["gallery_images"]) >= 2
    beige_variant = next(v for v in tote["variants"] if v["color"] == "Beige")
    assert beige_variant["stock"] == 0

    # Missing product
    assert client.get("/api/products/non-existent-slug").status_code == 404
