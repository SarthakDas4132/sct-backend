import logging
from typing import List, Optional
from sqlalchemy.orm import Session
from app.models.item import ItemMaster
from app.schemas.item import ItemMasterCreate
from app.repositories.item_repository import item_repo
from app.core.exceptions import EntityNotFoundException, DuplicateEntityException

logger = logging.getLogger(__name__)


class ItemService:
    def get_item(self, db: Session, item_id: int) -> ItemMaster:
        item = item_repo.get(db, id=item_id)
        if not item:
            raise EntityNotFoundException(f"Item with ID {item_id} not found.")
        return item

    def get_items(self, db: Session, skip: int = 0, limit: int = 100) -> List[ItemMaster]:
        return item_repo.get_all(db, skip=skip, limit=limit)

    def search_items(self, db: Session, query: str) -> List[ItemMaster]:
        return item_repo.search(db, query=query)

    def get_by_name(self, db: Session, name: str) -> Optional[ItemMaster]:
        return item_repo.get_by_name(db, name=name)

    def create_item(self, db: Session, name: str, commit: bool = True) -> ItemMaster:
        """
        Create a new Item Master entry.
        Raises DuplicateEntityException if an item with the same name already exists.
        Pass commit=False when creating within a larger atomic transaction.
        """
        existing = item_repo.get_by_name(db, name=name)
        if existing:
            raise DuplicateEntityException(f"Item '{name}' already exists in Item Master.")
        item = ItemMaster(name=name)
        db.add(item)
        if commit:
            db.commit()
            db.refresh(item)
        else:
            db.flush()
        logger.info("Created new ItemMaster: '%s'", name)
        return item


item_service = ItemService()
