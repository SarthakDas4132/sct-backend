from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.service_record import ServiceRecordCreate, ServiceRecordRead, ServiceScheduleRead
from app.services.service_record_service import ServiceRecordService


router = APIRouter(prefix="/services", tags=["Services"])


@router.post("", response_model=ServiceRecordRead, status_code=status.HTTP_201_CREATED)
def create_service_record(
    payload: ServiceRecordCreate, db: Session = Depends(get_db)
) -> ServiceRecordRead:
    return ServiceRecordService.create_service_record(db, payload)


@router.get("", response_model=list[ServiceRecordRead])
def list_service_records(
    customer_id: int | None = None,
    product_id: int | None = None,
    db: Session = Depends(get_db),
) -> list[ServiceRecordRead]:
    return ServiceRecordService.list_service_records(db, customer_id=customer_id, product_id=product_id)


@router.get("/schedules", response_model=list[ServiceScheduleRead])
def list_service_schedules(
    customer_id: int | None = None,
    customer_product_id: int | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
) -> list[ServiceScheduleRead]:
    return ServiceRecordService.list_service_schedules(
        db,
        customer_id=customer_id,
        customer_product_id=customer_product_id,
        status=status,
    )
