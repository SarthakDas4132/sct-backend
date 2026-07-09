import uuid
from datetime import datetime
from typing import Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.material_issue.models.material_issue_item import MaterialIssueItem
from app.material_issue.repositories.spare_part import spare_part_repo
from app.material_issue.repositories.material_issue import (
    material_issue_slip_repo,
    material_issue_item_repo,
)
from app.repositories.job_card import job_card_repo
from app.repositories.mechanic import mechanic_repo
from app.repositories.branch import branch_repo
from app.material_issue.schemas.material_issue import (
    MaterialIssueSlipCreate,
    MaterialIssueItemCreate,
    MaterialIssueItemUpdate,
    MaterialIssueSlipUpdate,
)

class MaterialIssueService:
    @classmethod
    def check_editable_state(cls, slip: MaterialIssueSlip):
        """
        Enforce that modifications (adding/editing/removing parts or details)
        are only permitted while the slip is in 'Draft' or 'Requested' state.
        """
        if slip.status not in ["Draft", "Requested"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Material Issue Slip is in '{slip.status}' state and cannot be modified."
            )

    @classmethod
    def update_total_items(cls, db: Session, slip: MaterialIssueSlip):
        """
        Helper method to count the number of unique spare parts in the slip/cart.
        """
        count = db.query(MaterialIssueItem).filter(MaterialIssueItem.slip_id == slip.id).count()
        slip.total_items = count
        db.add(slip)
        db.flush()

    @classmethod
    def create_slip(cls, db: Session, *, slip_in: MaterialIssueSlipCreate) -> MaterialIssueSlip:
        """
        Creates a new Material Issue Slip (defaults status to 'Draft').
        """
        # Validate existence of Job Card, Mechanic, and Branch
        job_card = job_card_repo.get(db, id=slip_in.job_card_id)
        if not job_card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job Card {slip_in.job_card_id} not found."
            )
        
        mechanic = mechanic_repo.get(db, id=slip_in.mechanic_id)
        if not mechanic:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Mechanic {slip_in.mechanic_id} not found."
            )
            
        branch = branch_repo.get(db, id=slip_in.branch_id)
        if not branch:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Branch {slip_in.branch_id} not found."
            )

        db_slip = MaterialIssueSlip(
            job_card_id=slip_in.job_card_id,
            mechanic_id=slip_in.mechanic_id,
            branch_id=slip_in.branch_id,
            status="Draft",
            total_items=0
        )
        db.add(db_slip)
        db.commit()
        db.refresh(db_slip)
        return db_slip

    @classmethod
    def add_item_to_slip(cls, db: Session, *, slip_id: uuid.UUID, item_in: MaterialIssueItemCreate) -> MaterialIssueItem:
        """
        Adds a spare part to the slip/cart. If the part already exists,
        its requested quantity is incremented instead of creating a duplicate row.
        """
        slip = material_issue_slip_repo.get(db, id=slip_id)
        if not slip:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Material Issue Slip {slip_id} not found."
            )

        # Enforce edit state lock
        cls.check_editable_state(slip)

        # Validate requested quantity
        if item_in.requested_quantity <= 0.0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Requested quantity must be greater than zero."
            )

        # Validate spare part catalog existence
        spare_part = spare_part_repo.get(db, id=item_in.inventory_item_id)
        if not spare_part:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Spare Part {item_in.inventory_item_id} not found."
            )

        # Check if item already exists in the slip (cart item merge rule)
        existing_item = material_issue_item_repo.get_by_slip_and_part(db, slip_id=slip_id, part_id=item_in.inventory_item_id)
        if existing_item:
            existing_item.requested_quantity += item_in.requested_quantity
            if item_in.remarks:
                existing_item.remarks = item_in.remarks
            db.add(existing_item)
            db.commit()
            db.refresh(existing_item)
            # Re-sync totals
            cls.update_total_items(db, slip)
            db.commit()
            return existing_item

        db_item = MaterialIssueItem(
            slip_id=slip_id,
            inventory_item_id=item_in.inventory_item_id,
            item_name=spare_part.name,
            requested_quantity=item_in.requested_quantity,
            remarks=item_in.remarks
        )
        db.add(db_item)
        db.flush()
        
        # Update slip totals
        cls.update_total_items(db, slip)
        db.commit()
        db.refresh(db_item)
        return db_item

    @classmethod
    def update_item_in_slip(
        cls, db: Session, *, slip_id: uuid.UUID, item_id: uuid.UUID, item_update: MaterialIssueItemUpdate
    ) -> MaterialIssueItem:
        """
        Updates the quantity/remarks of a specific item in the slip/cart.
        """
        slip = material_issue_slip_repo.get(db, id=slip_id)
        if not slip:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Material Issue Slip {slip_id} not found."
            )

        cls.check_editable_state(slip)

        if item_update.requested_quantity <= 0.0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Requested quantity must be greater than zero."
            )

        item = material_issue_item_repo.get(db, id=item_id)
        if not item or item.slip_id != slip_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Item {item_id} does not belong to Material Issue Slip {slip_id}."
            )

        item.requested_quantity = item_update.requested_quantity
        if item_update.remarks is not None:
            item.remarks = item_update.remarks
            
        db.add(item)
        db.commit()
        db.refresh(item)
        return item

    @classmethod
    def remove_item_from_slip(cls, db: Session, *, slip_id: uuid.UUID, item_id: uuid.UUID) -> MaterialIssueItem:
        """
        Deletes a spare part from the slip/cart.
        """
        slip = material_issue_slip_repo.get(db, id=slip_id)
        if not slip:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Material Issue Slip {slip_id} not found."
            )

        cls.check_editable_state(slip)

        item = material_issue_item_repo.get(db, id=item_id)
        if not item or item.slip_id != slip_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Item {item_id} does not belong to Material Issue Slip {slip_id}."
            )

        db.delete(item)
        db.flush()
        
        # Update slip totals
        cls.update_total_items(db, slip)
        db.commit()
        return item

    @classmethod
    def update_slip(cls, db: Session, *, slip_id: uuid.UUID, slip_update: MaterialIssueSlipUpdate) -> MaterialIssueSlip:
        """
        Updates slip status or details. Validates empty slips when transitioning from Draft to Requested.
        """
        slip = material_issue_slip_repo.get(db, id=slip_id)
        if not slip:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Material Issue Slip {slip_id} not found."
            )

        # If changing status to 'Requested'
        if slip_update.status == "Requested" and slip.status == "Draft":
            # Check that there is at least one part selected
            cls.update_total_items(db, slip)
            if slip.total_items == 0:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Cannot generate Material Issue Slip. No spare parts are selected."
                )

        # Enforce that slips cannot be modified if they move beyond Requested status (e.g. Approved/Issued)
        # (This allows status transitions, but blocks other modifications unless updating status).
        if slip_update.status is not None:
            # Validate valid state progression (Draft -> Requested -> Approved -> Issued -> Collected)
            allowed_next = {
                "Draft": ["Requested", "Cancelled"],
                "Requested": ["Approved", "Cancelled"],
                "Approved": ["Issued", "Cancelled"],
                "Issued": ["Collected"],
                "Collected": [],
                "Cancelled": []
            }
            current_allowed = allowed_next.get(slip.status, [])
            if slip_update.status != slip.status and slip_update.status not in current_allowed:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Invalid slip status transition from '{slip.status}' to '{slip_update.status}'."
                )
            
            slip.status = slip_update.status
            # If the slip is now marked as "Issued", we also update issued_quantity to match requested_quantity
            # as a clean mock integration helper for the frontend/inventory simulation.
            if slip.status == "Issued":
                for item in slip.items:
                    item.issued_quantity = item.requested_quantity
                    db.add(item)

        db.add(slip)
        db.commit()
        db.refresh(slip)
        return slip

    @classmethod
    def delete_slip(cls, db: Session, *, slip_id: uuid.UUID) -> MaterialIssueSlip:
        """
        Deletes a slip. Slips can only be deleted while in Draft status.
        """
        slip = material_issue_slip_repo.get(db, id=slip_id)
        if not slip:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Material Issue Slip {slip_id} not found."
            )

        if slip.status != "Draft":
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Slips can only be deleted while in 'Draft' status. Current status is '{slip.status}'."
            )

        db.delete(slip)
        db.commit()
        return slip

material_issue_service = MaterialIssueService()
