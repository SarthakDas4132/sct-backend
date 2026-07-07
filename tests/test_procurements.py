import pytest
from fastapi import status


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "procurement_exec2",
        "email": "exec2@tractoros.com",
        "password": "secretpassword",
    })
    resp = client.post("/api/v1/auth/login", data={"username": "procurement_exec2", "password": "secretpassword"})
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_procurement_manual_workflow(client, auth_headers):
    """
    E2E Goods Arrival manual workflow test:
    1. Create an existing item in Item Master.
    2. Submit manual procurement with:
       - 1 existing item ("Fuel Injector Nozzle")
       - 1 new inline item ("Heavy Duty Oil Filter")
    3. Verify that the procurement is recorded atomically.
    4. Verify that new item is created in Item Master.
    """
    # Create existing item in Item Master
    item_resp = client.post(
        "/api/v1/items",
        json={"name": "Fuel Injector Nozzle"},
        headers=auth_headers,
    )
    assert item_resp.status_code == status.HTTP_201_CREATED

    # Record manual procurement
    payload = {
        "notes": "Manual goods arrival delivery at gate 2",
        "items": [
            {
                "item_name": "Fuel Injector Nozzle",
                "quantity_received": 50,
            },
            {
                "item_name": "Heavy Duty Oil Filter",
                "quantity_received": 100,
            },
        ],
    }

    resp = client.post("/api/v1/procurements/manual", json=payload, headers=auth_headers)
    assert resp.status_code == status.HTTP_201_CREATED, resp.text
    data = resp.json()
    assert data["notes"] == "Manual goods arrival delivery at gate 2"
    assert len(data["items"]) == 2

    # Check that OIL-FLT-100 was automatically created in Item Master
    item_search = client.get("/api/v1/items?query=Heavy Duty Oil Filter", headers=auth_headers)
    assert item_search.status_code == status.HTTP_200_OK
    assert len(item_search.json()) == 1
    assert item_search.json()[0]["name"] == "Heavy Duty Oil Filter"

    # Verify quantities retrieved
    procurement_id = data["id"]
    get_resp = client.get(f"/api/v1/procurements/{procurement_id}", headers=auth_headers)
    assert get_resp.status_code == status.HTTP_200_OK
    items = get_resp.json()["items"]
    qty_by_name = {i["item_master"]["name"]: i["quantity_received"] for i in items}
    assert qty_by_name["Fuel Injector Nozzle"] == 50
    assert qty_by_name["Heavy Duty Oil Filter"] == 100


def test_procurement_no_duplicate_merging_and_sequential_line_numbers(client, auth_headers):
    """
    Module 1 must NOT merge duplicate items in one procurement.
    If the same item is entered multiple times, it must create multiple ProcurementItem rows,
    each with a sequential line_number starting at 1.
    """
    payload = {
        "notes": "Testing duplicate lines",
        "items": [
            {"item_name": "Brake Pad", "quantity_received": 20},
            {"item_name": "Engine Oil", "quantity_received": 15},
            {"item_name": "Brake Pad", "quantity_received": 5},
        ]
    }
    resp = client.post("/api/v1/procurements/manual", json=payload, headers=auth_headers)
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    items = data["items"]

    # Verify we got exactly 3 separate items (no merging)
    assert len(items) == 3

    # Check line numbers and quantities sequentially
    assert items[0]["item_master"]["name"] == "Brake Pad"
    assert items[0]["quantity_received"] == 20
    assert items[0]["line_number"] == 1

    assert items[1]["item_master"]["name"] == "Engine Oil"
    assert items[1]["quantity_received"] == 15
    assert items[1]["line_number"] == 2

    assert items[2]["item_master"]["name"] == "Brake Pad"
    assert items[2]["quantity_received"] == 5
    assert items[2]["line_number"] == 3


def test_procurement_supports_quantity_alias(client, auth_headers):
    """
    Verify that manual procurement endpoints accept 'quantity' as an alias
    for 'quantity_received' (e.g. from Postman collection payload).
    """
    payload = {
        "notes": "Testing quantity alias",
        "items": [
            {"item_name": "Brake Pad", "quantity": 10},
            {"item_name": "Engine Oil", "quantity": 30},
        ]
    }
    resp = client.post("/api/v1/procurements/manual", json=payload, headers=auth_headers)
    assert resp.status_code == status.HTTP_201_CREATED
    data = resp.json()
    items = data["items"]
    assert len(items) == 2
    assert items[0]["quantity_received"] == 10
    assert items[1]["quantity_received"] == 30


def test_procurement_ocr_confirm_direct_response(client, auth_headers):
    # This represents the direct response format of /ocr/extract
    payload = {
        "raw_text": "dummy text",
        "items": [
            {
                "item_name": "005556889R1 - WHEEL STEERING",
                "quantity_received": 1,
                "price": 679.29
            }
        ],
        "confidence_note": "complete",
        "page_count": 1
    }
    resp = client.post("/api/v1/procurements/ocr/confirm", json=payload, headers=auth_headers)
    assert resp.status_code == status.HTTP_201_CREATED, resp.text
    data = resp.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["item_master"]["name"] == "005556889R1 - WHEEL STEERING"
    assert data["items"][0]["quantity_received"] == 1


def test_procurement_ocr_confirm(client, auth_headers):
    payload = {
        "notes": "Confirmed OCR results",
        "items": [
            {
                "item_name": "005556889R1 - WHEEL STEERING",
                "quantity_received": 1,
                "price": 679.29
            }
        ]
    }
    resp = client.post("/api/v1/procurements/ocr/confirm", json=payload, headers=auth_headers)
    assert resp.status_code == status.HTTP_201_CREATED, resp.text
    data = resp.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["item_master"]["name"] == "005556889R1 - WHEEL STEERING"
    assert data["items"][0]["quantity_received"] == 1


def test_procurement_ocr_confirm_from_cache(client, db_session, auth_headers):
    from app.api.v1.endpoints.procurements import last_extracted_ocr
    from app.schemas.ocr import OCRExtractedItem
    from app.models.user import User

    user = db_session.query(User).filter(User.username == "procurement_exec2").first()

    last_extracted_ocr[user.id] = [
        OCRExtractedItem(item_name="005557796R3 - RADIATOR COWL FOR RECOVERY BO", quantity_received=2)
    ]

    resp = client.post("/api/v1/procurements/ocr/confirm", json={"notes": "from cache"}, headers=auth_headers)
    assert resp.status_code == status.HTTP_201_CREATED, resp.text
    data = resp.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["item_master"]["name"] == "005557796R3 - RADIATOR COWL FOR RECOVERY BO"
    assert data["items"][0]["quantity_received"] == 2
