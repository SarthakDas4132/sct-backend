from typing import List, Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.schemas.item import ItemMasterCreate, ItemMasterResponse
from app.services.item_service import item_service
from app.models.user import User

router = APIRouter()


@router.post(
    "",
    response_model=ItemMasterResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Immediate Item Master Creation",
)
def create_item_master_entry(
    item_in: ItemMasterCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Allow the procurement executive to create a new Item Master entry immediately.
    No administrator approval is required.
    """
    return item_service.create_item(db, name=item_in.name)


@router.get(
    "",
    response_model=List[ItemMasterResponse],
    summary="List or Search Item Master",
)
def read_items(
    query: Optional[str] = Query(None, description="Search item by name"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve existing Item Master entries or search by name."""
    if query:
        return item_service.search_items(db, query=query)
    return item_service.get_items(db, skip=skip, limit=limit)


@router.get(
    "/{item_id}",
    response_model=ItemMasterResponse,
    summary="Get Item by ID",
)
def read_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve details of a specific Item Master entry."""
    return item_service.get_item(db, item_id=item_id)
