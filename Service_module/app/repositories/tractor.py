from sqlalchemy.orm import Session
from app.repositories.base import BaseRepository
from app.models.tractor import Tractor

class TractorRepository(BaseRepository[Tractor]):
    def get_by_registration_number(self, db: Session, registration_number: str) -> Tractor | None:
        return db.query(self.model).filter(self.model.registration_number == registration_number).first()

    def get_by_customer_id(self, db: Session, customer_id: str) -> Tractor | None:
        return db.query(self.model).filter(self.model.customer_id == customer_id).first()

tractor_repo = TractorRepository(Tractor)
