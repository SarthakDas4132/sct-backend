import pytest
from datetime import date, datetime
from uuid import UUID, uuid4
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.models.branch import Branch
from app.models.mechanic import Mechanic
from app.models.customer import Customer
from app.models.tractor import Tractor
from app.models.service_request import ServiceRequest
from app.models.job_card import JobCard
from app.material_issue.models.spare_part import SparePart
from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.material_issue.models.material_issue_item import MaterialIssueItem

from app.service.service_execution.services.service_execution import service_execution_service
from app.service.service_execution.schemas.service_execution import JobCardComplete
from app.service.parts_consumption.services.parts_consumption import parts_consumption_service
from app.service.parts_consumption.schemas.parts_consumption import PartsConsumptionUpdate
from app.service.billing.services.billing import billing_service
from app.service.invoice.schemas.invoice import InvoiceCreate, PaymentRecord
from app.service.feedback.services.closure import job_closure_service
from app.service.feedback.services.feedback import feedback_service
from app.service.feedback.schemas.feedback import FeedbackCreate
from app.service.history.services.history import service_history_service

def setup_phase4_entities(db):
    # Register branch, mechanic, customer, tractor, service request, and job card
    branch = Branch(name="Parner Branch", taluka="Parner", district="Ahmednagar", latitude=19.00, longitude=74.44)
    db.add(branch)
    db.commit()
    db.refresh(branch)

    mech = Mechanic(
        employee_code="MECH_PH4", name="Sagar Shinde", phone_number="9000",
        branch_id=branch.id, experience=5, current_status="Available",
        current_latitude=19.00, current_longitude=74.44,
        current_active_jobs=0, maximum_jobs_per_day=3, skills="General"
    )
    customer = Customer(
        name="Aniket Thorat", phone="8080", village="Parner", taluka="Parner", district="Ahmednagar",
        latitude=19.00, longitude=74.44, preferred_service_location="Parner"
    )
    db.add_all([mech, customer])
    db.commit()
    db.refresh(mech)
    db.refresh(customer)

    tractor = Tractor(
        customer_id=customer.id, model="Mahindra 575", registration_number="MH12P4",
        engine_number="ENGP4", chassis_number="CHAP4", purchase_date=date.today(), warranty_status="Active", current_hours=100
    )
    db.add(tractor)
    db.commit()
    db.refresh(tractor)

    sr = ServiceRequest(
        customer_id=customer.id, tractor_id=tractor.id, complaint="Gear Misfire",
        priority="High", preferred_date=date.today(), customer_latitude=19.00, customer_longitude=74.44,
        status="New"
    )
    db.add(sr)
    db.commit()
    db.refresh(sr)

    # Auto-assignment creates the JobCard skeleton in Assigned status
    from app.services.assignment import AssignmentEngine
    job_card = AssignmentEngine.assign_mechanic_for_request(db, sr)

    # Catalog spare parts with unit price
    part1 = SparePart(name="Brake Shoe (L)", category="Brake", available_quantity=20.0, unit_price=500.0, unit="Pcs")
    part2 = SparePart(name="Gear Lever Pin", category="Transmission", available_quantity=10.0, unit_price=150.0, unit="Pcs")
    db.add_all([part1, part2])
    db.commit()
    db.refresh(part1)
    db.refresh(part2)

    return branch, mech, customer, tractor, sr, job_card, part1, part2

def test_service_execution_workflow_and_validation(db_session):
    branch, mech, customer, tractor, sr, job_card, part1, part2 = setup_phase4_entities(db_session)

    # Move status to Travelling -> Reached Customer
    from app.services.job_card import job_card_service
    job_card = job_card_service.update_job_card_status(db_session, job_card_id=job_card.id, status_name="Travelling")
    assert job_card.status == "Travelling"

    job_card = service_execution_service.arrived(db_session, job_card_id=job_card.id)
    assert job_card.status == "Reached Customer"

    # Try starting service when there is a draft material issue slip
    from app.material_issue.services.material_issue import material_issue_service
    from app.material_issue.schemas.material_issue import MaterialIssueSlipCreate, MaterialIssueItemCreate
    
    slip_in = MaterialIssueSlipCreate(job_card_id=job_card.id, mechanic_id=mech.id, branch_id=branch.id)
    slip = material_issue_service.create_slip(db_session, slip_in=slip_in)
    
    # Add an item to the slip
    item_in = MaterialIssueItemCreate(inventory_item_id=part1.id, requested_quantity=2.0)
    material_issue_service.add_item_to_slip(db_session, slip_id=slip.id, item_in=item_in)

    # Start service should raise exception because slip is in 'Draft'
    with pytest.raises(HTTPException) as exc_info:
        service_execution_service.start(db_session, job_card_id=job_card.id)
    assert exc_info.value.status_code == 400
    assert "Cannot start service before parts are issued" in exc_info.value.detail

    # Transition slip to Requested -> Issued
    from app.material_issue.schemas.material_issue import MaterialIssueSlipUpdate
    material_issue_service.update_slip(db_session, slip_id=slip.id, slip_update=MaterialIssueSlipUpdate(status="Requested"))
    
    # Simulate Inventory issuing parts
    slip.status = "Issued"
    db_items = db_session.query(MaterialIssueItem).filter(MaterialIssueItem.slip_id == slip.id).all()
    for item in db_items:
        item.issued_quantity = 2.0
    db_session.add(slip)
    db_session.commit()

    # Start service now succeeds
    job_card = service_execution_service.start(db_session, job_card_id=job_card.id)
    assert job_card.status == "Service Started"
    assert job_card.started_at is not None

    # Transition to Repair In Progress
    job_card = service_execution_service.progress(db_session, job_card_id=job_card.id)
    assert job_card.status == "Repair In Progress"

    # Parts consumption checks
    db_items = db_session.query(MaterialIssueItem).filter(MaterialIssueItem.slip_id == slip.id).all()
    item = db_items[0]

    # Consumed + Returned != Issued should fail
    with pytest.raises(HTTPException) as exc_info:
        parts_consumption_service.record_consumption(
            db_session, slip_id=slip.id, item_id=item.id,
            consumption_in=PartsConsumptionUpdate(consumed_quantity=1.0, returned_quantity=0.0)
        )
    assert exc_info.value.status_code == 400
    assert "must exactly equal Issued Quantity" in exc_info.value.detail

    # Valid consumed + returned succeeds
    parts_consumption_service.record_consumption(
        db_session, slip_id=slip.id, item_id=item.id,
        consumption_in=PartsConsumptionUpdate(consumed_quantity=1.0, returned_quantity=1.0, remarks="One was extra")
    )
    db_session.refresh(item)
    assert item.consumed_quantity == 1.0
    assert item.returned_quantity == 1.0

    # Complete the service
    complete_payload = JobCardComplete(
        work_performed="Replaced left brake shoe and adjusted transmission gear lever pin.",
        mechanic_remarks="Braking operates smoothly now.",
        service_summary="Brake shoe replacement"
    )
    job_card = service_execution_service.complete(db_session, job_card_id=job_card.id, complete_in=complete_payload)
    assert job_card.status == "Service Completed"
    assert job_card.completed_at is not None
    assert job_card.actual_service_duration is not None
    assert job_card.work_summary == "Brake shoe replacement"

    # Cannot edit parts consumption after completion
    with pytest.raises(HTTPException) as exc_info:
        parts_consumption_service.record_consumption(
            db_session, slip_id=slip.id, item_id=item.id,
            consumption_in=PartsConsumptionUpdate(consumed_quantity=1.0, returned_quantity=1.0)
        )
    assert exc_info.value.status_code == 400
    assert "Cannot modify parts consumption after the service has been completed" in exc_info.value.detail

