from __future__ import annotations

import base64
from urllib.parse import parse_qs, urlparse
from uuid import uuid4

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, QRCodeGenerationError, ValidationError
from app.models.customer import Customer
from app.models.customer_qr import CustomerQR
from app.repositories.customer_qr_repository import CustomerQRRepository
from app.schemas.customer import CustomerProfileRead, CustomerQRRead


class CustomerQRService:
    APP_SCHEME = "inventory-billing"
    QR_PATH = "customer-profile"

    @staticmethod
    def _build_qr_code() -> str:
        return f"CQR-{uuid4().hex.upper()}"

    @classmethod
    def _build_payload(cls, qr_code: str) -> str:
        return f"{cls.APP_SCHEME}://{cls.QR_PATH}?qr_code={qr_code}"

    @staticmethod
    def _buffer_to_data_url(buffer) -> str:
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        return f"data:image/png;base64,{encoded}"

    @classmethod
    def _qr_image_from_code(cls, qr_code: str) -> str:
        from app.utils.qr import generate_qr_png

        payload = cls._build_payload(qr_code)
        return cls._buffer_to_data_url(generate_qr_png(payload))

    @staticmethod
    def _pick_unique_code(db: Session) -> str:
        for _ in range(5):
            candidate = CustomerQRService._build_qr_code()
            if CustomerQRRepository.get_by_qr_code(db, candidate) is None:
                return candidate
        raise QRCodeGenerationError("Unable to generate a unique customer QR code.")

    @classmethod
    def ensure_customer_qr(cls, db: Session, customer: Customer) -> CustomerQR:
        existing = CustomerQRRepository.get_by_customer_id(db, customer.id)
        if existing is not None:
            return existing

        qr_code = cls._pick_unique_code(db)
        customer_qr = CustomerQR(
            customer_id=customer.id,
            qr_code=qr_code,
            qr_image=cls._qr_image_from_code(qr_code),
        )
        CustomerQRRepository.add(db, customer_qr)
        return customer_qr

    @classmethod
    def generate_customer_qr(cls, db: Session, customer_id: int) -> CustomerQR:
        customer = db.get(Customer, customer_id)
        if customer is None:
            raise NotFoundError("Customer not found.")

        existing = CustomerQRRepository.get_by_customer_id(db, customer.id)
        if existing is not None:
            return existing

        customer_qr = cls.ensure_customer_qr(db, customer)
        try:
            db.commit()
            db.refresh(customer_qr)
            return customer_qr
        except IntegrityError as exc:
            db.rollback()
            raise ValidationError("Unable to create a unique QR code for this customer.") from exc

    @staticmethod
    def get_customer_qr(db: Session, customer_id: int) -> CustomerQR:
        customer = db.get(Customer, customer_id)
        if customer is None:
            raise NotFoundError("Customer not found.")

        qr = CustomerQRRepository.get_by_customer_id(db, customer_id)
        if qr is None:
            qr = CustomerQRService.generate_customer_qr(db, customer_id)
        return qr

    @staticmethod
    def serialize_customer_qr(customer_qr: CustomerQR) -> CustomerQRRead:
        return CustomerQRRead.model_validate(customer_qr, from_attributes=True)

    @staticmethod
    def get_customer_by_qr_code(db: Session, qr_code: str) -> CustomerProfileRead:
        qr = CustomerQRRepository.get_by_qr_code(db, qr_code.strip())
        if qr is None:
            raise NotFoundError("Customer QR not found.")

        from app.services.customer_service import CustomerService

        return CustomerService.get_profile(db, qr.customer_id)

    @classmethod
    def scan_customer_qr(cls, db: Session, scanned_value: str) -> CustomerProfileRead:
        value = scanned_value.strip()
        if not value:
            raise ValidationError("QR value is required.")

        qr_code = value
        parsed = urlparse(value)
        if parsed.scheme == cls.APP_SCHEME:
            params = parse_qs(parsed.query)
            qr_code = params.get("qr_code", [qr_code])[0]

        return cls.get_customer_by_qr_code(db, qr_code)
