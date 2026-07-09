import pytest
from datetime import date
from uuid import UUID, uuid4
from fastapi.testclient import TestClient

from app.models.branch import Branch
from app.models.mechanic import Mechanic
from app.models.customer import Customer
from app.models.tractor import Tractor
from app.models.service_request import ServiceRequest
from app.material_issue.models.spare_part import SparePart
from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.material_issue.models.material_issue_item import MaterialIssueItem

def create_seeded_entities(db_session):
    # Register branch, mechanic, customer, tractor, service request, and job card
    branch = Branch(name="Junnar Branch", taluka="Junnar", district="Pune", latitude=19.21, longitude=73.87)
    db_session.add(branch)
    db_session.commit()
    db_session.refresh(branch)

    mech = Mechanic(
        employee_code="SIM_MECH_P3", name="Simran Patil", phone_number="9876",
        branch_id=branch.id, experience=4, current_status="Available",
        current_latitude=19.21, current_longitude=73.87,
        current_active_jobs=0, maximum_jobs_per_day=3, skills="General"
    )
    customer = Customer(
        name="Namdev Dere", phone="9090", village="Junnar", taluka="Junnar", district="Pune",
        latitude=19.21, longitude=73.87, preferred_service_location="Junnar"
    )
    db_session.add_all([mech, customer])
    db_session.commit()
    db_session.refresh(mech)
    db_session.refresh(customer)

    tractor = Tractor(
        customer_id=customer.id, model="Mahindra 575", registration_number="MH12P3",
        engine_number="ENGP3", chassis_number="CHAP3", purchase_date=date.today(), warranty_status="Active", current_hours=100
    )
    db_session.add(tractor)
    db_session.commit()
    db_session.refresh(tractor)

    sr = ServiceRequest(
        customer_id=customer.id, tractor_id=tractor.id, complaint="Clutch Slip",
        priority="High", preferred_date=date.today(), customer_latitude=19.21, customer_longitude=73.87,
        status="New"
    )
    db_session.add(sr)
    db_session.commit()
    db_session.refresh(sr)

    # Assignment generates the JobCard skeleton
    from app.services.assignment import AssignmentEngine
    job_card = AssignmentEngine.assign_mechanic_for_request(db_session, sr)
    
    # Register 2 prototype spare parts for catalog testing
    part1 = SparePart(name="Engine Oil Filter", category="Filter", available_quantity=50.0, unit="Pcs", description="Mahindra genuine filter")
    part2 = SparePart(name="Fuel Filter", category="Filter", available_quantity=40.0, unit="Pcs", description="Fuel filter")
    db_session.add_all([part1, part2])
    db_session.commit()
    db_session.refresh(part1)
    db_session.refresh(part2)
    
    return branch, mech, customer, tractor, sr, job_card, part1, part2

