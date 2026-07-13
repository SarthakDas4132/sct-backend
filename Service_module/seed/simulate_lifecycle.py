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

        # Step 7: Mechanic Collects Parts & Begins Travel
        print_separator("Step 7: Mechanic Collects Parts & Starts Travel")
        print("Mechanic collects the issued parts from the warehouse...")
        slip = material_issue_service.update_slip(db, slip_id=slip.id, slip_update=MaterialIssueSlipUpdate(status="Collected"))
        print(f"Material Issue Slip status updated: {slip.slip_number} | Status: {slip.status}")

        print("\nMechanic starts travelling to customer location...")
        job_card = job_card_service.update_job_card_status(db, job_card_id=job_card.id, status_name="Travelling")
        print_job_card_state(db, job_card.id)
        
        # Verify parent request
        db.refresh(service_request)
        print(f"   [Parent Request Status] {service_request.status}")
        print_timeline_history(db, job_card.id)

        # Step 8: Mechanic Arrives (Reached Customer)
        print_separator("Step 8: Mechanic Arrives at Customer Site")
        print("Mechanic registers arrival...")
        from app.service.service_execution.services.service_execution import service_execution_service
        job_card = service_execution_service.arrived(db, job_card_id=job_card.id)
        print_job_card_state(db, job_card.id)
        print_timeline_history(db, job_card.id)

        # Step 9: Service Starts
        print_separator("Step 9: Service Starts (Service Started)")
        print("Starting tractor servicing...")
        job_card = service_execution_service.start(db, job_card_id=job_card.id)
        print_job_card_state(db, job_card.id)
        print(f"   Started At: {job_card.started_at}")
        print_timeline_history(db, job_card.id)

        # Step 10: Repair In Progress & Parts Consumption Logging
        print_separator("Step 10: Repairs in Progress & Recording Parts Used")
        print("Transitioning job to 'Repair In Progress'...")
        job_card = service_execution_service.progress(db, job_card_id=job_card.id)
        print_job_card_state(db, job_card.id)

        print("\nMechanic logs actual parts consumed versus returned to warehouse...")
        # Slip has 2 items: Engine Oil (5L) (issued: 2.0) and Engine Oil Filter (issued: 3.0)
        from app.service.parts_consumption.services.parts_consumption import parts_consumption_service
        from app.service.parts_consumption.schemas.parts_consumption import PartsConsumptionUpdate
        
        db_items = db.query(MaterialIssueItem).filter(MaterialIssueItem.slip_id == slip.id).all()
        oil_item = next(i for i in db_items if i.item_name == "Engine Oil (5L)")
        filter_item = next(i for i in db_items if i.item_name == "Engine Oil Filter")

        # Record Engine Oil (5L) consumption: Used 2, Returned 0
        parts_consumption_service.record_consumption(
            db, slip_id=slip.id, item_id=oil_item.id,
            consumption_in=PartsConsumptionUpdate(consumed_quantity=2.0, returned_quantity=0.0, remarks="All oil filled in crankcase")
        )
        # Record Filter consumption: Used 2, Returned 1
        parts_consumption_service.record_consumption(
            db, slip_id=slip.id, item_id=filter_item.id,
            consumption_in=PartsConsumptionUpdate(consumed_quantity=2.0, returned_quantity=1.0, remarks="Only 2 filters replaced, 1 extra returned")
        )

        db.refresh(slip)
        print("\n   --- Actual Parts Consumption Recorded ---")
        for idx, item in enumerate(slip.items):
            print(f"    • {idx+1}. {item.item_name} | Issued: {item.issued_quantity} | Used: {item.consumed_quantity} | Returned: {item.returned_quantity} | Remarks: {item.remarks}")

        # Step 11: Service Completion
        print_separator("Step 11: Repair Works Completed")
        print("Recording servicing details and completing Job...")
        from app.service.service_execution.schemas.service_execution import JobCardComplete
        
        complete_payload = JobCardComplete(
            work_performed="Replaced engine oil and 2 oil filters, flushed system, re-tensioned alternator fan belt.",
            mechanic_remarks="Engine misfire resolved. Smooth operations restored.",
            service_summary="Oil & filter swap, general engine maintenance",
            actual_service_duration=1.5
        )
        job_card = service_execution_service.complete(db, job_card_id=job_card.id, complete_in=complete_payload)
        
        print_job_card_state(db, job_card.id)
        print(f"   Completed At: {job_card.completed_at}")
        print(f"   Actual Service Duration: {job_card.actual_service_duration} hrs")
        
        db.refresh(service_request)
        print(f"   [Parent Request Status] {service_request.status}")
        print_mechanic_state(db, job_card.mechanic_id)
        print_timeline_history(db, job_card.id)

        # Step 12: Invoicing & Billing
        print_separator("Step 12: Automated Invoice Generation")
        print("Generating billing invoice based on labor charges & consumed parts...")
        from app.service.billing.services.billing import billing_service
        from app.service.invoice.schemas.invoice import InvoiceCreate, PaymentRecord
        
        # Engine Oil (5L) price = 1850. Consumed 2.0 = 3700.0
        # Engine Oil Filter price = 350. Consumed 2.0 = 700.0
        # Parts Total = 4400.0
        # Labour Total = 100 (inspection) + 400 (repair) + 150 (visiting) = 650.0
        # Subtotal = 5050.0
        # GST (18%) = 5050 * 0.18 = 909.0
        # Discount = 159.0
        # Grand Total = 5050 + 909.0 - 159.0 = 5800.0
        invoice_in = InvoiceCreate(
            job_card_id=job_card.id,
            inspection_charges=100.0,
            repair_charges=400.0,
            visiting_charges=150.0,
            other_charges=0.0,
            discount_amount=159.0
        )
        invoice = billing_service.generate_invoice(db, invoice_in=invoice_in)
        print(f"Invoice Generated: {invoice.invoice_number} | Status: {invoice.payment_status}")
        print("   --- Invoicing Cost Breakdown ---")
        print(f"    • Parts Subtotal:  Rs. {invoice.parts_total}")
        print(f"    • Labour Subtotal: Rs. {invoice.labour_total}")
        print(f"    • GST (18%):       Rs. {invoice.gst_amount}")
        print(f"    • Discount:        Rs. {invoice.discount_amount}")
        print(f"    • Grand Total:     Rs. {invoice.grand_total}")
        print_timeline_history(db, job_card.id)

        # Step 13: Payment Received & Inventory Notification
        print_separator("Step 13: Processing Customer Payment & Notifying Inventory")
        print(f"Customer pays grand total Rs. {invoice.grand_total} via UPI...")
        payment_payload = PaymentRecord(invoice_id=invoice.id, payment_amount=invoice.grand_total, payment_mode="UPI")
        invoice = billing_service.record_payment(db, payment_in=payment_payload)
        print(f"Invoice Payment Status: {invoice.payment_status} | Paid via: {invoice.payment_mode}")
        print_timeline_history(db, job_card.id)

        # Step 14: Job Closure (Locking Job Card)
        print_separator("Step 14: Job Closure & Editing Lock")
        print("Closing and archiving Job Card...")
        from app.service.feedback.services.closure import job_closure_service
        job_card = job_closure_service.close_job(db, job_card_id=job_card.id)
        print_job_card_state(db, job_card.id)
        
        # Verify parent request
        db.refresh(service_request)
        print(f"   [Parent Request Status] {service_request.status}")
        print_timeline_history(db, job_card.id)

        # Verify editing lock
        print("\nVerifying Read-Only Edit Lock on Closed Job Card...")
        try:
            job_card_service.update_job_card(db, job_card_id=job_card.id, job_card_update=JobCardUpdate(additional_complaint_notes="Sneaking edit"))
        except HTTPException as he:
            print(f"   [System Action] Edit blocked correctly: '{he.detail}'")

        # Step 15: Customer Feedback & History Audit
        print_separator("Step 15: Customer Feedback & Service History")
        print("Customer leaves rating and feedback comments...")
        from app.service.feedback.services.feedback import feedback_service
        from app.service.feedback.schemas.feedback import FeedbackCreate
        
        feedback_in = FeedbackCreate(rating=5, comments="Fantastic work! Sagar was highly professional.", satisfied=True, recommend=True)
        feedback = feedback_service.submit_feedback(db, job_card_id=job_card.id, feedback_in=feedback_in)
        print(f"Feedback Logged | Rating: {feedback.rating}/5 | Satisfied: {feedback.satisfied} | Remarks: '{feedback.comments}'")

        print("\nCompiling complete Customer Service History...")
        from app.service.history.services.history import service_history_service
        history = service_history_service.get_customer_service_history(db, customer_id=customer.id)
        print(f"Service History records found for customer {customer.name}: {len(history)}")
        for idx, entry in enumerate(history):
            print(f"    • Entry {idx+1}: Job #{entry['job_card_number']} | Date: {entry['service_date']} | Status: {entry['status']}")
            print(f"      - Complaint: '{entry['complaint']}'")
            print(f"      - Work Performed: '{entry['work_performed']}'")
            print(f"      - Assigned Mechanic: {entry['mechanic_name']}")
            print(f"      - Invoiced Grand Total: Rs. {entry['invoice']['grand_total'] if entry['invoice'] else 'N/A'}")
            print(f"      - Parts Used: {entry['parts_used']}")

        print("\nEnd-to-End Simulation Finished Successfully!")

    except Exception as e:
        db.rollback()
        print(f"\n[ERROR] Simulation failed: {str(e)}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    simulate_lifecycle()

