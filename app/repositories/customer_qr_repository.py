from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.customer_qr import CustomerQR


class CustomerQRRepository:
    @staticmethod
    def get_by_customer_id(db: Session, customer_id: int) -> CustomerQR | None:
        return db.execute(
            select(CustomerQR).where(CustomerQR.customer_id == customer_id)
        ).scalar_one_or_none()

    @staticmethod
    def get_by_qr_code(db: Session, qr_code: str) -> CustomerQR | None:
        return db.execute(
            select(CustomerQR).where(CustomerQR.qr_code == qr_code)
        ).scalar_one_or_none()

    @staticmethod
    def add(db: Session, customer_qr: CustomerQR) -> CustomerQR:
        db.add(customer_qr)
        return customer_qr

