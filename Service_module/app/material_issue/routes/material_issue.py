import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.material_issue.schemas.material_issue import (
    MaterialIssueSlip,
    MaterialIssueSlipCreate,
    MaterialIssueSlipUpdate,
    MaterialIssueItem,
    MaterialIssueItemCreate,
    MaterialIssueItemUpdate,
)
from app.material_issue.services.material_issue import material_issue_service
from app.material_issue.repositories.material_issue import material_issue_slip_repo

router = APIRouter(prefix="/material-slips", tags=["Material Issue Slips"])

# --- Slip Operations ---

@router.post("", response_model=MaterialIssueSlip, status_code=status.HTTP_201_CREATED)
def create_slip(slip_in: MaterialIssueSlipCreate, db: Session = Depends(get_db)):
    """
    Creates a new Material Issue Slip (Cart) in 'Draft' status.
    """
    return material_issue_service.create_slip(db, slip_in=slip_in)

@router.get("", response_model=List[MaterialIssueSlip])
def list_slips(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Lists all Material Issue Slips.
    """
    return material_issue_slip_repo.get_multi(db, skip=skip, limit=limit)

@router.get("/{id}", response_model=MaterialIssueSlip)
def get_slip(id: uuid.UUID, db: Session = Depends(get_db)):
    """
    Retrieves a specific Material Issue Slip along with its cart items list.
    """
    slip = material_issue_slip_repo.get(db, id=id)
    if not slip:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Material Issue Slip {id} not found."
        )
    return slip

@router.patch("/{id}", response_model=MaterialIssueSlip)
def update_slip(id: uuid.UUID, slip_update: MaterialIssueSlipUpdate, db: Session = Depends(get_db)):
    """
    Updates slip status (e.g. Draft -> Requested, Approved -> Issued).
    """
    return material_issue_service.update_slip(db, slip_id=id, slip_update=slip_update)

@router.delete("/{id}", response_model=MaterialIssueSlip)
def delete_slip(id: uuid.UUID, db: Session = Depends(get_db)):
    """
    Deletes a slip. Allowed only if in 'Draft' status.
    """
    return material_issue_service.delete_slip(db, slip_id=id)


# --- Cart Item Operations ---

@router.post("/{id}/items", response_model=MaterialIssueItem, status_code=status.HTTP_201_CREATED)
def add_item(id: uuid.UUID, item_in: MaterialIssueItemCreate, db: Session = Depends(get_db)):
    """
    Adds a spare part to the slip/cart. Merges quantities if the part is already added.
    """
    return material_issue_service.add_item_to_slip(db, slip_id=id, item_in=item_in)

@router.patch("/{id}/items/{item_id}", response_model=MaterialIssueItem)
def update_item(
    id: uuid.UUID, item_id: uuid.UUID, item_update: MaterialIssueItemUpdate, db: Session = Depends(get_db)
):
    """
    Updates the quantity or remarks for a specific item in the slip.
    """
    return material_issue_service.update_item_in_slip(db, slip_id=id, item_id=item_id, item_update=item_update)

@router.delete("/{id}/items/{item_id}", response_model=MaterialIssueItem)
def remove_item(id: uuid.UUID, item_id: uuid.UUID, db: Session = Depends(get_db)):
    """
    Removes a spare part from the slip/cart.
    """
    return material_issue_service.remove_item_from_slip(db, slip_id=id, item_id=item_id)
