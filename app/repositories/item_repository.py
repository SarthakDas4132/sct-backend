from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.item import ItemMaster
from app.schemas.item import ItemMasterCreate
from app.repositories.base_repository import BaseRepository


class ItemRepository(BaseRepository[ItemMaster, ItemMasterCreate, ItemMasterCreate]):
    def __init__(self):
        super().__init__(ItemMaster)

    def get_by_name(self, db: Session, name: str) -> Optional[ItemMaster]:
        """Exact name lookup – primary key for item matching in MVP."""
        stmt = select(ItemMaster).where(ItemMaster.name == name)
        return db.scalar(stmt)

    def search(self, db: Session, query: str, skip: int = 0, limit: int = 50) -> List[ItemMaster]:
        """Case-insensitive name search for the items listing endpoint."""
        stmt = (
            select(ItemMaster)
            .where(ItemMaster.name.ilike(f"%{query}%"))
            .offset(skip)
            .limit(limit)
        )
        return list(db.scalars(stmt).all())


item_repo = ItemRepository()
