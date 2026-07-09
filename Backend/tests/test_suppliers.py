import pytest
from fastapi import status


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "supplier_tester",
        "email": "supplier@tractoros.com",
        "password": "secretpassword",
    })
    resp = client.post("/api/v1/auth/login", data={"username": "supplier_tester", "password": "secretpassword"})
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_create_and_list_suppliers(client, auth_headers):
    payload = {
        "code": "SUP-001",
        "name": "Mahindra Parts India Ltd",
        "contact_person": "Rajesh Kumar",
        "phone": "+91-9876543210",
        "email": "sales@mahindraparts.com",
    }
    resp = client.post("/api/v1/suppliers", json=payload, headers=auth_headers)
    assert resp.status_code == status.HTTP_201_CREATED, resp.text
    data = resp.json()
    assert data["code"] == "SUP-001"
    supplier_id = data["id"]

    resp = client.get("/api/v1/suppliers", headers=auth_headers)
    assert resp.status_code == status.HTTP_200_OK
    assert len(resp.json()) == 1

    resp = client.get(f"/api/v1/suppliers/{supplier_id}", headers=auth_headers)
    assert resp.status_code == status.HTTP_200_OK
    assert resp.json()["name"] == "Mahindra Parts India Ltd"
