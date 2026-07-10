import pytest
from datetime import date, datetime
from uuid import UUID, uuid4
from fastapi.testclient import TestClient

from app.models.branch import Branch
from app.models.mechanic import Mechanic
from app.models.customer import Customer
from app.models.tractor import Tractor
from app.models.service_request import ServiceRequest
from app.models.job_card import JobCard
from app.models.job_card_part import JobCardPart
from app.models.job_card_timeline import JobCardTimeline
from app.models.job_card_attachment import JobCardAttachment

def create_seeded_entities(db_session):
    branch = Branch(name="Parner", taluka="Parner", district="Ahmednagar", latitude=19.0, longitude=74.0)
    db_session.add(branch)
    db_session.commit()
    db_session.refresh(branch)

    mech = Mechanic(
        employee_code="TEST_JC_MECH", name="Seema Patil", phone_number="7890",
        branch_id=branch.id, experience=4, current_status="Available",
        current_latitude=19.0, current_longitude=74.0,
        current_active_jobs=0, maximum_jobs_per_day=3, skills="General"
    )
    customer = Customer(
        name="Namdev Dere", phone="9090", village="Parner", taluka="Parner", district="Ahmednagar",
        latitude=19.0, longitude=74.0, preferred_service_location="Parner"
    )
    db_session.add_all([mech, customer])
    db_session.commit()
    db_session.refresh(mech)
    db_session.refresh(customer)

    tractor = Tractor(
        customer_id=customer.id, model="Mahindra 575", registration_number="MH12JC",
        engine_number="ENG12JC", chassis_number="CHA12JC", purchase_date=date.today(),
        warranty_status="Active", current_hours=100
    )
    db_session.add(tractor)
    db_session.commit()
    db_session.refresh(tractor)

    sr = ServiceRequest(
        customer_id=customer.id, tractor_id=tractor.id, complaint="PTO Problem",
        priority="High", preferred_date=date.today(), customer_latitude=19.0, customer_longitude=74.0,
        status="New"
    )
    db_session.add(sr)
    db_session.commit()
    db_session.refresh(sr)

    # In Phase 1, assignment generates the JobCard skeleton
    from app.services.assignment import AssignmentEngine
    job_card = AssignmentEngine.assign_mechanic_for_request(db_session, sr)
    return branch, mech, customer, tractor, sr, job_card

def test_job_card_initial_state_and_assigned_timeline(db_session):
    _, _, _, _, _, job_card = create_seeded_entities(db_session)

    assert job_card is not None
    assert job_card.status == "Assigned"
    assert job_card.job_card_number.startswith("JC-")
    
    # Check that event listener automatically created the Assigned timeline event
    timeline_events = db_session.query(JobCardTimeline).filter(JobCardTimeline.job_card_id == job_card.id).all()
    assert len(timeline_events) == 1
    assert timeline_events[0].event_name == "Assigned"
    assert "assigned" in timeline_events[0].notes.lower()

def test_allowed_status_transitions(client, db_session):
    _, _, _, _, _, job_card = create_seeded_entities(db_session)
    jc_id = str(job_card.id)

    # 1. Assigned -> Waiting For Parts (Disallowed)
    response = client.patch(f"/api/v1/jobcards/{jc_id}/status", json={"status": "Waiting For Parts"})
    assert response.status_code == 400
    assert "Invalid status transition" in response.json()["detail"]

    # 2. Assigned -> Completed (Disallowed)
    response = client.patch(f"/api/v1/jobcards/{jc_id}/status", json={"status": "Completed"})
    assert response.status_code == 400

    # 3. Assigned -> In Progress (Allowed)
    response = client.patch(f"/api/v1/jobcards/{jc_id}/status", json={"status": "In Progress"})
    assert response.status_code == 200
    assert response.json()["status"] == "In Progress"

    # Verify timeline contains accepted and inspection events
    timeline = client.get(f"/api/v1/jobcards/{jc_id}/timeline").json()
    event_names = [e["event_name"] for e in timeline]
    assert "Mechanic Accepted" in event_names
    assert "Inspection Started" in event_names

    # 4. In Progress -> Waiting For Parts (Allowed)
    response = client.patch(f"/api/v1/jobcards/{jc_id}/status", json={"status": "Waiting For Parts"})
    assert response.status_code == 200

    # 5. Waiting For Parts -> Completed (Disallowed - must go back to In Progress first)
    response = client.patch(f"/api/v1/jobcards/{jc_id}/status", json={"status": "Completed"})
    assert response.status_code == 400

    # 6. Waiting For Parts -> In Progress (Allowed)
    response = client.patch(f"/api/v1/jobcards/{jc_id}/status", json={"status": "In Progress"})
    assert response.status_code == 200

    # Verify timeline has Service Started
    timeline = client.get(f"/api/v1/jobcards/{jc_id}/timeline").json()
    assert "Service Started" in [e["event_name"] for e in timeline]

    # 7. In Progress -> Completed (Allowed)
    response = client.patch(f"/api/v1/jobcards/{jc_id}/status", json={"status": "Completed"})
    assert response.status_code == 200

    # 8. Completed -> Closed (Allowed with admin override since no invoice exists in this test)
    response = client.patch(f"/api/v1/jobcards/{jc_id}/status?admin_override=true", json={"status": "Closed"})
    assert response.status_code == 200

