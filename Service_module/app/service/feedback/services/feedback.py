from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.job_card import JobCard
from app.repositories.job_card import job_card_repo
from app.service.feedback.models.feedback import CustomerFeedback
from app.service.feedback.repositories.feedback import feedback_repo
from app.service.feedback.schemas.feedback import FeedbackCreate

class FeedbackService:
    @classmethod
    def submit_feedback(
        cls, db: Session, *, job_card_id: UUID, feedback_in: FeedbackCreate, admin_override: bool = False
    ) -> CustomerFeedback:
        # Retrieve Job Card
        job_card = job_card_repo.get(db, id=job_card_id)
        if not job_card:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Job Card not found.")

        # Enforce validation: Must be closed
        if job_card.status != "Closed" and not admin_override:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot submit feedback. Job Card must be Closed (current status: '{job_card.status}')."
            )

        # Check duplicate feedback
        existing = feedback_repo.get_by_job_card(db, job_card_id=job_card_id)
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Feedback has already been submitted for this Job Card."
            )

        # Create Feedback record
        db_feedback = CustomerFeedback(
            job_card_id=job_card_id,
            customer_id=job_card.customer_id,
            rating=feedback_in.rating,
            comments=feedback_in.comments,
            satisfied=feedback_in.satisfied,
            recommend=feedback_in.recommend
        )
        db.add(db_feedback)
        db.commit()
        db.refresh(db_feedback)
        return db_feedback

    @classmethod
    def get_feedback(cls, db: Session, *, job_card_id: UUID) -> CustomerFeedback:
        feedback = feedback_repo.get_by_job_card(db, job_card_id=job_card_id)
        if not feedback:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Feedback not found for this Job Card.")
        return feedback

feedback_service = FeedbackService()
