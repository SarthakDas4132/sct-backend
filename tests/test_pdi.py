import pytest
from fastapi import status
from app.models.procurement import ProcurementItem
from app.models.barcode import Barcode


@pytest.fixture
def auth_headers(client):
    client.post("/api/v1/auth/register", json={
        "username": "pdi_tester",
        "email": "pdi_tester@tractoros.com",
        "password": "secretpassword",
    })
    resp = client.post("/api/v1/auth/login", data={"username": "pdi_tester", "password": "secretpassword"})
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def test_pdi_full_verification_flow(client, db_session, auth_headers):
    # 1. Create a procurement with 2 items
    # Item A: Brake Pad (quantity = 3)
    # Item B: Engine Oil (quantity = 2)
    payload = {
        "notes": "PDI verification test delivery",
        "items": [
            {"item_name": "Brake Pad", "quantity_received": 3},
            {"item_name": "Engine Oil", "quantity_received": 2},
        ]
    }
    create_resp = client.post("/api/v1/procurements/manual", json=payload, headers=auth_headers)
    assert create_resp.status_code == status.HTTP_201_CREATED
    proc_data = create_resp.json()
    procurement_id = proc_data["id"]

    # The default status should be "PDI_IN_PROGRESS"
    assert proc_data["status"] == "PDI_IN_PROGRESS"

    # Manually generate barcodes to simulate Module 2
    items = db_session.query(ProcurementItem).filter(ProcurementItem.procurement_id == procurement_id).all()
    for item in items:
        for unit_idx in range(1, item.quantity_received + 1):
            barcode = Barcode(
                barcode=f"{procurement_id}-{item.id}-{unit_idx}",
                procurement_item_id=item.id,
                status="Pending"
            )
            db_session.add(barcode)
    db_session.commit()

    # 2. Get verification details and check generated barcodes
    get_resp = client.get(f"/api/v1/pdi/{procurement_id}", headers=auth_headers)
    assert get_resp.status_code == status.HTTP_200_OK
    data = get_resp.json()

    assert data["id"] == procurement_id
    assert data["status"] == "PDI_IN_PROGRESS"
    assert len(data["items"]) == 2

    # Verify progress values
    progress = data["progress"]
    assert progress["expected"] == 5
    assert progress["verified"] == 0
    assert progress["pending"] == 5

    # Check barcodes for Brake Pad (first item) and Engine Oil (second item)
    items_by_name = {item["item_master"]["name"]: item for item in data["items"]}
    brake_pad_item = items_by_name["Brake Pad"]
    engine_oil_item = items_by_name["Engine Oil"]

    bp_line_id = brake_pad_item["id"]
    eo_line_id = engine_oil_item["id"]

    expected_bp_barcodes = [f"{procurement_id}-{bp_line_id}-1", f"{procurement_id}-{bp_line_id}-2", f"{procurement_id}-{bp_line_id}-3"]
    expected_eo_barcodes = [f"{procurement_id}-{eo_line_id}-1", f"{procurement_id}-{eo_line_id}-2"]

    actual_bp_barcodes = [b["barcode"] for b in brake_pad_item["barcodes"]]
    actual_eo_barcodes = [b["barcode"] for b in engine_oil_item["barcodes"]]

    assert set(expected_bp_barcodes) == set(actual_bp_barcodes)
    assert set(expected_eo_barcodes) == set(actual_eo_barcodes)

    # All barcodes should start as "Pending"
    for b in brake_pad_item["barcodes"] + engine_oil_item["barcodes"]:
        assert b["status"] == "Pending"

    # 3. Get verification summary
    summary_resp = client.get(f"/api/v1/pdi/{procurement_id}/summary", headers=auth_headers)
    assert summary_resp.status_code == status.HTTP_200_OK
    summary_data = summary_resp.json()
    assert summary_data["expected"] == 5
    assert summary_data["verified"] == 0
    assert summary_data["pending"] == 5

    # 4. Scan the first Brake Pad barcode
    bp_barcode_to_scan = expected_bp_barcodes[0]
    scan_resp = client.post("/api/v1/pdi/scan", json={"barcode": bp_barcode_to_scan}, headers=auth_headers)
    assert scan_resp.status_code == status.HTTP_200_OK
    assert scan_resp.json()["message"] == "Verified Successfully"

    # 5. Check progress and summary updates
    summary_resp = client.get(f"/api/v1/pdi/{procurement_id}/summary", headers=auth_headers)
    assert summary_resp.json()["verified"] == 1
    assert summary_resp.json()["pending"] == 4

    # Procurement status should still be "PDI_IN_PROGRESS"
    get_resp = client.get(f"/api/v1/pdi/{procurement_id}", headers=auth_headers)
    assert get_resp.json()["status"] == "PDI_IN_PROGRESS"

    # 6. Test duplicate scan - scanning same barcode again
    dup_resp = client.post("/api/v1/pdi/scan", json={"barcode": bp_barcode_to_scan}, headers=auth_headers)
    assert dup_resp.status_code == status.HTTP_409_CONFLICT
    assert dup_resp.json()["detail"] == "Already Verified"

    # 7. Test invalid scan
    invalid_resp = client.post("/api/v1/pdi/scan", json={"barcode": "NON-EXISTENT-BARCODE"}, headers=auth_headers)
    assert invalid_resp.status_code == status.HTTP_404_NOT_FOUND
    assert invalid_resp.json()["detail"] == "Barcode Not Found"

    # 8. Scan the remaining barcodes
    for barcode in expected_bp_barcodes[1:] + expected_eo_barcodes:
        scan_resp = client.post("/api/v1/pdi/scan", json={"barcode": barcode}, headers=auth_headers)
        assert scan_resp.status_code == status.HTTP_200_OK

    # 9. Verify procurement status has changed to "READY_FOR_INVENTORY"
    get_resp = client.get(f"/api/v1/pdi/{procurement_id}", headers=auth_headers)
    assert get_resp.json()["status"] == "READY_FOR_INVENTORY"

    summary_resp = client.get(f"/api/v1/pdi/{procurement_id}/summary", headers=auth_headers)
    summary_data = summary_resp.json()
    assert summary_data["expected"] == 5
    assert summary_data["verified"] == 5
    assert summary_data["pending"] == 0


