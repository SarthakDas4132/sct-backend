import uuid
from sqlalchemy.orm import Session
from app.material_issue.models.spare_part import SparePart

class SparePartRepository:
    def get(self, db: Session, id: uuid.UUID) -> SparePart | None:
        return db.query(SparePart).filter(SparePart.id == id).first()

    def get_multi(self, db: Session, skip: int = 0, limit: int = 100) -> list[SparePart]:
        return db.query(SparePart).offset(skip).limit(limit).all()

    def get_by_name(self, db: Session, name: str) -> SparePart | None:
        return db.query(SparePart).filter(SparePart.name == name).first()

spare_part_repo = SparePartRepository()
