from app.repositories.base import BaseRepository
from app.service.invoice.models.invoice import Invoice
from sqlalchemy.orm import Session
from uuid import UUID

class InvoiceRepository(BaseRepository[Invoice]):
    def get_by_job_card(self, db: Session, job_card_id: UUID) -> Invoice | None:
        return db.query(self.model).filter(self.model.job_card_id == job_card_id).first()

invoice_repo = InvoiceRepository(Invoice)
