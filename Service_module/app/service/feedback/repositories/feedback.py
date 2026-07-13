from app.repositories.base import BaseRepository
from app.service.feedback.models.feedback import CustomerFeedback
from sqlalchemy.orm import Session
from uuid import UUID

class CustomerFeedbackRepository(BaseRepository[CustomerFeedback]):
    def get_by_job_card(self, db: Session, job_card_id: UUID) -> CustomerFeedback | None:
        return db.query(self.model).filter(self.model.job_card_id == job_card_id).first()

feedback_repo = CustomerFeedbackRepository(CustomerFeedback)
