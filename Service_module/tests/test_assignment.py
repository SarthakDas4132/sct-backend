import pytest
from datetime import date, datetime
from uuid import UUID
from app.models.branch import Branch
from app.models.mechanic import Mechanic
from app.models.customer import Customer
from app.models.tractor import Tractor
from app.models.service_request import ServiceRequest
from app.models.job_card import JobCard
from app.models.notification import Notification
from app.services.assignment import AssignmentEngine
from app.utils.distance import calculate_haversine_distance

def test_distance_calculation():
    # Narayangaon to Junnar Branch distance
    # Junnar Branch: Lat 19.2104, Lon 73.8767
    # Narayangaon: Lat 19.1158, Lon 73.9719
    dist = calculate_haversine_distance(19.2104, 73.8767, 19.1158, 73.9719)
    assert dist > 10.0
    assert dist < 15.0 # Actual is approx 14.5 km

def test_assignment_scoring_and_filtering(db_session):
    # 1. Create 2 branches: Branch A and Branch B
    branch_a = Branch(name="Branch A", taluka="Tal A", district="Dist A", latitude=10.0, longitude=10.0)
    branch_b = Branch(name="Branch B", taluka="Tal B", district="Dist B", latitude=20.0, longitude=20.0)
    db_session.add_all([branch_a, branch_b])
    db_session.commit()

    # 2. Create 3 mechanics at Branch A
    # Mech 1: Available, 5km away, 0 active jobs (Score: 5*1.0 + 0*5.0 = 5.0)
    mech_1 = Mechanic(
        employee_code="M1", name="Mech One", phone_number="123",
        branch_id=branch_a.id, experience=5, current_status="Available",
        current_latitude=10.045, current_longitude=10.0, # Approx 5 km north (0.045 deg lat ~5km)
        current_active_jobs=0, maximum_jobs_per_day=3, skills="General"
    )
    # Mech 2: Available, 1.1km away, 2 active jobs (Score: 1.1*1.0 + 2*5.0 = 11.1)
    mech_2 = Mechanic(
        employee_code="M2", name="Mech Two", phone_number="456",
        branch_id=branch_a.id, experience=3, current_status="Available",
        current_latitude=10.01, current_longitude=10.0, # Approx 1.1 km north
        current_active_jobs=2, maximum_jobs_per_day=3, skills="General"
    )
    # Mech 3: On Leave, 1.1km away, 0 active jobs (Should be filtered out)
    mech_3 = Mechanic(
        employee_code="M3", name="Mech Three", phone_number="789",
        branch_id=branch_a.id, experience=2, current_status="Leave",
        current_latitude=10.01, current_longitude=10.0,
        current_active_jobs=0, maximum_jobs_per_day=3, skills="General"
    )
    
    db_session.add_all([mech_1, mech_2, mech_3])
    db_session.commit()

    # 3. Create customer and tractor
    customer = Customer(
        name="Cust A", phone="555", village="Vil A", taluka="Tal A", district="Dist A",
        latitude=10.0, longitude=10.0, preferred_service_location="Branch A"
    )
    db_session.add(customer)
    db_session.commit()

    tractor = Tractor(
        customer_id=customer.id, model="Tractor 1", registration_number="MH01",
        engine_number="ENG1", chassis_number="CHA1", purchase_date=date.today(),
        warranty_status="Active", current_hours=100
    )
    db_session.add(tractor)
    db_session.commit()

    # 4. Create Service Request (Customer is at 10.0, 10.0 - matching Branch A)
    sr = ServiceRequest(
        customer_id=customer.id, tractor_id=tractor.id, complaint="Engine Oil Change",
        priority="Medium", preferred_date=date.today(), customer_latitude=10.0, customer_longitude=10.0,
        status="New"
    )
    db_session.add(sr)
    db_session.commit()

    # 5. Run Assignment Engine
    job_card = AssignmentEngine.assign_mechanic_for_request(db_session, sr)

    assert job_card is not None
    # Mechanic 1 should be selected because their score is lower (5.0) than Mechanic 2 (11.1)
    assert job_card.mechanic_id == mech_1.id
    assert sr.status == "Assigned"
    assert sr.assigned_mechanic_id == mech_1.id
    assert sr.branch_id == branch_a.id
    
    # Mechanic 1 active jobs should increment to 1
    db_session.refresh(mech_1)
    assert mech_1.current_active_jobs == 1

    # Verify notification created
    notif = db_session.query(Notification).filter(Notification.mechanic_id == mech_1.id).first()
    assert notif is not None
    assert "Engine Oil Change" in notif.message