def test_spare_parts_catalog_retrieval(client, db_session):
    _, _, _, _, _, _, part1, part2 = create_seeded_entities(db_session)

    # 1. Test GET multi spare parts
    response = client.get("/api/v1/service/spare-parts")
    assert response.status_code == 200
    parts = response.json()
    assert len(parts) >= 2
    part_names = [p["name"] for p in parts]
    assert "Engine Oil Filter" in part_names
    assert "Fuel Filter" in part_names

    # 2. Test GET single spare part by ID
    response = client.get(f"/api/v1/service/spare-parts/{part1.id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Engine Oil Filter"

    # 3. Test GET non-existent part
    response = client.get(f"/api/v1/service/spare-parts/{uuid4()}")
    assert response.status_code == 404

def test_material_issue_slip_crud_and_validation(client, db_session):
    branch, mech, _, _, _, job_card, part1, part2 = create_seeded_entities(db_session)
    jc_id = str(job_card.id)

    # 1. Create a Material Issue Slip
    slip_payload = {
        "job_card_id": jc_id,
        "mechanic_id": str(mech.id),
        "branch_id": str(branch.id)
    }
    response = client.post("/api/v1/material-slips", json=slip_payload)
    assert response.status_code == 201
    slip_data = response.json()
    assert slip_data["status"] == "Draft"
    assert slip_data["total_items"] == 0
    slip_id = slip_data["id"]

    # 2. Add an item to cart with invalid quantity <= 0 (Should fail)
    invalid_item = {
        "inventory_item_id": str(part1.id),
        "requested_quantity": 0.0,
        "remarks": "Misfit"
    }
    response = client.post(f"/api/v1/material-slips/{slip_id}/items", json=invalid_item)
    assert response.status_code == 422 # Pydantic schema validation error

    # 3. Add valid item to cart
    valid_item = {
        "inventory_item_id": str(part1.id),
        "requested_quantity": 2.0,
        "remarks": "Routine replacement"
    }
    response = client.post(f"/api/v1/material-slips/{slip_id}/items", json=valid_item)
    assert response.status_code == 201
    item_data = response.json()
    assert item_data["item_name"] == "Engine Oil Filter"
    assert item_data["requested_quantity"] == 2.0
    item_id = item_data["id"]

    # Retrieve slip to verify total items count
    response = client.get(f"/api/v1/material-slips/{slip_id}")
    assert response.json()["total_items"] == 1

    # 4. Duplicate item merging logic: add the same item again
    response = client.post(f"/api/v1/material-slips/{slip_id}/items", json={
        "inventory_item_id": str(part1.id),
        "requested_quantity": 3.0,
        "remarks": "Extra"
    })
    assert response.status_code == 201
    merged_data = response.json()
    # Unique database row is merged, quantity is updated to 2 + 3 = 5
    assert merged_data["requested_quantity"] == 5.0
    assert merged_data["id"] == item_id

    # Slip total items count remains 1 (since it's the same unique part line item)
    response = client.get(f"/api/v1/material-slips/{slip_id}")
    assert response.json()["total_items"] == 1

    # 5. Patch cart item quantity
    response = client.patch(f"/api/v1/material-slips/{slip_id}/items/{item_id}", json={
        "requested_quantity": 4.0
    })
    assert response.status_code == 200
    assert response.json()["requested_quantity"] == 4.0

    # 6. Delete item from cart
    response = client.delete(f"/api/v1/material-slips/{slip_id}/items/{item_id}")
    assert response.status_code == 200
    # Slip totals should go to 0
    response = client.get(f"/api/v1/material-slips/{slip_id}")
    assert response.json()["total_items"] == 0

def test_empty_slip_and_state_transition_locks(client, db_session):
    branch, mech, _, _, _, job_card, part1, _ = create_seeded_entities(db_session)
    jc_id = str(job_card.id)

    # 1. Create Slip
    slip_payload = {
        "job_card_id": jc_id,
        "mechanic_id": str(mech.id),
        "branch_id": str(branch.id)
    }
    slip_id = client.post("/api/v1/material-slips", json=slip_payload).json()["id"]

    # 2. Try to transition to 'Requested' without adding any parts (Should fail)
    response = client.patch(f"/api/v1/material-slips/{slip_id}", json={"status": "Requested"})
    assert response.status_code == 400
    assert "No spare parts are selected" in response.json()["detail"]

    # 3. Add part
    client.post(f"/api/v1/material-slips/{slip_id}/items", json={
        "inventory_item_id": str(part1.id),
        "requested_quantity": 1.0
    })

    # 4. Now transition to 'Requested' (Should succeed)
    response = client.patch(f"/api/v1/material-slips/{slip_id}", json={"status": "Requested"})
    assert response.status_code == 200
    assert response.json()["status"] == "Requested"

    # 5. Transition to 'Approved' -> 'Issued' (By Inventory Module)
    response = client.patch(f"/api/v1/material-slips/{slip_id}", json={"status": "Approved"})
    assert response.status_code == 200
    
    response = client.patch(f"/api/v1/material-slips/{slip_id}", json={"status": "Issued"})
    assert response.status_code == 200
    assert response.json()["status"] == "Issued"
    # Verifies issued_quantity matches requested_quantity
    assert response.json()["items"][0]["issued_quantity"] == 1.0

    # 6. Try to edit cart items while status is 'Issued' (Should be locked/fail)
    response = client.post(f"/api/v1/material-slips/{slip_id}/items", json={
        "inventory_item_id": str(part1.id),
        "requested_quantity": 2.0
    })
    assert response.status_code == 400
    assert "cannot be modified" in response.json()["detail"]

    # 7. Try to delete the slip while status is 'Issued' (Should fail)
    response = client.delete(f"/api/v1/material-slips/{slip_id}")
    assert response.status_code == 400
    assert "only be deleted while in 'Draft' status" in response.json()["detail"]
