from __future__ import annotations

import base64
from uuid import uuid4
from urllib.parse import parse_qs, urlparse

from sqlalchemy.exc import IntegrityError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.core.exceptions import NotFoundError, QRCodeGenerationError, ValidationError
from app.models.product import Product, ProductQR
from app.repositories.product_qr_repository import ProductQRRepository
from app.schemas.product import ProductDetailRead, ProductQRRead
from app.utils.qr import generate_qr_png


class ProductQRService:
    APP_SCHEME = "inventory-billing"
    QR_PATH = "product-scan"

    @staticmethod
    def _build_qr_code() -> str:
        return f"PRD-{uuid4().hex.upper()}"

    @classmethod
    def _build_payload(cls, qr_code: str) -> str:
        return f"{cls.APP_SCHEME}://{cls.QR_PATH}?qr_code={qr_code}"

    @staticmethod
    def _buffer_to_data_url(buffer) -> str:
        encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
        return f"data:image/png;base64,{encoded}"

    @classmethod
    def _qr_image_from_code(cls, qr_code: str) -> str:
        payload = cls._build_payload(qr_code)
        return cls._buffer_to_data_url(generate_qr_png(payload))

    @staticmethod
    def _pick_existing_or_new_code(db: Session) -> str:
        for _ in range(5):
            candidate = ProductQRService._build_qr_code()
            if ProductQRRepository.get_by_qr_code(db, candidate) is None:
                return candidate
        raise QRCodeGenerationError("Unable to generate a unique product QR code.")

    @classmethod
    def ensure_product_qr(cls, db: Session, product: Product) -> ProductQR:
        existing = ProductQRRepository.get_by_product_id(db, product.id)
        if existing is not None:
            return existing

        qr_code = cls._pick_existing_or_new_code(db)
        product_qr = ProductQR(
            product_id=product.id,
            qr_code=qr_code,
            qr_image=cls._qr_image_from_code(qr_code),
        )
        ProductQRRepository.add(db, product_qr)
        return product_qr

    @classmethod
    def generate_product_qr(cls, db: Session, product_id: int) -> ProductQR:
        product = db.get(Product, product_id)
        if product is None or product.is_deleted:
            raise NotFoundError("Product not found.")

        existing = ProductQRRepository.get_by_product_id(db, product.id)
        if existing is not None:
            return existing

        product_qr = cls.ensure_product_qr(db, product)
        try:
            db.commit()
            db.refresh(product_qr)
            return product_qr
        except IntegrityError as exc:
            db.rollback()
            raise ValidationError("Unable to create a unique QR code for this product.") from exc

    @staticmethod
    def get_product_qr(db: Session, product_id: int) -> ProductQR:
        product = db.get(Product, product_id)
        if product is None or product.is_deleted:
            raise NotFoundError("Product not found.")

        qr = ProductQRRepository.get_by_product_id(db, product_id)
        if qr is None:
            qr = ProductQRService.generate_product_qr(db, product_id)
        return qr

    @staticmethod
    def get_product_by_qr_code(db: Session, qr_code: str) -> ProductDetailRead:
        qr = ProductQRRepository.get_by_qr_code(db, qr_code.strip())
        if qr is None:
            raise NotFoundError("Product QR not found.")

        product = db.execute(
            select(Product)
            .options(selectinload(Product.images), selectinload(Product.specifications), selectinload(Product.qr))
            .where(Product.id == qr.product_id)
            .where(Product.is_deleted.is_(False))
        ).scalar_one_or_none()
        if product is None:
            raise NotFoundError("Product not found.")
        return ProductDetailRead.model_validate(product, from_attributes=True)

    @classmethod
    def scan_product_qr(cls, db: Session, scanned_value: str) -> ProductDetailRead:
        value = scanned_value.strip()
        if not value:
            raise ValidationError("QR value is required.")

        qr_code = value
        parsed = urlparse(value)
        if parsed.scheme == cls.APP_SCHEME:
            params = parse_qs(parsed.query)
            qr_code = params.get("qr_code", [qr_code])[0]

        return cls.get_product_by_qr_code(db, qr_code)

    @staticmethod
    def serialize_product_qr(product_qr: ProductQR) -> ProductQRRead:
        return ProductQRRead.model_validate(product_qr, from_attributes=True)

