from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.service_record import ServiceRecordCreate, ServiceRecordRead
from app.services.service_record_service import ServiceRecordService


router = APIRouter(prefix="/services", tags=["Services"])


@router.post("", response_model=ServiceRecordRead, status_code=status.HTTP_201_CREATED)
def create_service_record(
    payload: ServiceRecordCreate, db: Session = Depends(get_db)
) -> ServiceRecordRead:
    return ServiceRecordService.create_service_record(db, payload)
