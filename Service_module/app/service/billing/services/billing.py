import random
import logging
from datetime import datetime
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.job_card import JobCard
from app.services.job_card import job_card_service
from app.repositories.job_card import job_card_repo
from app.service.invoice.models.invoice import Invoice
from app.service.invoice.repositories.invoice import invoice_repo
from app.service.invoice.schemas.invoice import InvoiceCreate, PaymentRecord
from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.material_issue.models.material_issue_item import MaterialIssueItem

logger = logging.getLogger(__name__)

def generate_invoice_number():
    now = datetime.now()
    year = now.strftime("%Y")
    month = now.strftime("%m")
    day = now.strftime("%d")
    rand = random.randint(1000, 9999)
    return f"INV-{year}{month}{day}-{rand}"

class BillingService:
    @classmethod
    def generate_invoice(cls, db: Session, *, invoice_in: InvoiceCreate, admin_override: bool = False) -> Invoice:
        # Check if invoice already exists
        existing = invoice_repo.get_by_job_card(db, job_card_id=invoice_in.job_card_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"An invoice has already been generated for Job Card {invoice_in.job_card_id}."
            )

        # Retrieve Job Card
        job_card = job_card_repo.get(db, id=invoice_in.job_card_id)
        if not job_card:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job Card not found.")

        # Enforce read-only constraint for Closed job cards
        job_card_service.check_closed_lock(job_card, admin_override)

        # "Cannot generate invoice before service completion."
        if job_card.status not in ["Completed", "Service Completed"] and not admin_override:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot generate invoice. Job Card status must be 'Service Completed' (is '{job_card.status}')."
            )

        # 1. Fetch Parts Used and calculate parts total
        slips = db.query(MaterialIssueSlip).filter(MaterialIssueSlip.job_card_id == job_card.id).all()
        parts_total = 0.0
        for slip in slips:
            for item in slip.items:
                # Sum (consumed_quantity * unit_price of spare part)
                price = item.spare_part.unit_price if item.spare_part else 0.0
                parts_total += item.consumed_quantity * price

        # 2. Calculate Labour Total
        labour_total = (
            invoice_in.inspection_charges
            + invoice_in.repair_charges
            + invoice_in.visiting_charges
            + invoice_in.other_charges
        )

        # 3. GST: 18% of sum of parts and labor
        gst_amount = round((parts_total + labour_total) * 0.18, 2)

        # 4. Grand Total
        grand_total = round(parts_total + labour_total + gst_amount - invoice_in.discount_amount, 2)
        if grand_total < 0.0:
            grand_total = 0.0

        # Build Invoice Record
        invoice = Invoice(
            invoice_number=generate_invoice_number(),
            job_card_id=job_card.id,
            customer_id=job_card.customer_id,
            mechanic_id=job_card.mechanic_id,
            branch_id=job_card.branch_id,
            service_date=job_card.completed_at or datetime.utcnow(),
            parts_total=parts_total,
            labour_total=labour_total,
            inspection_charges=invoice_in.inspection_charges,
            repair_charges=invoice_in.repair_charges,
            visiting_charges=invoice_in.visiting_charges,
            other_charges=invoice_in.other_charges,
            gst_amount=gst_amount,
            discount_amount=invoice_in.discount_amount,
            grand_total=grand_total,
            payment_status="Pending"
        )

        db.add(invoice)
        db.commit()
        db.refresh(invoice)

        # Log timeline event
        job_card_service.add_timeline_event(
            db, job_card.id, "Billing Generated", 
            f"Invoice {invoice.invoice_number} generated. Grand Total: Rs. {invoice.grand_total}."
        )
        db.commit()

        return invoice

    @classmethod
    def record_payment(cls, db: Session, *, payment_in: PaymentRecord, admin_override: bool = False) -> Invoice:
        invoice = invoice_repo.get(db, id=payment_in.invoice_id)
        if not invoice:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invoice not found.")

        # Check job card lock
        job_card = job_card_repo.get(db, id=invoice.job_card_id)
        if job_card:
            job_card_service.check_closed_lock(job_card, admin_override)

        # Validate payment mode
        valid_modes = ["Cash", "UPI", "Card", "Cheque", "Bank Transfer"]
        if payment_in.payment_mode not in valid_modes:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid payment mode. Supported modes are: {', '.join(valid_modes)}."
            )

        # Record payment logic
        if payment_in.payment_amount >= invoice.grand_total:
            invoice.payment_status = "Paid"
        else:
            invoice.payment_status = "Partial"

        invoice.payment_mode = payment_in.payment_mode
        db.add(invoice)
        db.commit()
        db.refresh(invoice)

        # If payment is Paid, trigger timeline event and notify inventory
        if invoice.payment_status == "Paid":
            if job_card:
                job_card_service.add_timeline_event(
                    db, job_card.id, "Payment Completed",
                    f"Full payment of Rs. {invoice.grand_total} received via {invoice.payment_mode}."
                )
                db.commit()
            
            # Notify inventory module
            cls.notify_inventory_finalization(db, invoice)

        return invoice

    @classmethod
    def notify_inventory_finalization(cls, db: Session, invoice: Invoice):
        """
        Module 5: Inventory Finalization.
        Prepares and logs the notification payload sent to the Inventory module for final out operations.
        Does NOT update stock inside the Service Module directly.
        """
        # Fetch consumed & returned parts lists
        slips = db.query(MaterialIssueSlip).filter(MaterialIssueSlip.job_card_id == invoice.job_card_id).all()
        consumed_list = []
        returned_list = []

        for slip in slips:
            for item in slip.items:
                if item.consumed_quantity > 0:
                    consumed_list.append({
                        "spare_part_id": str(item.inventory_item_id),
                        "part_name": item.item_name,
                        "quantity": item.consumed_quantity
                    })
                if item.returned_quantity > 0:
                    returned_list.append({
                        "spare_part_id": str(item.inventory_item_id),
                        "part_name": item.item_name,
                        "quantity": item.returned_quantity
                    })

        notification_payload = {
            "job_card_id": str(invoice.job_card_id),
            "invoice_id": str(invoice.id),
            "consumed_parts": consumed_list,
            "returned_parts": returned_list
        }

        # Print / Log transaction payload exactly as specified
        logger.info(f"NOTIFY INVENTORY [Final OUT Summary]: {notification_payload}")
        print(f"\n[Inventory Notification] Sent Final OUT summary for Job Card {invoice.job_card_id}:")
        print(f"  • Consumed Parts: {consumed_list}")
        print(f"  • Returned Parts: {returned_list}")

    @classmethod
    def get_history(
        cls, db: Session, *, customer_id: UUID = None, mechanic_id: UUID = None, branch_id: UUID = None
    ) -> list[Invoice]:
        query = db.query(Invoice)
        if customer_id:
            query = query.filter(Invoice.customer_id == customer_id)
        if mechanic_id:
            query = query.filter(Invoice.mechanic_id == mechanic_id)
        if branch_id:
            query = query.filter(Invoice.branch_id == branch_id)
        return query.all()

billing_service = BillingService()
