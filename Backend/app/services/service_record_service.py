from datetime import datetime, timezone

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import NotFoundError
from app.models.customer import Customer
from app.models.product import Product
from app.models.service_record import ServiceRecord, ServiceSchedule
from app.models.warranty import CustomerProduct, Warranty, WarrantyClaim
from app.schemas.service_record import ServiceRecordCreate


class ServiceRecordService:
    SERVICE_SCHEDULES = (
        ("Free Service 1 (1000 KM)", "Free Service", 1, 1000),
        ("Free Service 2 (2000 KM)", "Free Service", 2, 2000),
        ("3000 KM", "Paid Service", 3, 3000),
        ("4000 KM", "Paid Service", 4, 4000),
        ("5000 KM", "Paid Service", 5, 5000),
        ("10000 KM", "Paid Service", 6, 10000),
    )

    @staticmethod
    def _build_job_card_number(db: Session) -> str:
        year = datetime.now(timezone.utc).year
        prefix = f"JOB-{year}-"
        latest = db.execute(
            select(ServiceRecord.job_card_number)
            .where(ServiceRecord.job_card_number.like(f"{prefix}%"))
            .order_by(ServiceRecord.job_card_number.desc())
            .limit(1)
        ).scalar_one_or_none()
        sequence = 1
        if latest:
            try:
                sequence = int(latest.rsplit("-", 1)[-1]) + 1
            except ValueError:
                sequence = 1
        return f"{prefix}{sequence:04d}"

    @staticmethod
    def create_service_schedules_for_sale(
        db: Session,
        *,
        customer_product: CustomerProduct,
        warranty: Warranty | None,
    ) -> list[ServiceSchedule]:
        existing = db.execute(
            select(ServiceSchedule.id).where(ServiceSchedule.customer_product_id == customer_product.id)
        ).first()
        if existing is not None:
            return []

        schedules: list[ServiceSchedule] = []
        for label, service_type, sequence, due_km in ServiceRecordService.SERVICE_SCHEDULES:
            schedule = ServiceSchedule(
                customer_id=customer_product.customer_id,
                product_id=customer_product.product_id,
                customer_product_id=customer_product.id,
                warranty_id=warranty.id if warranty is not None else None,
                schedule_label=label,
                service_type=service_type,
                sequence_number=sequence,
                due_km=due_km,
                status="Scheduled",
            )
            db.add(schedule)
            schedules.append(schedule)
        db.flush()
        return schedules

    @staticmethod
    def create_service_record(db: Session, payload: ServiceRecordCreate) -> ServiceRecord:
        if db.get(Customer, payload.customer_id) is None:
            raise NotFoundError("Customer not found.")
        product = db.get(Product, payload.product_id)
        if product is None or not product.is_active:
            raise NotFoundError("Active product not found.")
        if payload.customer_product_id is not None and db.get(CustomerProduct, payload.customer_product_id) is None:
            raise NotFoundError("Customer product not found.")
        if payload.warranty_id is not None and db.get(Warranty, payload.warranty_id) is None:
            raise NotFoundError("Warranty not found.")
        claim = None
        if payload.warranty_claim_id is not None:
            claim = db.get(WarrantyClaim, payload.warranty_claim_id)
            if claim is None:
                raise NotFoundError("Warranty claim not found.")
        schedule = None
        if payload.schedule_id is not None:
            schedule = db.get(ServiceSchedule, payload.schedule_id)
            if schedule is None:
                raise NotFoundError("Service schedule not found.")

        service_record = ServiceRecord(
            **payload.model_dump(),
            job_card_number=ServiceRecordService._build_job_card_number(db),
            completed_at=datetime.now(timezone.utc) if payload.status == "Completed" else None,
        )
        db.add(service_record)
        db.flush()

        if schedule is not None:
            schedule.status = "Completed" if service_record.status == "Completed" else schedule.status
            schedule.completed_at = service_record.completed_at
        if claim is not None:
            claim.service_record_id = service_record.id

        db.commit()
        db.refresh(service_record)
        return ServiceRecordService.get_service_record(db, service_record.id)

    @staticmethod
    def get_service_record(db: Session, service_record_id: int) -> ServiceRecord:
        service_record = db.execute(
            select(ServiceRecord)
            .options(selectinload(ServiceRecord.schedule))
            .where(ServiceRecord.id == service_record_id)
        ).scalar_one_or_none()
        if service_record is None:
            raise NotFoundError("Service record not found.")
        return service_record

    @staticmethod
    def list_service_records(
        db: Session,
        customer_id: int | None = None,
        product_id: int | None = None,
    ) -> list[ServiceRecord]:
        query = select(ServiceRecord).options(selectinload(ServiceRecord.schedule))
        if customer_id is not None:
            query = query.where(ServiceRecord.customer_id == customer_id)
        if product_id is not None:
            query = query.where(ServiceRecord.product_id == product_id)
        return list(
            db.execute(query.order_by(ServiceRecord.service_date.desc(), ServiceRecord.created_at.desc()))
            .scalars()
            .all()
        )

    @staticmethod
    def get_customer_services(db: Session, customer_id: int) -> list[ServiceRecord]:
        if db.get(Customer, customer_id) is None:
            raise NotFoundError("Customer not found.")
        return list(
            db.execute(
                select(ServiceRecord)
                .options(selectinload(ServiceRecord.schedule))
                .where(ServiceRecord.customer_id == customer_id)
                .order_by(ServiceRecord.service_date.desc(), ServiceRecord.created_at.desc())
            )
            .scalars()
            .all()
        )

    @staticmethod
    def list_service_schedules(
        db: Session,
        customer_id: int | None = None,
        customer_product_id: int | None = None,
        status: str | None = None,
    ) -> list[ServiceSchedule]:
        query = select(ServiceSchedule)
        if customer_id is not None:
            query = query.where(ServiceSchedule.customer_id == customer_id)
        if customer_product_id is not None:
            query = query.where(ServiceSchedule.customer_product_id == customer_product_id)
        if status is not None:
            query = query.where(ServiceSchedule.status == status)
        return list(
            db.execute(query.order_by(ServiceSchedule.customer_product_id.asc(), ServiceSchedule.sequence_number.asc()))
            .scalars()
            .all()
        )
