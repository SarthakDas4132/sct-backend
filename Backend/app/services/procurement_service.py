import logging
from typing import List
from sqlalchemy.orm import Session
from app.models.procurement import Procurement
from app.models.user import User
from app.schemas.procurement import ProcurementInput
from app.repositories.procurement_repository import procurement_repo
from app.services.item_matcher import item_matcher

logger = logging.getLogger(__name__)


class ProcurementService:
    """
    Core business logic for Module 1: Procurement & Goods Arrival.

    Confirmed responsibilities:
    - Accept a list of items (containing name and quantity) and create a Procurement record.
    - Create ProcurementItems belonging to that record.
    - Match arriving items with ItemMaster using ItemMatcher.
    - Persist all records atomically in a database transaction.

    Intentionally excluded (not confirmed by business):
    - Supplier validation or linkage.
    - Invoice, purchase order, truck, or date metadata.
    - Finance fields (prices, GST, totals).
    - Barcode, PDI, Inventory, Warehouse logic.
    - OCR pipeline details (OCR service converts documents to this structured format first).
    """

    def create_procurement(
        self, db: Session, data: ProcurementInput, current_user: User = None
    ) -> Procurement:
        """
        Atomically records a new procurement and its items.
        If any step fails, the transaction is rolled back.
        """
        try:
            # 1. Create the Procurement header
            procurement = procurement_repo.create_procurement(
                db=db,
                notes=data.notes,
            )

            # 2. Process each item in the procurement payload
            for index, line_item in enumerate(data.items, start=1):
                # Use the ItemMatcher to resolve the item name (exact match or immediate creation)
                item_master = item_matcher.resolve(db, line_item.item_name)

                # Link item_master and quantity to the ProcurementItem
                procurement_item = procurement_repo.create_item(
                    db=db,
                    procurement_id=procurement.id,
                    item_master_id=item_master.id,
                    quantity_received=line_item.quantity_received,
                    line_number=index,
                    notes=line_item.notes,
                )





            # Commit transaction atomically
            db.commit()
            logger.info("Successfully persisted procurement ID %d", procurement.id)
            return self.get_procurement(db, procurement.id)

        except Exception as e:
            db.rollback()
            logger.error("Failed to create procurement: %s. Rolled back.", str(e))
            raise e

    def get_procurement(self, db: Session, procurement_id: int) -> Procurement:
        from app.core.exceptions import EntityNotFoundException
        record = procurement_repo.get(db, id=procurement_id)
        if not record:
            raise EntityNotFoundException(f"Procurement {procurement_id} not found.")
        return record

    def get_all_procurements(self, db: Session, skip: int = 0, limit: int = 50) -> List[Procurement]:
        return procurement_repo.get_all(db, skip=skip, limit=limit)


procurement_service = ProcurementService()
