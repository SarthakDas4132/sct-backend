import logging
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload
from app.models.procurement import Procurement, ProcurementItem
from app.models.barcode import Barcode
from app.core.exceptions import EntityNotFoundException, DuplicateEntityException

logger = logging.getLogger(__name__)


class PdiService:
    def get_pdi_verification(self, db: Session, procurement_id: int) -> Procurement:
        """
        Retrieves procurement details, associated items, barcodes, and computed verification progress.
        """
        stmt = (
            select(Procurement)
            .options(
                joinedload(Procurement.items).joinedload(ProcurementItem.item_master),
                joinedload(Procurement.items).joinedload(ProcurementItem.barcodes)
            )
            .where(Procurement.id == procurement_id)
        )
        procurement = db.scalar(stmt)
        if not procurement:
            raise EntityNotFoundException(f"Procurement {procurement_id} not found.")

        # Compute progress
        expected = 0
        verified = 0
        pending = 0
        for item in procurement.items:
            for barcode in item.barcodes:
                expected += 1
                if barcode.status == "Verified":
                    verified += 1
                elif barcode.status == "Pending":
                    pending += 1

        procurement.progress = {
            "expected": expected,
            "verified": verified,
            "pending": pending
        }
        return procurement

    def get_pdi_summary(self, db: Session, procurement_id: int) -> dict:
        """
        Retrieves expected, verified, and pending barcode counts for a procurement.
        """
        proc = db.query(Procurement).filter(Procurement.id == procurement_id).first()
        if not proc:
            raise EntityNotFoundException(f"Procurement {procurement_id} not found.")

        barcodes = (
            db.query(Barcode)
            .join(ProcurementItem)
            .filter(ProcurementItem.procurement_id == procurement_id)
            .all()
        )
        expected = len(barcodes)
        verified = sum(1 for b in barcodes if b.status == "Verified")
        pending = sum(1 for b in barcodes if b.status == "Pending")

        return {
            "expected": expected,
            "verified": verified,
            "pending": pending
        }

    def scan_barcode(self, db: Session, barcode_str: str, status: str = "Verified") -> dict:
        """
        Scans a single barcode:
        - If not found: raises 404 (Barcode Not Found)
        - If already processed: raises 409 (Already Verified / Already Missing / Already Damaged)
        - Marks it with the scanned status and checks if procurement is fully complete.
        """
        if status not in ["Verified", "Missing", "Damaged"]:
            raise ValueError(f"Invalid barcode status: {status}")

        barcode = db.query(Barcode).filter(Barcode.barcode == barcode_str).first()
        if not barcode:
            raise EntityNotFoundException("Barcode Not Found")

        if barcode.status != "Pending":
            raise DuplicateEntityException(f"Already {barcode.status}")

        # Update barcode status
        barcode.status = status
        db.flush()

        # Find associated procurement and verify complete status
        procurement_item = barcode.procurement_item
        procurement_id = procurement_item.procurement_id

        all_barcodes = (
            db.query(Barcode)
            .join(ProcurementItem)
            .filter(ProcurementItem.procurement_id == procurement_id)
            .all()
        )

        total = len(all_barcodes)
        verified_count = sum(1 for b in all_barcodes if b.status == "Verified")
        pending_count = sum(1 for b in all_barcodes if b.status == "Pending")
        missing_count = sum(1 for b in all_barcodes if b.status == "Missing")
        damaged_count = sum(1 for b in all_barcodes if b.status == "Damaged")

        # Update procurement status
        procurement = db.query(Procurement).filter(Procurement.id == procurement_id).first()
        if procurement:
            if verified_count == total:
                procurement.status = "READY_FOR_INVENTORY"
            elif pending_count == 0 and (missing_count > 0 or damaged_count > 0):
                procurement.status = "Exception"
            else:
                procurement.status = "PDI_IN_PROGRESS"

        db.commit()
        logger.info("Successfully scanned and updated barcode %s to %s", barcode_str, status)
        return {"message": "Verified Successfully" if status == "Verified" else f"Scanned as {status}"}


pdi_service = PdiService()
