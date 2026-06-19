from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.models.customer import Customer
from app.models.product import Product
from app.models.service_record import ServiceRecord
from app.schemas.service_record import ServiceRecordCreate


class ServiceRecordService:
    @staticmethod
    def create_service_record(db: Session, payload: ServiceRecordCreate) -> ServiceRecord:
        if db.get(Customer, payload.customer_id) is None:
            raise NotFoundError("Customer not found.")
        product = db.get(Product, payload.product_id)
        if product is None or not product.is_active:
            raise NotFoundError("Active product not found.")

        service_record = ServiceRecord(**payload.model_dump())
        db.add(service_record)
        db.commit()
        db.refresh(service_record)
        return service_record

    @staticmethod
    def get_customer_services(db: Session, customer_id: int) -> list[ServiceRecord]:
        if db.get(Customer, customer_id) is None:
            raise NotFoundError("Customer not found.")
        return sorted(
            db.query(ServiceRecord).filter(ServiceRecord.customer_id == customer_id).all(),
            key=lambda service: service.service_date,
            reverse=True,
        )
