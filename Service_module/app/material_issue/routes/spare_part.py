import uuid
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.material_issue.schemas.spare_part import SparePart
from app.material_issue.repositories.spare_part import spare_part_repo

router = APIRouter(prefix="/service/spare-parts", tags=["Spare Parts Catalog"])

@router.get("", response_model=List[SparePart])
def list_spare_parts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Retrieves the prototype catalogue of available spare parts.
    """
    return spare_part_repo.get_multi(db, skip=skip, limit=limit)

@router.get("/{id}", response_model=SparePart)
def get_spare_part(id: uuid.UUID, db: Session = Depends(get_db)):
    """
    Retrieves detailed info about a specific catalog spare part.
    """
    part = spare_part_repo.get(db, id=id)
    if not part:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Spare part {id} not found."
        )
    return part
