from fastapi.testclient import TestClient


def test_register_login_and_refresh_rotation(client: TestClient):
    # Register a farmer
    reg = client.post(
        "/api/v1/auth/register",
        json={
            "email": "ramesh.farmer@example.com",
            "password": "StrongPassword!123",
            "full_name": "Ramesh Reddy",
            "role": "farmer",
            "preferred_language": "te",
            "state": "Telangana",
            "district": "Warangal",
        },
    )
    assert reg.status_code == 201
    data = reg.json()
    assert data["user"]["role"] == "farmer"
    assert "access_token" in data
    first_cookie = reg.cookies.get("agrisathi_refresh_token")
    assert first_cookie is not None

    # Refresh token rotation issues new token and revokes old one
    ref = client.post("/api/v1/auth/refresh")
    assert ref.status_code == 200
    second_cookie = ref.cookies.get("agrisathi_refresh_token")
    assert second_cookie is not None
    assert second_cookie != first_cookie

    # Reuse of old rotated refresh token triggers family revocation
    reuse = client.post(
        "/api/v1/auth/refresh",
        cookies={"agrisathi_refresh_token": first_cookie},
    )
    assert reuse.status_code == 401

    # Subsequent refresh with second cookie is also revoked due to reuse detection
    blocked = client.post(
        "/api/v1/auth/refresh",
        cookies={"agrisathi_refresh_token": second_cookie},
    )
    assert blocked.status_code == 401


def test_public_admin_bootstrap_endpoints_removed(client: TestClient):
    # Public bootstrap status endpoint must not exist
    status_res = client.get("/api/v1/auth/bootstrap-status")
    assert status_res.status_code == 404

    # Public admin creation endpoint must not exist
    boot_res = client.post(
        "/api/v1/auth/bootstrap-admin",
        json={
            "email": "admin@agrisathi.in",
            "password": "AdminSecurePassword!2026",
            "full_name": "Root Admin",
        },
    )
    assert boot_res.status_code == 404