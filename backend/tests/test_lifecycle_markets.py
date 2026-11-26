from datetime import date, timedelta
from fastapi.testclient import TestClient


def _auth_headers(client: TestClient, email: str, role: str = "farmer") -> dict[str, str]:
    res = client.post(
        "/api/v1/auth/register",
        json={
            "email": email,
            "password": "StrongPassword!123",
            "full_name": "Test User",
            "role": role,
        },
    )
    token = res.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_crop_enrollment_and_task_completion(client: TestClient):
    headers = _auth_headers(client, "crop.farmer@example.com", "farmer")

    crops_res = client.get("/api/v1/crops")
    assert crops_res.status_code == 200
    crops = crops_res.json()
    assert len(crops) >= 1
    first_crop = crops[0]
    template = first_crop["templates"][0]

    sowing = (date.today() - timedelta(days=20)).isoformat()
    enroll = client.post(
        "/api/v1/lifecycle/crops",
        headers=headers,
        json={
            "crop_id": first_crop["id"],
            "template_id": template["id"],
            "plot_name": "East Canal Plot",
            "area_acres": "3.50",
            "sowing_date": sowing,
        },
    )
    assert enroll.status_code == 201
    fc = enroll.json()
    assert fc["total_tasks"] >= 2
    first_task = fc["tasks"][0]

    complete = client.patch(
        f"/api/v1/lifecycle/tasks/{first_task['id']}",
        headers=headers,
        json={"status": "completed", "farmer_notes": "Applied on schedule"},
    )
    assert complete.status_code == 200
    assert complete.json()["status"] == "completed"

    dash = client.get("/api/v1/lifecycle/dashboard", headers=headers)
    assert dash.status_code == 200
    assert len(dash.json()["active_crops"]) == 1


def test_markets_prices_and_price_alerts(client: TestClient):
    headers = _auth_headers(client, "market.farmer@example.com", "farmer")

    comms = client.get("/api/v1/markets/commodities").json()
    assert len(comms) >= 1
    comm_id = comms[0]["id"]

    prices = client.get(f"/api/v1/markets/prices?commodity_id={comm_id}")
    assert prices.status_code == 200
    assert prices.json()[0]["is_demo_data"] is True

    alert = client.post(
        "/api/v1/markets/alerts",
        headers=headers,
        json={"commodity_id": comm_id, "target_price": "1500.00", "condition": "above"},
    )
    assert alert.status_code == 201
    assert alert.json()["last_triggered_at"] is not None
