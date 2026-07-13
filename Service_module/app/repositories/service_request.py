from typing import List
from sqlalchemy.orm import Session
from app.repositories.base import BaseRepository
from app.models.service_request import ServiceRequest

class ServiceRequestRepository(BaseRepository[ServiceRequest]):
    def get_by_status(self, db: Session, status: str) -> List[ServiceRequest]:
        return db.query(self.model).filter(self.model.status == status).all()

service_request_repo = ServiceRequestRepository(ServiceRequest)
