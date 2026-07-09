import os
import sys
from datetime import date, datetime
from fastapi import HTTPException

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
from app.models.job_card_part import JobCardPart
from app.models.job_card_timeline import JobCardTimeline
from app.services.assignment import AssignmentEngine
from app.services.job_card import job_card_service
from app.schemas.job_card import JobCardInspectionUpdate, JobCardPartCreate, JobCardUpdate
from app.material_issue.models.spare_part import SparePart
from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.material_issue.models.material_issue_item import MaterialIssueItem
from app.material_issue.services.material_issue import material_issue_service
from app.material_issue.schemas.material_issue import (
    MaterialIssueSlipCreate,
    MaterialIssueItemCreate,
    MaterialIssueItemUpdate,
    MaterialIssueSlipUpdate,
)

def print_separator(title):
    print("\n" + "=" * 80)
    print(f"STEP: {title.upper()}")
    print("=" * 80)

def print_mechanic_state(db, mechanic_id):
    mech = db.query(Mechanic).filter(Mechanic.id == mechanic_id).first()
    print(f"   [Mechanic State] Name: {mech.name} | Status: {mech.current_status} | Active Jobs: {mech.current_active_jobs}/{mech.maximum_jobs_per_day}")

def print_job_card_state(db, job_card_id):
    jc = db.query(JobCard).filter(JobCard.id == job_card_id).first()
    print(f"   [Job Card State] Number: {jc.job_card_number} | Status: {jc.status} | Completed At: {jc.completed_at}")

def print_timeline_history(db, job_card_id):
    events = db.query(JobCardTimeline).filter(JobCardTimeline.job_card_id == job_card_id).order_by(JobCardTimeline.timestamp.asc()).all()
    print("\n   --- Timeline Audit Log ---")
    for idx, event in enumerate(events):
        print(f"    {idx+1}. [{event.timestamp.strftime('%H:%M:%S')}] {event.event_name} - Notes: {event.notes}")

