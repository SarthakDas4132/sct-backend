from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.material_issue.models.material_issue_item import MaterialIssueItem
from app.services.job_card import job_card_service
from app.service.parts_consumption.schemas.parts_consumption import PartsConsumptionUpdate

class PartsConsumptionService:
    @classmethod
    def record_consumption(
        cls, db: Session, *, slip_id: UUID, item_id: UUID, consumption_in: PartsConsumptionUpdate, admin_override: bool = False
    ) -> MaterialIssueItem:
        # Retrieve the slip and item
        slip = db.query(MaterialIssueSlip).filter(MaterialIssueSlip.id == slip_id).first()
        if not slip:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Material Issue Slip not found.")

        # Check job card lock (Completed or Closed)
        job_card = slip.job_card
        if job_card:
            job_card_service.check_closed_lock(job_card, admin_override)
            if job_card.status in ["Completed", "Service Completed"] and not admin_override:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot modify parts consumption after the service has been completed."
                )

        item = db.query(MaterialIssueItem).filter(
            MaterialIssueItem.id == item_id,
            MaterialIssueItem.slip_id == slip_id
        ).first()
        if not item:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Material Issue Item not found on this slip.")

        # Verify quantities sum equals issued quantity
        total_accounted = consumption_in.consumed_quantity + consumption_in.returned_quantity
        if abs(total_accounted - item.issued_quantity) > 1e-5:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid parts quantities. Consumed ({consumption_in.consumed_quantity}) + Returned ({consumption_in.returned_quantity}) must exactly equal Issued Quantity ({item.issued_quantity})."
            )

        # Update item
        item.consumed_quantity = consumption_in.consumed_quantity
        item.returned_quantity = consumption_in.returned_quantity
        if consumption_in.remarks:
            item.remarks = consumption_in.remarks

        db.add(item)
        db.commit()
        db.refresh(item)
        return item

parts_consumption_service = PartsConsumptionService()
