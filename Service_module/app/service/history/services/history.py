from uuid import UUID
from sqlalchemy.orm import Session

from app.models.job_card import JobCard
from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.service.invoice.models.invoice import Invoice

class ServiceHistoryService:
    @classmethod
    def get_customer_service_history(cls, db: Session, *, customer_id: UUID) -> list[dict]:
        # Query all Job Cards for the customer ordered by date
        job_cards = db.query(JobCard).filter(JobCard.customer_id == customer_id).order_by(JobCard.created_at.desc()).all()
        
        history = []
        for jc in job_cards:
            # Query invoice
            invoice = db.query(Invoice).filter(Invoice.job_card_id == jc.id).first()
            invoice_data = None
            if invoice:
                invoice_data = {
                    "invoice_number": invoice.invoice_number,
                    "parts_total": invoice.parts_total,
                    "labour_total": invoice.labour_total,
                    "gst_amount": invoice.gst_amount,
                    "discount_amount": invoice.discount_amount,
                    "grand_total": invoice.grand_total,
                    "payment_status": invoice.payment_status,
                    "payment_mode": invoice.payment_mode
                }

            # Fetch consumed parts from slips
            slips = db.query(MaterialIssueSlip).filter(MaterialIssueSlip.job_card_id == jc.id).all()
            parts_consumed = []
            for slip in slips:
                for item in slip.items:
                    if item.consumed_quantity > 0:
                        parts_consumed.append({
                            "part_name": item.item_name,
                            "quantity": item.consumed_quantity,
                            "unit": item.spare_part.unit if item.spare_part else "Pcs"
                        })

            history.append({
                "job_card_id": str(jc.id),
                "job_card_number": jc.job_card_number,
                "status": jc.status,
                "complaint": jc.complaint,
                "diagnosis": jc.diagnosis,
                "work_performed": jc.work_performed,
                "mechanic_name": jc.mechanic.name if jc.mechanic else None,
                "service_date": jc.completed_at or jc.created_at,
                "started_at": jc.started_at,
                "completed_at": jc.completed_at,
                "duration_hours": jc.actual_service_duration,
                "invoice": invoice_data,
                "parts_used": parts_consumed
            })

        return history

service_history_service = ServiceHistoryService()
