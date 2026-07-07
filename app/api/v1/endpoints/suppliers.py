from typing import List, Optional
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_current_user
from app.schemas.supplier import SupplierCreate, SupplierUpdate, SupplierResponse
from app.services.supplier_service import supplier_service
from app.models.user import User

router = APIRouter()


@router.post("", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED, summary="Create Supplier")
def create_supplier(
    supplier_in: SupplierCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Record a new supplier master entry."""
    return supplier_service.create_supplier(db, supplier_in=supplier_in)


@router.get("", response_model=List[SupplierResponse], summary="List or Search Suppliers")
def read_suppliers(
    query: Optional[str] = Query(None, description="Search supplier by name"),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve suppliers or search by name."""
    if query:
        return supplier_service.search_suppliers(db, query=query)
    return supplier_service.get_suppliers(db, skip=skip, limit=limit)


@router.get("/{supplier_id}", response_model=SupplierResponse, summary="Get Supplier by ID")
def read_supplier(
    supplier_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve details of a specific supplier."""
    return supplier_service.get_supplier(db, supplier_id=supplier_id)


@router.put("/{supplier_id}", response_model=SupplierResponse, summary="Update Supplier")
def update_supplier(
    supplier_id: int,
    supplier_in: SupplierUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update supplier details."""
    return supplier_service.update_supplier(db, supplier_id=supplier_id, supplier_in=supplier_in)
