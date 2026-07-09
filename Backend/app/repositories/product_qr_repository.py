from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.product import ProductQR


class ProductQRRepository:
    @staticmethod
    def get_by_product_id(db: Session, product_id: int) -> ProductQR | None:
        return db.execute(
            select(ProductQR).where(ProductQR.product_id == product_id)
        ).scalar_one_or_none()

    @staticmethod
    def get_by_qr_code(db: Session, qr_code: str) -> ProductQR | None:
        return db.execute(
            select(ProductQR).where(ProductQR.qr_code == qr_code)
        ).scalar_one_or_none()

    @staticmethod
    def add(db: Session, product_qr: ProductQR) -> ProductQR:
        db.add(product_qr)
        return product_qr