def test_api_endpoints(client, db_session):
    # Seed a basic branch
    branch = Branch(name="Junnar", taluka="Junnar", district="Pune", latitude=19.2104, longitude=73.8767)
    db_session.add(branch)
    db_session.commit()
    db_session.refresh(branch)

    # Seed a mechanic
    mech = Mechanic(
        employee_code="MECH_TEST", name="John Tester", phone_number="999",
        branch_id=branch.id, experience=5, current_status="Available",
        current_latitude=19.21, current_longitude=73.87,
        current_active_jobs=0, maximum_jobs_per_day=3, skills="Engine"
    )
    db_session.add(mech)
    db_session.commit()
    db_session.refresh(mech)

    # Seed customer and tractor
    customer = Customer(
        name="Cust B", phone="888", village="Vil B", taluka="Tal B", district="Pune",
        latitude=19.22, longitude=73.88, preferred_service_location="Junnar"
    )
    db_session.add(customer)
    db_session.commit()
    db_session.refresh(customer)

    tractor = Tractor(
        customer_id=customer.id, model="Tractor B", registration_number="MH02",
        engine_number="ENG2", chassis_number="CHA2", purchase_date=date.today(),
        warranty_status="Expired", current_hours=500
    )
    db_session.add(tractor)
    db_session.commit()
    db_session.refresh(tractor)

    # POST Service Request via API
    sr_payload = {
        "customer_id": str(customer.id),
        "tractor_id": str(tractor.id),
        "complaint": "Brake Jammed",
        "priority": "High",
        "preferred_date": date.today().isoformat(),
        "customer_latitude": 19.22,
        "customer_longitude": 73.88
    }

    response = client.post("/api/v1/service-requests", json=sr_payload)
    assert response.status_code == 201
    res_data = response.json()
    assert res_data["status"] == "Assigned"
    assert res_data["assigned_mechanic_id"] == str(mech.id)
    assert res_data["branch_id"] == str(branch.id)

    # Check mechanic dashboard
    dash_response = client.get(f"/api/v1/mechanics/{mech.id}/dashboard")
    assert dash_response.status_code == 200
    dash_data = dash_response.json()
    assert dash_data["mechanic_name"] == "John Tester"
    assert len(dash_data["jobs"]) == 1
    assert dash_data["jobs"][0]["complaint"] == "Brake Jammed"
    assert dash_data["jobs"][0]["job_status"] == "Assigned"

    # Complete the Job Card via API
    job_card_id = dash_data["jobs"][0]["job_card_id"]
    # Phase 2 rule: Completion requires In Progress first
    client.patch(f"/api/v1/job-cards/{job_card_id}/status", json={"status": "In Progress"})
    status_payload = {"status": "Completed"}
    status_response = client.patch(f"/api/v1/job-cards/{job_card_id}/status", json=status_payload)
    assert status_response.status_code == 200
    
    # Reload mechanic workload and status
    db_session.refresh(mech)
    assert mech.current_active_jobs == 0
    
    # Verify ServiceRequest is also completed
    db_session.refresh(customer)
    sr_db = db_session.query(ServiceRequest).filter(ServiceRequest.id == UUID(res_data["id"])).first()
    assert sr_db.status == "Completed"
