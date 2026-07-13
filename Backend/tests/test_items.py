import pytest
from fastapi import status


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "item_tester",
        "email": "item@tractoros.com",
        "password": "secretpassword",
    })
    resp = client.post("/api/v1/auth/login", data={"username": "item_tester", "password": "secretpassword"})
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_immediate_item_creation(client, auth_headers):
    """
    The procurement executive can create a new Item Master entry immediately.
    Only confirmed name field is submitted.
    No admin approval required.
    """
    payload = {
        "name": "Hydraulic Pump 45L",
    }
    resp = client.post("/api/v1/items", json=payload, headers=auth_headers)
    assert resp.status_code == status.HTTP_201_CREATED, resp.text
    data = resp.json()
    assert data["name"] == "Hydraulic Pump 45L"
    item_id = data["id"]

    resp = client.get("/api/v1/items?query=Hydraulic", headers=auth_headers)
    assert resp.status_code == status.HTTP_200_OK
    assert len(resp.json()) == 1
    assert resp.json()[0]["id"] == item_id
