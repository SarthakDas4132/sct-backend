import uuid
from sqlalchemy.orm import Session
from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.material_issue.models.material_issue_item import MaterialIssueItem

class MaterialIssueSlipRepository:
    def get(self, db: Session, id: uuid.UUID) -> MaterialIssueSlip | None:
        return db.query(MaterialIssueSlip).filter(MaterialIssueSlip.id == id).first()

    def get_multi(self, db: Session, skip: int = 0, limit: int = 100) -> list[MaterialIssueSlip]:
        return db.query(MaterialIssueSlip).offset(skip).limit(limit).all()

    def get_by_job_card(self, db: Session, job_card_id: uuid.UUID) -> list[MaterialIssueSlip]:
        return db.query(MaterialIssueSlip).filter(MaterialIssueSlip.job_card_id == job_card_id).all()

class MaterialIssueItemRepository:
    def get(self, db: Session, id: uuid.UUID) -> MaterialIssueItem | None:
        return db.query(MaterialIssueItem).filter(MaterialIssueItem.id == id).first()

    def get_by_slip_and_part(self, db: Session, slip_id: uuid.UUID, part_id: uuid.UUID) -> MaterialIssueItem | None:
        return db.query(MaterialIssueItem).filter(
            MaterialIssueItem.slip_id == slip_id,
            MaterialIssueItem.inventory_item_id == part_id
        ).first()

material_issue_slip_repo = MaterialIssueSlipRepository()
material_issue_item_repo = MaterialIssueItemRepository()
