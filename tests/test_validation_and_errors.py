import pytest
from fastapi import status


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "error_tester",
        "email": "error@tractoros.com",
        "password": "secretpassword",
    })
    resp = client.post("/api/v1/auth/login", data={"username": "error_tester", "password": "secretpassword"})
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_procurement_requires_at_least_one_item(client, auth_headers):
    payload = {"items": [], "notes": "No items"}
    resp = client.post("/api/v1/procurements/manual", json=payload, headers=auth_headers)
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_quantity_must_be_positive(client, auth_headers):
    payload = {
        "items": [
            {"item_name": "Brake Pad", "quantity_received": 0}
        ]
    }
    resp = client.post("/api/v1/procurements/manual", json=payload, headers=auth_headers)
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY

    payload_neg = {
        "items": [
            {"item_name": "Brake Pad", "quantity_received": -5}
        ]
    }
    resp = client.post("/api/v1/procurements/manual", json=payload_neg, headers=auth_headers)
    assert resp.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


def test_duplicate_item_name_rejected_on_standalone_create(client, auth_headers):
    """
    Attempting to create duplicate name via direct Item Master endpoint returns 409.
    """
    client.post("/api/v1/items", json={"name": "Duplicate-Item"}, headers=auth_headers)
    resp = client.post("/api/v1/items", json={"name": "Duplicate-Item"}, headers=auth_headers)
    assert resp.status_code == status.HTTP_409_CONFLICT
