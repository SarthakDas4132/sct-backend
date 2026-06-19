from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.warranty import Warranty


class WarrantyService:
    @staticmethod
    def refresh_status(warranty: Warranty, today: date | None = None) -> Warranty:
        today = today or date.today()
        warranty.status = "expired" if warranty.expiry_date < today else "active"
        return warranty

    @staticmethod
    def get_customer_warranties(db: Session, customer_id: int) -> list[Warranty]:
        warranties = list(
            db.execute(
                select(Warranty).where(Warranty.customer_id == customer_id).order_by(Warranty.expiry_date.desc())
            )
            .scalars()
            .all()
        )
        for warranty in warranties:
            WarrantyService.refresh_status(warranty)
        db.commit()
        return warranties
