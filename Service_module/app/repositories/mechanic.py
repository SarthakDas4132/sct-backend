from typing import List
from uuid import UUID
from sqlalchemy.orm import Session
from app.repositories.base import BaseRepository
from app.models.mechanic import Mechanic

class MechanicRepository(BaseRepository[Mechanic]):
    def get_by_employee_code(self, db: Session, employee_code: str) -> Mechanic | None:
        return db.query(self.model).filter(self.model.employee_code == employee_code).first()

    def get_by_branch(self, db: Session, branch_id: UUID) -> List[Mechanic]:
        return db.query(self.model).filter(self.model.branch_id == branch_id).all()

    def get_available_by_branch(self, db: Session, branch_id: UUID) -> List[Mechanic]:
        # Filter: Status == 'Available'
        return (
            db.query(self.model)
            .filter(
                self.model.branch_id == branch_id,
                self.model.current_status == "Available"
            )
            .all()
        )

mechanic_repo = MechanicRepository(Mechanic)
