"""
Item Matcher — the single extensibility point for item resolution.

Current behaviour: exact name match.
Future: replace or extend with RapidFuzz fuzzy matching without
touching ProcurementService.
"""
import logging
from sqlalchemy.orm import Session
from app.models.item import ItemMaster
from app.repositories.item_repository import item_repo

logger = logging.getLogger(__name__)


class ItemMatcher:
    """
    Resolves an item name to an ItemMaster record.

    Strategy (MVP):
        1. Exact name match → return existing ItemMaster.
        2. No match found → create a new ItemMaster immediately.

    This class is the ONLY place in the codebase where item-resolution logic lives.
    Adding RapidFuzz, synonym tables, or ML-based matching means editing this file only.
    The ProcurementService and OCR pipeline do not need to change.

    IMPORTANT: All database operations here run within the caller's transaction.
    The caller is responsible for commit/rollback.
    """

    def resolve(self, db: Session, item_name: str) -> ItemMaster:
        """
        Resolve item_name → ItemMaster.

        Returns the existing record (exact match) or creates a new one
        within the caller's open transaction (no commit issued here).
        """
        item_name = item_name.strip()

        # Step 1: Exact match
        existing = item_repo.get_by_name(db, name=item_name)
        if existing:
            logger.debug("ItemMatcher: exact match found for '%s' (id=%d)", item_name, existing.id)
            return existing

        # Step 2: Not found — create immediately
        # Extension point: add fuzzy match candidates here before creating.
        logger.info("ItemMatcher: no match for '%s' — creating new ItemMaster", item_name)
        item = ItemMaster(name=item_name)
        db.add(item)
        db.flush()
        return item


item_matcher = ItemMatcher()