def test_pdi_exception_flow(client, db_session, auth_headers):
    # Create procurement
    payload = {
        "notes": "PDI verification test exception",
        "items": [
            {"item_name": "Brake Pad", "quantity_received": 2},
            {"item_name": "Engine Oil", "quantity_received": 1},
        ]
    }
    create_resp = client.post("/api/v1/procurements/manual", json=payload, headers=auth_headers)
    assert create_resp.status_code == status.HTTP_201_CREATED
    procurement_id = create_resp.json()["id"]

    # Manually generate barcodes to simulate Module 2
    items = db_session.query(ProcurementItem).filter(ProcurementItem.procurement_id == procurement_id).all()
    barcodes_list = []
    for item in items:
        for unit_idx in range(1, item.quantity_received + 1):
            barcode = Barcode(
                barcode=f"{procurement_id}-{item.id}-{unit_idx}",
                procurement_item_id=item.id,
                status="Pending"
            )
            db_session.add(barcode)
            barcodes_list.append(barcode.barcode)
    db_session.commit()

    # Scan 1 barcode as Verified
    scan1 = client.post("/api/v1/pdi/scan", json={"barcode": barcodes_list[0], "status": "Verified"}, headers=auth_headers)
    assert scan1.status_code == status.HTTP_200_OK
    assert scan1.json()["message"] == "Verified Successfully"

    # Scan 2 barcode as Missing
    scan2 = client.post("/api/v1/pdi/scan", json={"barcode": barcodes_list[1], "status": "Missing"}, headers=auth_headers)
    assert scan2.status_code == status.HTTP_200_OK
    assert scan2.json()["message"] == "Scanned as Missing"

    # Verify status is still PDI_IN_PROGRESS since there is still 1 pending barcode
    get_resp = client.get(f"/api/v1/pdi/{procurement_id}", headers=auth_headers)
    assert get_resp.json()["status"] == "PDI_IN_PROGRESS"

    # Scan 3 barcode as Damaged
    scan3 = client.post("/api/v1/pdi/scan", json={"barcode": barcodes_list[2], "status": "Damaged"}, headers=auth_headers)
    assert scan3.status_code == status.HTTP_200_OK
    assert scan3.json()["message"] == "Scanned as Damaged"

    # Verify status is now "Exception" since pending == 0 and we have missing/damaged
    get_resp = client.get(f"/api/v1/pdi/{procurement_id}", headers=auth_headers)
    assert get_resp.json()["status"] == "Exception"

    # Verify progress / summary shows missing and damaged items are not verified, nor pending
    summary_resp = client.get(f"/api/v1/pdi/{procurement_id}/summary", headers=auth_headers)
    summary_data = summary_resp.json()
    assert summary_data["expected"] == 3
    assert summary_data["verified"] == 1
    assert summary_data["pending"] == 0

    # Verify trying to scan already marked missing/damaged barcode raises 409 conflict
    dup_resp = client.post("/api/v1/pdi/scan", json={"barcode": barcodes_list[1], "status": "Verified"}, headers=auth_headers)
    assert dup_resp.status_code == status.HTTP_409_CONFLICT
    assert dup_resp.json()["detail"] == "Already Missing"
