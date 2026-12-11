def test_register_login_profile_password_logout(client):
    # Invalid registration attempts
    res = client.post(
        "/api/auth/register",
        json={"full_name": "A", "email": "bad-email", "password": "short"},
    )
    assert res.status_code == 400

    # Valid registration
    res = client.post(
        "/api/auth/register",
        json={
            "full_name": "Riya Kapoor",
            "email": "riya@example.com",
            "phone": "9820012345",
            "password": "Password123",
        },
    )
    assert res.status_code == 201
    data = res.get_json()
    assert data["user"]["email"] == "riya@example.com"
    assert "password_hash" not in data["user"]

    # Duplicate email blocked
    dup = client.post(
        "/api/auth/register",
        json={
            "full_name": "Riya Two",
            "email": "riya@example.com",
            "password": "Password123",
        },
    )
    assert dup.status_code == 409

    # Profile update with invalid PIN fails
    bad_pin = client.put(
        "/api/auth/profile",
        json={"full_name": "Riya Kapoor", "default_postal_code": "123"},
    )
    assert bad_pin.status_code == 400

    # Valid profile update
    good_prof = client.put(
        "/api/auth/profile",
        json={
            "full_name": "Riya Kapoor Sharma",
            "phone": "9820012345",
            "default_address_line1": "14 Marine Drive",
            "default_city": "Mumbai",
            "default_state": "Maharashtra",
            "default_postal_code": "400020",
        },
    )
    assert good_prof.status_code == 200
    assert good_prof.get_json()["user"]["default_city"] == "Mumbai"

    # Password change validation & success
    wrong_pw = client.put(
        "/api/auth/password",
        json={"current_password": "WrongPassword1", "new_password": "NewPassword1"},
    )
    assert wrong_pw.status_code == 401

    ok_pw = client.put(
        "/api/auth/password",
        json={"current_password": "Password123", "new_password": "NewPassword1"},
    )
    assert ok_pw.status_code == 200

    # Logout and re-login with new password
    assert client.post("/api/auth/logout").status_code == 200
    assert client.get("/api/auth/me").get_json()["user"] is None

    bad_login = client.post(
        "/api/auth/login",
        json={"email": "riya@example.com", "password": "Password123"},
    )
    assert bad_login.status_code == 401

    good_login = client.post(
        "/api/auth/login",
        json={"email": "riya@example.com", "password": "NewPassword1"},
    )
    assert good_login.status_code == 200
    assert good_login.get_json()["user"]["full_name"] == "Riya Kapoor Sharma"