def simulate_lifecycle():
    db = SessionLocal()
    try:
        # Step 0: Ensure database tables are clean
        print("Recreating database tables for clean simulation...")
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)

        # Seeding baseline setup: 1 Branch and 2 Mechanics (one available, one on leave)
        print("\nSeeding baseline branch and mechanics...")
        branch = Branch(name="Junnar Branch", taluka="Junnar", district="Pune", latitude=19.2104, longitude=73.8767)
        db.add(branch)
        db.commit()
        db.refresh(branch)

        mech_available = Mechanic(
            employee_code="MECH_SIM_01", name="Ramesh Pawar", phone_number="+91-9876543210",
            branch_id=branch.id, experience=6, current_status="Available",
            current_latitude=19.22, current_longitude=73.88, # Located 1.5km from branch
            current_active_jobs=0, maximum_jobs_per_day=3, skills="General Service, Engine"
        )
        mech_leave = Mechanic(
            employee_code="MECH_SIM_02", name="Anil Kadam", phone_number="+91-9876543211",
            branch_id=branch.id, experience=4, current_status="Leave", # Offline
            current_latitude=19.2104, current_longitude=73.8767,
            current_active_jobs=0, maximum_jobs_per_day=3, skills="Electrical"
        )
        db.add_all([mech_available, mech_leave])
        
        # Seed Spare Parts Catalogue
        print("Seeding Spare Parts Catalogue...")
        parts_data = [
            {"name": "Engine Oil Filter", "category": "Filter", "available_quantity": 150.0, "unit": "Pcs", "description": "High performance oil filter"},
            {"name": "Fuel Filter", "category": "Filter", "available_quantity": 120.0, "unit": "Pcs", "description": "Primary fuel filter assembly"},
            {"name": "Air Filter", "category": "Filter", "available_quantity": 90.0, "unit": "Pcs", "description": "Heavy-duty dual stage air filter"},
            {"name": "Hydraulic Oil", "category": "Oil", "available_quantity": 400.0, "unit": "Liters", "description": "Premium hydraulic oil grade 68"},
            {"name": "Engine Oil (5L)", "category": "Oil", "available_quantity": 250.0, "unit": "Pcs", "description": "Engine Oil 15W-40 5L pack"},
            {"name": "Fan Belt", "category": "Belt", "available_quantity": 80.0, "unit": "Pcs", "description": "Alternator & fan drive belt"},
            {"name": "Brake Shoe", "category": "Brake", "available_quantity": 110.0, "unit": "Pcs", "description": "Rear brake shoe replacement"},
            {"name": "Clutch Plate", "category": "Transmission", "available_quantity": 45.0, "unit": "Pcs", "description": "Heavy duty clutch plate assembly"},
            {"name": "Grease Tube", "category": "Lubricant", "available_quantity": 300.0, "unit": "Pcs", "description": "Multi-purpose grease tube 400g"}
        ]
        for p in parts_data:
            part = SparePart(**p)
            db.add(part)
            
        db.commit()

        # Step 1: Customer & Tractor Registration
        print_separator("Step 1: Customer & Tractor registration")
        customer = Customer(
            name="Babasaheb Pansare", phone="+91-9011122233", village="Narayangaon",
            taluka="Junnar", district="Pune", latitude=19.1158, longitude=73.9719,
            preferred_service_location="Junnar"
        )
        db.add(customer)
        db.commit()
        db.refresh(customer)
        print(f"Customer registered: {customer.name} located at village {customer.village} ({customer.latitude}, {customer.longitude})")

        tractor = Tractor(
            customer_id=customer.id, model="Mahindra Arjun 555", registration_number="MH-14-T-1234",
            engine_number="ENG998877", chassis_number="CHA998877", purchase_date=date.today(),
            warranty_status="Active", current_hours=120
        )
        db.add(tractor)
        db.commit()
        db.refresh(tractor)
        print(f"Tractor registered for customer: {tractor.model} (Reg: {tractor.registration_number})")

        # Step 2: Customer Contacts Dealership (Service Request Created)
        print_separator("Step 2: Service Request Created (Lead Generated)")
        service_request = ServiceRequest(
            customer_id=customer.id, tractor_id=tractor.id,
            complaint="Engine Noise & Starting Problem", priority="High",
            preferred_date=date.today(), customer_latitude=customer.latitude, customer_longitude=customer.longitude,
            status="New"
        )
        db.add(service_request)
        db.commit()
        db.refresh(service_request)
        print(f"Service Request {str(service_request.id)[:8]} generated for: '{service_request.complaint}' (Priority: {service_request.priority})")

        # Step 3: Assignment Engine Executes
        print_separator("Step 3: Auto-Assignment Engine Execution")
        print("Finding nearest branch, filtering available mechanics, scoring travel distances...")
        job_card = AssignmentEngine.assign_mechanic_for_request(db, service_request)
        
        # Reload SR state
        db.refresh(service_request)
        db.refresh(job_card)

        print(f"Auto-Assignment Complete!")
        print(f" - Routed to: {job_card.branch.name}")
        print(f" - Assigned Mechanic: {job_card.mechanic.name}")
        print(f" - Service Request Status: {service_request.status}")
        print(f" - Job Card Auto-Created: {job_card.job_card_number} (Status: {job_card.status})")
        print_mechanic_state(db, job_card.mechanic_id)
        
        # Verify the "Assigned" event listener logged the creation
        print_timeline_history(db, job_card.id)

        # Step 4: Mechanic Accepts Job & Arrives (Transitions to In Progress)
        print_separator("Step 4: Mechanic Accepts Job & Starts Work")
        print("Mechanic updates status to 'In Progress' via dashboard...")
        job_card = job_card_service.update_job_card_status(db, job_card_id=job_card.id, status_name="In Progress")
        
        print_job_card_state(db, job_card.id)
        print_mechanic_state(db, job_card.mechanic_id)
        print_timeline_history(db, job_card.id)

        # Step 5: Mechanic Performs Diagnostic Inspection
        print_separator("Step 5: Mechanic Diagnoses Problem")
        print("Inspection completed. Recording diagnosis details...")
        inspection = JobCardInspectionUpdate(
            observed_problem="Engine head valve seating is damaged causing misfire.",
            diagnosis="Replace intake valves and valve seat guide inserts.",
            estimated_repair_time=5,
            service_type="Workshop",
            inspection_notes="Warranty covers parts. Intake valves must be replaced."
        )
        job_card = job_card_service.update_job_card_inspection(db, job_card_id=job_card.id, inspection_in=inspection)
        print(f"   [Inspection Record] Observed: {job_card.observed_problem}")
        print(f"   [Inspection Record] Diagnosis: {job_card.diagnosis} | Repair Time: {job_card.estimated_repair_time} hours")
        print_timeline_history(db, job_card.id)

        # Step 6: Mechanic Identifies Required Parts & Requests Spares (Waiting For Parts)
        print_separator("Step 6: Mechanic Requests Parts & Builds Slip (Cart)")
        
        # 6a. Mechanic opens Required Parts section & browses catalogue
        print("Mechanic browses spare parts catalogue:")
        catalog_parts = db.query(SparePart).all()
        for idx, p in enumerate(catalog_parts[:4]): # Show first 4
            print(f"    • [{idx+1}] {p.name} ({p.category}) - Available: {p.available_quantity} {p.unit}")
        
        # 6b. Mechanic generates a Material Issue Slip (Cart) in 'Draft'
        print("\nGenerating new Material Issue Slip (status: Draft)...")
        slip_in = MaterialIssueSlipCreate(job_card_id=job_card.id, mechanic_id=job_card.mechanic_id, branch_id=job_card.branch_id)
        slip = material_issue_service.create_slip(db, slip_in=slip_in)
        print(f"Material Issue Slip created: {slip.slip_number} | Status: {slip.status}")

        # 6c. Mechanic adds parts using cart controls
        print("\nMechanic adds parts to cart...")
        part_oil = db.query(SparePart).filter(SparePart.name == "Engine Oil (5L)").first()
        part_filter = db.query(SparePart).filter(SparePart.name == "Engine Oil Filter").first()
        
        item1 = MaterialIssueItemCreate(inventory_item_id=part_oil.id, requested_quantity=1.0, remarks="Required for service")
        item2 = MaterialIssueItemCreate(inventory_item_id=part_filter.id, requested_quantity=2.0, remarks="Required for service")
        
        material_issue_service.add_item_to_slip(db, slip_id=slip.id, item_in=item1)
        material_issue_service.add_item_to_slip(db, slip_id=slip.id, item_in=item2)
        
        # 6d. Duplicate item merge check: mechanic adds another 'Engine Oil Filter'
        print("Mechanic adds another 'Engine Oil Filter' x1 to cart...")
        item_dup = MaterialIssueItemCreate(inventory_item_id=part_filter.id, requested_quantity=1.0, remarks="Need an extra one")
        material_issue_service.add_item_to_slip(db, slip_id=slip.id, item_in=item_dup)

        # 6e. Update cart item quantity
        print("Mechanic updates 'Engine Oil (5L)' requested quantity to 2.0...")
        db_items = db.query(MaterialIssueItem).filter(MaterialIssueItem.slip_id == slip.id).all()
        oil_item = next(i for i in db_items if i.item_name == "Engine Oil (5L)")
        material_issue_service.update_item_in_slip(db, slip_id=slip.id, item_id=oil_item.id, item_update=MaterialIssueItemUpdate(requested_quantity=2.0))

        # Retrieve and display cart summary
        db.refresh(slip)
        print("\n   --- Material Issue Slip Cart Summary ---")
        for idx, item in enumerate(slip.items):
            print(f"    • {idx+1}. {item.item_name} | Requested: {item.requested_quantity} | Remarks: {item.remarks}")
        print(f"    • Total Unique Line Items: {slip.total_items}")

        # 6f. Generate / request the slip
        print("\nMechanic clicks 'Generate Material Issue Slip'...")
        slip = material_issue_service.update_slip(db, slip_id=slip.id, slip_update=MaterialIssueSlipUpdate(status="Requested"))
        print(f"Material Issue Slip generated and sent to inventory: {slip.slip_number} | Status: {slip.status}")

        print("\nTransitioning Job Card status to 'Waiting For Parts'...")
        job_card = job_card_service.update_job_card_status(db, job_card_id=job_card.id, status_name="Waiting For Parts")
        print_job_card_state(db, job_card.id)
        
        db.refresh(service_request)
        print(f"   [Parent Request Status] {service_request.status}")
        print_timeline_history(db, job_card.id)

        # Step 7: Parts Delivered (Resuming Service)
        print_separator("Step 7: Inventory Issues Parts & Service Resumes")
        print("Inventory Module processes slip, performs Partial OUT and transitions status to 'Issued'...")
        slip = material_issue_service.update_slip(db, slip_id=slip.id, slip_update=MaterialIssueSlipUpdate(status="Approved"))
        slip = material_issue_service.update_slip(db, slip_id=slip.id, slip_update=MaterialIssueSlipUpdate(status="Issued"))
        print(f"Material Issue Slip processed: {slip.slip_number} | Status: {slip.status}")
        
        # Verify edit lock on Issued slips
        print("\nVerifying Edit Lock on Issued Slip...")
        try:
            material_issue_service.add_item_to_slip(db, slip_id=slip.id, item_in=item1)
        except HTTPException as he:
            print(f"   [System Action] Edit blocked correctly: '{he.detail}'")

        print("\nUpdating Job Card status back to 'In Progress' to resume work...")
        job_card = job_card_service.update_job_card_status(db, job_card_id=job_card.id, status_name="In Progress")
        print_job_card_state(db, job_card.id)
        print_timeline_history(db, job_card.id)

        # Step 8: Service Completion
        print_separator("Step 8: Servicing Completed successfully")
        print("Recording completion details and updating status to 'Completed'...")
        
        completion = JobCardUpdate(
            work_performed="Replaced damaged intake valve seat guide inserts, installed new intake valve set, ground and seated valves, reassembled head, and tested.",
            mechanic_remarks="Tractor engine misfire resolved. Horsepower output restored to specs.",
            service_summary="Replaced intake valves & guide inserts."
        )
        job_card_service.update_job_card(db, job_card_id=job_card.id, job_card_update=completion)
        job_card = job_card_service.update_job_card_status(db, job_card_id=job_card.id, status_name="Completed")
        
        print_job_card_state(db, job_card.id)
        print(f"   [Completion Record] Work Performed: {job_card.work_performed[:90]}...")
        print(f"   [Completion Record] Summary: {job_card.service_summary}")
        
        print_mechanic_state(db, job_card.mechanic_id)
        print_timeline_history(db, job_card.id)

        # Step 9: Administrator Archives / Closes Job Card (Closed)
        print_separator("Step 9: Admin Closes & Archives Job Card (Read-Only Lock)")
        print("Admin updates status to 'Closed'...")
        job_card = job_card_service.update_job_card_status(db, job_card_id=job_card.id, status_name="Closed")
        print_job_card_state(db, job_card.id)
        print_timeline_history(db, job_card.id)

        # Verify Read-Only Constraint
        print("\nVerifying Read-Only Constraint on Closed Job Card...")
        try:
            # Try to edit details
            job_card_service.update_job_card(db, job_card_id=job_card.id, job_card_update=JobCardUpdate(mechanic_remarks="Trying to edit"))
        except HTTPException as he:
            print(f"   [System Action] Edit was blocked correctly: '{he.detail}'")

        print("\nEnd-to-End Simulation Finished Successfully!")

    except Exception as e:
        db.rollback()
        print(f"\n[ERROR] Simulation failed: {str(e)}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    simulate_lifecycle()
