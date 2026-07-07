from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.supplier import Supplier
from app.schemas.supplier import SupplierCreate, SupplierUpdate
from app.repositories.base_repository import BaseRepository


class SupplierRepository(BaseRepository[Supplier, SupplierCreate, SupplierUpdate]):
    def __init__(self):
        super().__init__(Supplier)

    def get_by_code(self, db: Session, code: str) -> Optional[Supplier]:
        stmt = select(Supplier).where(Supplier.code == code)
        return db.scalar(stmt)

    def search_by_name(self, db: Session, query: str, skip: int = 0, limit: int = 50) -> List[Supplier]:
        stmt = select(Supplier).where(Supplier.name.ilike(f"%{query}%")).offset(skip).limit(limit)
        return list(db.scalars(stmt).all())


supplier_repo = SupplierRepository()