def test_billing_invoice_and_closure(db_session):
    branch, mech, customer, tractor, sr, job_card, part1, part2 = setup_phase4_entities(db_session)

    # Force job card completed to test invoice generation
    from app.services.job_card import job_card_service
    job_card.status = "Service Completed"
    job_card.completed_at = datetime.utcnow()
    db_session.add(job_card)
    db_session.commit()

    # Setup a mock material slip and items with issued & consumed quantities
    slip = MaterialIssueSlip(job_card_id=job_card.id, mechanic_id=mech.id, branch_id=branch.id, status="Issued", slip_number="MIS-TEST-123")
    db_session.add(slip)
    db_session.commit()
    db_session.refresh(slip)

    # Seed 2 items: 1 of part1 consumed (price 500), 2 of part2 consumed (price 150)
    # Total parts price = (1 * 500) + (2 * 150) = 800
    item1 = MaterialIssueItem(slip_id=slip.id, inventory_item_id=part1.id, item_name="Brake Shoe (L)", requested_quantity=1.0, issued_quantity=1.0, consumed_quantity=1.0, returned_quantity=0.0)
    item2 = MaterialIssueItem(slip_id=slip.id, inventory_item_id=part2.id, item_name="Gear Lever Pin", requested_quantity=2.0, issued_quantity=2.0, consumed_quantity=2.0, returned_quantity=0.0)
    db_session.add_all([item1, item2])
    db_session.commit()

    # Generate Invoice
    invoice_in = InvoiceCreate(
        job_card_id=job_card.id,
        inspection_charges=100.0,
        repair_charges=300.0,
        visiting_charges=150.0,
        other_charges=50.0,
        discount_amount=100.0
    )
    # Parts total = 800. Labour total = 100 + 300 + 150 + 50 = 600.
    # Subtotal = 800 + 600 = 1400.
    # GST (18%) = 1400 * 0.18 = 252.
    # Grand Total = 1400 + 252 - 100 (discount) = 1552.
    invoice = billing_service.generate_invoice(db_session, invoice_in=invoice_in)
    assert invoice.parts_total == 800.0
    assert invoice.labour_total == 600.0
    assert invoice.gst_amount == 252.0
    assert invoice.grand_total == 1552.0
    assert invoice.payment_status == "Pending"

    # Cannot close job when invoice is unpaid
    with pytest.raises(HTTPException) as exc_info:
        job_closure_service.close_job(db_session, job_card_id=job_card.id)
    assert exc_info.value.status_code == 400
    assert "payment status is 'Pending'" in exc_info.value.detail

    # Pay the invoice
    payment_in = PaymentRecord(invoice_id=invoice.id, payment_amount=1552.0, payment_mode="UPI")
    invoice = billing_service.record_payment(db_session, payment_in=payment_in)
    assert invoice.payment_status == "Paid"
    assert invoice.payment_mode == "UPI"

    # Close the job
    job_card = job_closure_service.close_job(db_session, job_card_id=job_card.id)
    assert job_card.status == "Closed"

    # Post-closure Customer Feedback
    feedback_in = FeedbackCreate(rating=5, comments="Excellent service!", satisfied=True, recommend=True)
    feedback = feedback_service.submit_feedback(db_session, job_card_id=job_card.id, feedback_in=feedback_in)
    assert feedback.rating == 5
    assert feedback.satisfied is True

    # Retrieve history and assert correctness
    history = service_history_service.get_customer_service_history(db_session, customer_id=customer.id)
    assert len(history) > 0
    hist_card = history[0]
    assert hist_card["job_card_number"] == job_card.job_card_number
    assert hist_card["invoice"]["grand_total"] == 1552.0
    assert len(hist_card["parts_used"]) == 2