def test_inspection_submission(client, db_session):
    _, _, _, _, _, job_card = create_seeded_entities(db_session)
    jc_id = str(job_card.id)

    # Put job In Progress
    client.patch(f"/api/v1/jobcards/{jc_id}/status", json={"status": "In Progress"})

    # Submit inspection data
    inspection_data = {
        "observed_problem": "Hydraulic cylinder seals are completely worn out",
        "diagnosis": "Replace seals and flush hydraulic oil",
        "estimated_repair_time": 4,
        "service_type": "Workshop",
        "inspection_notes": "Needs urgent spare parts"
    }
    response = client.patch(f"/api/v1/jobcards/{jc_id}/inspection", json=inspection_data)
    assert response.status_code == 200
    res_json = response.json()
    assert res_json["observed_problem"] == inspection_data["observed_problem"]
    assert res_json["estimated_repair_time"] == 4

    # Verify timeline has Inspection Completed
    timeline = client.get(f"/api/v1/jobcards/{jc_id}/timeline").json()
    event_names = [e["event_name"] for e in timeline]
    assert "Inspection Completed" in event_names

def test_required_parts_crud_and_validation(client, db_session):
    _, _, _, _, _, job_card = create_seeded_entities(db_session)
    jc_id = str(job_card.id)

    # 1. Validate zero quantity is rejected
    invalid_part = {"item": "Hydraulic Oil 68", "quantity_required": 0, "remarks": "Low stock"}
    response = client.post(f"/api/v1/jobcards/{jc_id}/parts", json=invalid_part)
    assert response.status_code == 422 # Pydantic schema ge=1 validation fails or HTTPException

    # 2. Add valid part
    valid_part = {"item": "Oil Seals Kit", "quantity_required": 2, "remarks": "Mahindra genuine seals"}
    response = client.post(f"/api/v1/jobcards/{jc_id}/parts", json=valid_part)
    assert response.status_code == 201
    part_id = response.json()["id"]

    # 3. Retrieve parts list
    parts_list = client.get(f"/api/v1/jobcards/{jc_id}/parts").json()
    assert len(parts_list) == 1
    assert parts_list[0]["item"] == "Oil Seals Kit"
    assert parts_list[0]["quantity_required"] == 2

    # 4. Delete part
    del_response = client.delete(f"/api/v1/jobcards/{jc_id}/parts/{part_id}")
    assert del_response.status_code == 200

    # 5. Retrieve parts list again (should be empty)
    parts_list = client.get(f"/api/v1/jobcards/{jc_id}/parts").json()
    assert len(parts_list) == 0

def test_closed_jobs_read_only_and_override(client, db_session):
    _, _, _, _, _, job_card = create_seeded_entities(db_session)
    jc_id = str(job_card.id)

    # Transition to Closed (needs admin_override=true since no billing exists)
    client.patch(f"/api/v1/jobcards/{jc_id}/status", json={"status": "In Progress"})
    client.patch(f"/api/v1/jobcards/{jc_id}/status", json={"status": "Completed"})
    client.patch(f"/api/v1/jobcards/{jc_id}/status?admin_override=true", json={"status": "Closed"})

    # Try to modify closed job card (should fail)
    response = client.patch(f"/api/v1/jobcards/{jc_id}", json={"additional_complaint_notes": "Attempting edit"})
    assert response.status_code == 400
    assert "Closed job cards are read-only" in response.json()["detail"]

    # Try to add a part to closed job card (should fail)
    response = client.post(f"/api/v1/jobcards/{jc_id}/parts", json={"item": "O-Ring", "quantity_required": 1})
    assert response.status_code == 400

    # Perform edit with admin override parameter (should succeed)
    response = client.patch(f"/api/v1/jobcards/{jc_id}?admin_override=true", json={"additional_complaint_notes": "Admin override edit"})
    assert response.status_code == 200
    assert response.json()["additional_complaint_notes"] == "Admin override edit"

    # Add part with admin override (should succeed)
    response = client.post(f"/api/v1/jobcards/{jc_id}/parts?admin_override=true", json={"item": "O-Ring", "quantity_required": 1})
    assert response.status_code == 201
