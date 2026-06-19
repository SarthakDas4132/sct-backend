from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.service_record import ServiceRecordRead
from app.services.service_record_service import ServiceRecordService


router = APIRouter(prefix="/customers", tags=["Services"])


@router.get("/{customer_id}/services", response_model=list[ServiceRecordRead])
def get_customer_services(customer_id: int, db: Session = Depends(get_db)) -> list[ServiceRecordRead]:
    return ServiceRecordService.get_customer_services(db, customer_id)
