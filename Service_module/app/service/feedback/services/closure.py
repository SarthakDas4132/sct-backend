from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.job_card import JobCard
from app.services.job_card import job_card_service
from app.repositories.job_card import job_card_repo
from app.service.invoice.models.invoice import Invoice

class JobClosureService:
    @classmethod
    def close_job(cls, db: Session, *, job_card_id: UUID, admin_override: bool = False) -> JobCard:
        # Retrieve Job Card
        job_card = job_card_repo.get(db, id=job_card_id)
        if not job_card:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job Card not found.")

        # Check existing closed lock
        job_card_service.check_closed_lock(job_card, admin_override)

        # Enforce validation: Job card status must be completed
        if job_card.status not in ["Completed", "Service Completed"] and not admin_override:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot close job. Service must be completed first (current status: '{job_card.status}')."
            )

        # Enforce validation: Invoice must exist and payment must be Paid
        invoice = db.query(Invoice).filter(Invoice.job_card_id == job_card_id).first()
        if not invoice and not admin_override:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot close job. No invoice has been generated for this Job Card."
            )

        if invoice and invoice.payment_status != "Paid" and not admin_override:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot close job. Invoice payment status is '{invoice.payment_status}' (must be 'Paid')."
            )

        # Close the Job Card
        job_card = job_card_service.update_job_card_status(
            db, job_card_id=job_card.id, status_name="Closed", admin_override=admin_override
        )
        return job_card

job_closure_service = JobClosureService()
