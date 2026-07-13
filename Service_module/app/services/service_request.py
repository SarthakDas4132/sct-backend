import logging
from uuid import UUID
from sqlalchemy.orm import Session

from app.models.service_request import ServiceRequest
from app.schemas.service_request import ServiceRequestCreate
from app.repositories.service_request import service_request_repo
from app.services.assignment import AssignmentEngine

logger = logging.getLogger(__name__)

class ServiceRequestService:
    @staticmethod
    def create_service_request(db: Session, *, request_in: ServiceRequestCreate) -> ServiceRequest:
        """
        Creates a new service request and automatically triggers the assignment engine.
        """
        # Save request to the database (defaults status to "New")
        db_request = service_request_repo.create(db, obj_in=request_in)
        
        # Trigger assignment engine
        logger.info(f"Triggering auto-assignment for Service Request {db_request.id}")
        job_card = AssignmentEngine.assign_mechanic_for_request(db, db_request)
        
        if job_card:
            logger.info(f"Successfully assigned request {db_request.id} to mechanic {job_card.mechanic_id}")
        else:
            logger.warning(f"Could not assign mechanic for request {db_request.id}. Left in 'New' status.")
            
        return db_request

    @staticmethod
    def update_request_status(db: Session, *, request_id: UUID, status: str) -> ServiceRequest | None:
        """
        Manually update the status of a service request.
        """
        db_request = service_request_repo.get(db, id=request_id)
        if not db_request:
            return None
            
        db_request.status = status
        db.add(db_request)
        db.commit()
        db.refresh(db_request)
        return db_request

service_request_service = ServiceRequestService()
