from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.models.procurement import Procurement, ProcurementItem


class ProcurementRepository:
    def get(self, db: Session, id: int) -> Optional[Procurement]:
        stmt = (
            select(Procurement)
            .options(joinedload(Procurement.items).joinedload(ProcurementItem.item_master))
            .where(Procurement.id == id)
        )
        return db.scalar(stmt)

    def get_all(self, db: Session, skip: int = 0, limit: int = 50) -> List[Procurement]:
        stmt = (
            select(Procurement)
            .options(joinedload(Procurement.items).joinedload(ProcurementItem.item_master))
            .order_by(Procurement.created_at.desc())
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(stmt).unique().all())

    def create_procurement(self, db: Session, *, notes: Optional[str] = None) -> Procurement:
        record = Procurement(notes=notes)
        db.add(record)
        db.flush()
        return record

    def create_item(
        self,
        db: Session,
        *,
        procurement_id: int,
        item_master_id: int,
        quantity_received: int,
        line_number: int,
        notes: Optional[str] = None,
    ) -> ProcurementItem:
        item = ProcurementItem(
            procurement_id=procurement_id,
            item_master_id=item_master_id,
            quantity_received=quantity_received,
            line_number=line_number,
            notes=notes,
        )
        db.add(item)
        db.flush()
        return item


procurement_repo = ProcurementRepository()
