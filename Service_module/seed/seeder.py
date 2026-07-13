import os
import sys
import random
from datetime import date, datetime, timedelta

# Add root folder to path to allow direct execution
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.core.database import SessionLocal, engine
from app.models.base import Base
from app.models.branch import Branch
from app.models.mechanic import Mechanic
from app.models.customer import Customer
from app.models.tractor import Tractor
from app.models.service_request import ServiceRequest
from app.models.job_card import JobCard
from app.models.notification import Notification
from app.services.assignment import AssignmentEngine
from app.utils.distance import calculate_haversine_distance
from app.material_issue.models.spare_part import SparePart
from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.material_issue.models.material_issue_item import MaterialIssueItem

def clear_db(db):
    print("Clearing existing tables...")
    db.query(Notification).delete()
    db.query(MaterialIssueItem).delete()
    db.query(MaterialIssueSlip).delete()
    db.query(SparePart).delete()
    db.query(JobCard).delete()
    db.query(ServiceRequest).delete()
    db.query(Tractor).delete()
    db.query(Mechanic).delete()
    db.query(Customer).delete()
    db.query(Branch).delete()
    db.commit()

def seed_data():
    db = SessionLocal()
    try:
        clear_db(db)

        # 1. Seed Branches
        print("Seeding Branches...")
        branches_data = [
            {"name": "Junnar", "taluka": "Junnar", "district": "Pune", "latitude": 19.2104, "longitude": 73.8767},
            {"name": "Ambegaon", "taluka": "Ambegaon", "district": "Pune", "latitude": 19.0064, "longitude": 73.9392},
            {"name": "Parner", "taluka": "Parner", "district": "Ahmednagar", "latitude": 19.0028, "longitude": 74.4402},
        ]
        
        branches = []
        for b in branches_data:
            branch = Branch(**b)
            db.add(branch)
            branches.append(branch)
        db.commit()
        # Refresh to get IDs
        for b in branches:
            db.refresh(b)

        branch_map = {b.name: b for b in branches}

        # 1.5 Seed Spare Parts catalog
        print("Seeding Spare Parts Catalog...")
        parts_data = [
            {"name": "Engine Oil Filter", "category": "Filter", "available_quantity": 150.0, "unit_price": 350.0, "unit": "Pcs", "description": "High performance oil filter"},
            {"name": "Fuel Filter", "category": "Filter", "available_quantity": 120.0, "unit_price": 450.0, "unit": "Pcs", "description": "Primary fuel filter assembly"},
            {"name": "Air Filter", "category": "Filter", "available_quantity": 90.0, "unit_price": 1200.0, "unit": "Pcs", "description": "Heavy-duty dual stage air filter"},
            {"name": "Hydraulic Oil", "category": "Oil", "available_quantity": 400.0, "unit_price": 250.0, "unit": "Liters", "description": "Premium hydraulic oil grade 68"},
            {"name": "Engine Oil (5L)", "category": "Oil", "available_quantity": 250.0, "unit_price": 1850.0, "unit": "Pcs", "description": "Engine Oil 15W-40 5L pack"},
            {"name": "Fan Belt", "category": "Belt", "available_quantity": 80.0, "unit_price": 500.0, "unit": "Pcs", "description": "Alternator & fan drive belt"},
            {"name": "Brake Shoe", "category": "Brake", "available_quantity": 110.0, "unit_price": 850.0, "unit": "Pcs", "description": "Rear brake shoe replacement"},
            {"name": "Clutch Plate", "category": "Transmission", "available_quantity": 45.0, "unit_price": 3500.0, "unit": "Pcs", "description": "Heavy duty clutch plate assembly"},
            {"name": "Grease Tube", "category": "Lubricant", "available_quantity": 300.0, "unit_price": 150.0, "unit": "Pcs", "description": "Multi-purpose grease tube 400g"}
        ]
        
        seeded_parts = []
        for p in parts_data:
            part = SparePart(**p)
            db.add(part)
            seeded_parts.append(part)
        db.commit()
        for p in seeded_parts:
            db.refresh(p)

        # 2. Seed Mechanics (10)
        print("Seeding Mechanics...")
        mechanics_data = [
            # Junnar Branch Mechanics (4)
            {
                "employee_code": "MECH001",
                "name": "Ramesh Shinde",
                "phone_number": "+91-9823011111",
                "branch_name": "Junnar",
                "experience": 8,
                "current_status": "Available",
                "lat_offset": 0.02, "lon_offset": -0.01, # ~2-3km away
                "max_jobs": 3,
                "skills": "General Service, Engine"
            },
            {
                "employee_code": "MECH002",
                "name": "Suresh Kale",
                "phone_number": "+91-9823011112",
                "branch_name": "Junnar",
                "experience": 5,
                "current_status": "Available",
                "lat_offset": -0.015, "lon_offset": 0.025,
                "max_jobs": 3,
                "skills": "General Service, Hydraulic, Transmission"
            },
            {
                "employee_code": "MECH003",
                "name": "Anil Tambe",
                "phone_number": "+91-9823011113",
                "branch_name": "Junnar",
                "experience": 3,
                "current_status": "Leave", # Offline / Unavailable
                "lat_offset": 0.0, "lon_offset": 0.0,
                "max_jobs": 2,
                "skills": "General Service, Electrical"
            },
            {
                "employee_code": "MECH004",
                "name": "Ganesh Pawar",
                "phone_number": "+91-9823011114",
                "branch_name": "Junnar",
                "experience": 10,
                "current_status": "Available",
                "lat_offset": 0.05, "lon_offset": -0.04, # Farther away (~7km)
                "max_jobs": 4,
                "skills": "General Service, Engine, Transmission, Hydraulic, Electrical"
            },
            # Ambegaon Branch Mechanics (3)
            {
                "employee_code": "MECH005",
                "name": "Vijay Thorat",
                "phone_number": "+91-9823022221",
                "branch_name": "Ambegaon",
                "experience": 6,
                "current_status": "Available",
                "lat_offset": 0.01, "lon_offset": -0.01,
                "max_jobs": 3,
                "skills": "General Service, Engine, Electrical"
            },
            {
                "employee_code": "MECH006",
                "name": "Sandip Wagh",
                "phone_number": "+91-9823022222",
                "branch_name": "Ambegaon",
                "experience": 4,
                "current_status": "Offline", # Offline
                "lat_offset": 0.02, "lon_offset": 0.02,
                "max_jobs": 3,
                "skills": "General Service, Hydraulic"
            },
            {
                "employee_code": "MECH007",
                "name": "Nitin Gadge",
                "phone_number": "+91-9823022223",
                "branch_name": "Ambegaon",
                "experience": 7,
                "current_status": "Available",
                "lat_offset": -0.015, "lon_offset": 0.01,
                "max_jobs": 3,
                "skills": "General Service, Transmission, Engine"
            },
            # Parner Branch Mechanics (3)
            {
                "employee_code": "MECH008",
                "name": "Santosh Londhe",
                "phone_number": "+91-9823033331",
                "branch_name": "Parner",
                "experience": 9,
                "current_status": "Available",
                "lat_offset": 0.01, "lon_offset": 0.01,
                "max_jobs": 3,
                "skills": "General Service, Engine, Transmission, Hydraulic"
            },
            {
                "employee_code": "MECH009",
                "name": "Amol Auti",
                "phone_number": "+91-9823033332",
                "branch_name": "Parner",
                "experience": 4,
                "current_status": "Busy", # Busy & At Capacity
                "lat_offset": -0.02, "lon_offset": -0.015,
                "max_jobs": 2,
                "skills": "General Service, Electrical"
            },
            {
                "employee_code": "MECH010",
                "name": "Rahul Bhalerao",
                "phone_number": "+91-9823033333",
                "branch_name": "Parner",
                "experience": 5,
                "current_status": "Available",
                "lat_offset": 0.025, "lon_offset": 0.03,
                "max_jobs": 3,
                "skills": "General Service, Hydraulic, Engine"
            },
        ]

        mechanics = []
        for m in mechanics_data:
            branch = branch_map[m["branch_name"]]
            # Set lat/lon slightly shifted from the branch
            mech_lat = branch.latitude + m["lat_offset"]
            mech_lon = branch.longitude + m["lon_offset"]
            
            mech = Mechanic(
                employee_code=m["employee_code"],
                name=m["name"],
                phone_number=m["phone_number"],
                branch_id=branch.id,
                experience=m["experience"],
                current_status=m["current_status"],
                current_latitude=mech_lat,
                current_longitude=mech_lon,
                current_active_jobs=m["max_jobs"] if m["current_status"] == "Busy" else 0, # simulated busy level
                maximum_jobs_per_day=m["max_jobs"],
                skills=m["skills"]
            )
            db.add(mech)
            mechanics.append(mech)
        db.commit()

        # 3. Seed Customers (30) & Tractors (30)
        print("Seeding Customers & Tractors...")
        
        # Villages by region with center coordinates
        village_centers = {
            # Junnar Region
            "Narayangaon": {"lat": 19.1158, "lon": 73.9719, "pref": "Junnar"},
            "Alephata": {"lat": 19.1175, "lon": 74.1197, "pref": "Junnar"},
            "Belhe": {"lat": 19.0911, "lon": 74.2078, "pref": "Junnar"},
            "Otur": {"lat": 19.2625, "lon": 73.9875, "pref": "Junnar"},
            "Khodad": {"lat": 19.0945, "lon": 74.0505, "pref": "Junnar"},
            # Ambegaon Region
            "Manchar": {"lat": 19.0064, "lon": 73.9392, "pref": "Ambegaon"},
            "Ghodegaon": {"lat": 19.0308, "lon": 73.8340, "pref": "Ambegaon"},
            "Pargaon": {"lat": 18.9863, "lon": 74.1032, "pref": "Ambegaon"},
            # Parner Region
            "Parner": {"lat": 19.0028, "lon": 74.4402, "pref": "Parner"},
            "Supa": {"lat": 18.9667, "lon": 74.5833, "pref": "Parner"},
            "Takli Dhokeshwar": {"lat": 19.1417, "lon": 74.4583, "pref": "Parner"},
        }
        
        villages = list(village_centers.keys())

        customer_names = [
            "Babanrao Kale", "Sopan Kurhade", "Popatrao Shelar", "Dnyaneshwar Hande", 
            "Namdev Gunjal", "Tukaram Mengade", "Kashinath Doke", "Pandharinath Gawade",
            "Shankar Ghode", "Ganpat Pingale", "Maruti Waykar", "Vitthal Pokharkar",
            "Balasaheb Wable", "Rajendra Temkar", "Shivaji Bhor", "Haribhau Walunj",
            "Khanderao Thorat", "Dagadu Khilari", "Gorakhnath Morade", "Dattatraya Shinde",
            "Sahebrao Kadam", "Changdev Date", "Eknath Gaikwad", "Radhabai Bhise",
            "Bhagwan Dere", "Jaysing Chikhale", "Ashok Sabale", "Babasaheb Pansare",
            "Janardhan Adhalrao", "Kisanrao Bankhele"
        ]

        tractor_models = ["Mahindra Arjun 555", "Sonalika DI 750", "John Deere 5310", "Massey Ferguson 241", "New Holland 3630"]

        customers = []
        tractors = []

        for i, name in enumerate(customer_names):
            # Select village realistically
            village = random.choice(villages)
            center = village_centers[village]
            
            # Add small random coordinate jitter within ~1-2km
            cust_lat = center["lat"] + random.uniform(-0.01, 0.01)
            cust_lon = center["lon"] + random.uniform(-0.01, 0.01)
            
            # Determine Taluka/District based on village/pref
            pref_location = center["pref"]
            if pref_location == "Junnar":
                taluka = "Junnar"
                district = "Pune"
            elif pref_location == "Ambegaon":
                taluka = "Ambegaon"
                district = "Pune"
            else:
                taluka = "Parner"
                district = "Ahmednagar"

            # Create Customer
            customer = Customer(
                name=name,
                phone=f"+91-9970{i:06d}",
                village=village,
                taluka=taluka,
                district=district,
                latitude=cust_lat,
                longitude=cust_lon,
                preferred_service_location=pref_location
            )
            db.add(customer)
            db.commit()
            db.refresh(customer)
            customers.append(customer)

            # Create Tractor for customer
            model = random.choice(tractor_models)
            purchase_date = date.today() - timedelta(days=random.randint(100, 1000))
            is_warranty = "Active" if (date.today() - purchase_date).days < 365 else "Expired"
            
            tractor = Tractor(
                customer_id=customer.id,
                model=model,
                registration_number=f"MH-14-T-{1000+i}",
                engine_number=f"ENG{500000+i:06d}",
                chassis_number=f"CHA700000+i{i:06d}",
                purchase_date=purchase_date,
                warranty_status=is_warranty,
                current_hours=random.randint(150, 4500),
                last_service_date=purchase_date + timedelta(days=90)
            )
            db.add(tractor)
            db.commit()
            db.refresh(tractor)
            tractors.append(tractor)

        # 4. Seed Service Requests (15) & let assignment run
        print("Seeding Service Requests & running Auto-Assignment Engine...")
        complaints = [
            ("General Service", "Low"),
            ("Engine Noise", "High"),
            ("Hydraulic Leakage", "Medium"),
            ("Brake Issue", "High"),
            ("Battery Issue", "Medium"),
            ("Oil Change", "Low"),
            ("Electrical Issue", "Medium"),
            ("PTO Problem", "High"),
            ("Warranty Service", "Low"),
            ("Breakdown", "Emergency")
        ]

        # Select 15 unique customers to request service
        req_customers = random.sample(customers, 15)
        
        for idx, customer in enumerate(req_customers):
            # Fetch customer's tractor
            tractor = db.query(Tractor).filter(Tractor.customer_id == customer.id).first()
            complaint, priority = random.choice(complaints)
            
            # 20% requests have specific location coordinates (e.g. breakdown in the field)
            # 80% use customer's default village location
        created_job_cards = []
        for idx, customer in enumerate(req_customers):
            # Fetch customer's tractor
            tractor = db.query(Tractor).filter(Tractor.customer_id == customer.id).first()
            complaint, priority = random.choice(complaints)
            
            # 20% requests have specific location coordinates (e.g. breakdown in the field)
            # 80% use customer's default village location
            field_breakdown = random.random() < 0.2
            req_lat = customer.latitude + random.uniform(-0.02, 0.02) if field_breakdown else customer.latitude
            req_lon = customer.longitude + random.uniform(-0.02, 0.02) if field_breakdown else customer.longitude

            service_request = ServiceRequest(
                customer_id=customer.id,
                tractor_id=tractor.id,
                complaint=complaint,
                priority=priority,
                preferred_date=date.today() + timedelta(days=random.randint(1, 3)),
                customer_latitude=req_lat,
                customer_longitude=req_lon,
                status="New"
            )
            db.add(service_request)
            db.commit()
            db.refresh(service_request)

            # Process assignment
            job_card = AssignmentEngine.assign_mechanic_for_request(db, service_request)
            if job_card:
                created_job_cards.append(job_card)
                print(f"[{idx+1}/15] Assigned SR {str(service_request.id)[:8]} to Mech {job_card.mechanic.name} (Dist: {calculate_haversine_distance(req_lat, req_lon, job_card.mechanic.current_latitude, job_card.mechanic.current_longitude):.2f} km). JobCard created: {str(job_card.id)[:8]} ({job_card.job_card_number})")
            else:
                print(f"[{idx+1}/15] SR {str(service_request.id)[:8]} at {customer.village} remained Unassigned (No Available Mechanics at branch).")

        # Simulate Phase 2 operations on job cards
        print("\nSimulating Phase 2 Job Card operations...")
        from app.services.job_card import job_card_service
        from app.schemas.job_card import JobCardInspectionUpdate, JobCardPartCreate, JobCardUpdate

        for jc_idx, jc in enumerate(created_job_cards):
            db.refresh(jc)
            if jc_idx < 3:
                # 1. Simulate Completed Jobs
                job_card_service.update_job_card_status(db, job_card_id=jc.id, status_name="In Progress")
                
                inspection = JobCardInspectionUpdate(
                    observed_problem="Engine head gasket leakage causing oil loss and compression drop.",
                    diagnosis="Replace cylinder head gasket, clean valves, flush oil.",
                    estimated_repair_time=6,
                    service_type="Workshop",
                    inspection_notes="Requires genuine Mahindra replacement gasket."
                )
                job_card_service.update_job_card_inspection(db, job_card_id=jc.id, inspection_in=inspection)
                
                part1 = JobCardPartCreate(item="Engine Cylinder Head Gasket", quantity_required=1, remarks="High priority replacement")
                part2 = JobCardPartCreate(item="Engine Oil 15W-40 (5L)", quantity_required=1, remarks="Oil flush")
                job_card_service.add_required_part(db, job_card_id=jc.id, part_in=part1)
                job_card_service.add_required_part(db, job_card_id=jc.id, part_in=part2)
                
                job_card_service.add_attachment(
                    db, job_card_id=jc.id, 
                    file_path="uploads/job_cards/mock_before_leak.jpg", 
                    file_name="head_leak.jpg", 
                    attachment_type="Before Image"
                )
                
                completion = JobCardUpdate(
                    work_performed="Dismantled cylinder head, replaced cylinder gasket and seals, flushed engine oil, reassembled and tested.",
                    mechanic_remarks="Tractor engine compression restored, test run successful, no further leaks observed.",
                    service_summary="Replaced head gasket and engine oil."
                )
                job_card_service.update_job_card(db, job_card_id=jc.id, job_card_update=completion)
                job_card_service.update_job_card_status(db, job_card_id=jc.id, status_name="Completed")
                
                # Phase 3: Material Issue Slip Simulation (Issued)
                from app.material_issue.services.material_issue import material_issue_service
                from app.material_issue.schemas.material_issue import MaterialIssueSlipCreate, MaterialIssueItemCreate, MaterialIssueSlipUpdate
                
                slip_in = MaterialIssueSlipCreate(job_card_id=jc.id, mechanic_id=jc.mechanic_id, branch_id=jc.branch_id)
                slip = material_issue_service.create_slip(db, slip_in=slip_in)
                
                part_filter = db.query(SparePart).filter(SparePart.name == "Engine Oil Filter").first()
                part_oil = db.query(SparePart).filter(SparePart.name == "Engine Oil (5L)").first()
                
                item1 = MaterialIssueItemCreate(inventory_item_id=part_filter.id, requested_quantity=1.0, remarks="Replacing dirty filter")
                item2 = MaterialIssueItemCreate(inventory_item_id=part_oil.id, requested_quantity=1.0, remarks="Routine oil swap")
                
                material_issue_service.add_item_to_slip(db, slip_id=slip.id, item_in=item1)
                material_issue_service.add_item_to_slip(db, slip_id=slip.id, item_in=item2)
                
                material_issue_service.update_slip(db, slip_id=slip.id, slip_update=MaterialIssueSlipUpdate(status="Requested"))
                material_issue_service.update_slip(db, slip_id=slip.id, slip_update=MaterialIssueSlipUpdate(status="Approved"))
                material_issue_service.update_slip(db, slip_id=slip.id, slip_update=MaterialIssueSlipUpdate(status="Issued"))
                
                print(f"Simulated Completed Job Card: {jc.job_card_number} (Mech: {jc.mechanic.name}) + Slip: {slip.slip_number} (Issued)")

            elif jc_idx < 6:
                # 2. Simulate Waiting For Parts Jobs
                job_card_service.update_job_card_status(db, job_card_id=jc.id, status_name="In Progress")
                
                inspection = JobCardInspectionUpdate(
                    observed_problem="Hydraulic lift pressure dropping, loader cylinder failing to hold weight.",
                    diagnosis="Hydraulic pump wear, pressure relief valve internal leakage.",
                    estimated_repair_time=4,
                    service_type="On Site",
                    inspection_notes="Need to order complete hydraulic pump assembly."
                )
                job_card_service.update_job_card_inspection(db, job_card_id=jc.id, inspection_in=inspection)
                
                part = JobCardPartCreate(item="Hydraulic Pump Assembly 22LPM", quantity_required=1, remarks="Awaiting inventory dispatch")
                job_card_service.add_required_part(db, job_card_id=jc.id, part_in=part)
                
                job_card_service.update_job_card_status(db, job_card_id=jc.id, status_name="Waiting For Parts")
                
                # Phase 3: Material Issue Slip Simulation (Requested)
                from app.material_issue.services.material_issue import material_issue_service
                from app.material_issue.schemas.material_issue import MaterialIssueSlipCreate, MaterialIssueItemCreate, MaterialIssueSlipUpdate
                
                slip_in = MaterialIssueSlipCreate(job_card_id=jc.id, mechanic_id=jc.mechanic_id, branch_id=jc.branch_id)
                slip = material_issue_service.create_slip(db, slip_in=slip_in)
                
                part_hyd = db.query(SparePart).filter(SparePart.name == "Hydraulic Oil").first()
                item = MaterialIssueItemCreate(inventory_item_id=part_hyd.id, requested_quantity=20.0, remarks="Hydraulic oil refill")
                
                material_issue_service.add_item_to_slip(db, slip_id=slip.id, item_in=item)
                material_issue_service.update_slip(db, slip_id=slip.id, slip_update=MaterialIssueSlipUpdate(status="Requested"))
                
                print(f"Simulated Waiting For Parts Job Card: {jc.job_card_number} (Mech: {jc.mechanic.name}) + Slip: {slip.slip_number} (Requested)")

            elif jc_idx < 9:
                # 3. Simulate In Progress Jobs (Inspected, active work)
                job_card_service.update_job_card_status(db, job_card_id=jc.id, status_name="In Progress")
                
                inspection = JobCardInspectionUpdate(
                    observed_problem="Tractor pulls heavy left under normal driving conditions.",
                    diagnosis="Steering tie-rod end plays, alignment off.",
                    estimated_repair_time=2,
                    service_type="On Site"
                )
                job_card_service.update_job_card_inspection(db, job_card_id=jc.id, inspection_in=inspection)
                print(f"Simulated In Progress Job Card: {jc.job_card_number} (Mech: {jc.mechanic.name})")

        print("\nSeeding Completed Successfully!")

    except Exception as e:
        db.rollback()
        print(f"Seeding failed: {str(e)}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("Dropping all existing tables to refresh database schema...")
    Base.metadata.drop_all(bind=engine)
    print("Recreating database tables from scratch...")
    Base.metadata.create_all(bind=engine)
    seed_data()
