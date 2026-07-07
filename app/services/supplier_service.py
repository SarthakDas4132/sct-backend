from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.supplier import Supplier
from app.schemas.supplier import SupplierCreate, SupplierUpdate
from app.repositories.supplier_repository import supplier_repo
from app.core.exceptions import EntityNotFoundException, DuplicateEntityException


class SupplierService:
    def get_supplier(self, db: Session, supplier_id: int) -> Supplier:
        supplier = supplier_repo.get(db, id=supplier_id)
        if not supplier:
            raise EntityNotFoundException(f"Supplier with ID {supplier_id} not found.")
        return supplier

    def get_suppliers(self, db: Session, skip: int = 0, limit: int = 100) -> List[Supplier]:
        return supplier_repo.get_all(db, skip=skip, limit=limit)

    def search_suppliers(self, db: Session, query: str) -> List[Supplier]:
        return supplier_repo.search_by_name(db, query=query)

    def create_supplier(self, db: Session, supplier_in: SupplierCreate) -> Supplier:
        existing = supplier_repo.get_by_code(db, code=supplier_in.code)
        if existing:
            raise DuplicateEntityException(f"Supplier with code '{supplier_in.code}' already exists.")
        supplier = supplier_repo.create(db, obj_in=supplier_in)
        db.commit()
        db.refresh(supplier)
        return supplier

    def update_supplier(self, db: Session, supplier_id: int, supplier_in: SupplierUpdate) -> Supplier:
        supplier = self.get_supplier(db, supplier_id)
        updated = supplier_repo.update(db, db_obj=supplier, obj_in=supplier_in)
        db.commit()
        db.refresh(updated)
        return updated


supplier_service = SupplierService()
