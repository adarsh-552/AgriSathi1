from fastapi.testclient import TestClient


def test_rbac_qa_and_scheme_eligibility(client: TestClient):
    # Farmer registration
    farmer_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "sita.farmer@example.com",
            "password": "StrongPassword!123",
            "full_name": "Sita Devi",
            "role": "farmer",
        },
    )
    farmer_headers = {"Authorization": f"Bearer {farmer_res.json()['access_token']}"}

    # Expert registration
    expert_res = client.post(
        "/api/v1/auth/register",
        json={
            "email": "dr.rao@example.com",
            "password": "StrongPassword!123",
            "full_name": "Dr. Srinivas Rao",
            "role": "expert",
        },
    )
    expert_headers = {"Authorization": f"Bearer {expert_res.json()['access_token']}"}

    # Farmer cannot access admin stats
    forbidden_admin = client.get("/api/v1/admin/stats", headers=farmer_headers)
    assert forbidden_admin.status_code == 403

    # Farmer posts a question
    q_res = client.post(
        "/api/v1/questions",
        headers=farmer_headers,
        json={
            "category": "pest_control",
            "title": "Whitefly infestation on cotton leaves",
            "description": "Noticing curling and sticky residue on 35-day cotton crop.",
        },
    )
    assert q_res.status_code == 201
    q_id = q_res.json()["id"]

    # Farmer cannot post an official expert answer
    farmer_ans = client.post(
        f"/api/v1/questions/{q_id}/answers",
        headers=farmer_headers,
        json={"answer_text": "Unauthorized answer"},
    )
    assert farmer_ans.status_code == 403

    # Expert answers the question
    exp_ans = client.post(
        f"/api/v1/questions/{q_id}/answers",
        headers=expert_headers,
        json={
            "answer_text": "Install 8 yellow sticky traps per acre and spray Neem oil 1500 ppm."
        },
    )
    assert exp_ans.status_code == 200
    assert exp_ans.json()["status"] == "answered"

    # Scheme eligibility check
    elig = client.post(
        "/api/v1/schemes/eligibility-check",
        json={"state": "Telangana", "land_size_acres": "3.00", "farmer_category": "small"},
    )
    assert elig.status_code == 200
    assert any(item["eligible"] for item in elig.json())
