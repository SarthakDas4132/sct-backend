from datetime import datetime, time
from typing import List
from uuid import UUID
from sqlalchemy import and_
from sqlalchemy.orm import Session
from app.repositories.base import BaseRepository
from app.models.job_card import JobCard
from app.models.job_card_part import JobCardPart
from app.models.job_card_attachment import JobCardAttachment
from app.models.job_card_timeline import JobCardTimeline

class JobCardRepository(BaseRepository[JobCard]):
    def get_by_mechanic(self, db: Session, mechanic_id: UUID) -> List[JobCard]:
        return db.query(self.model).filter(self.model.mechanic_id == mechanic_id).all()

    def get_today_by_mechanic(self, db: Session, mechanic_id: UUID) -> List[JobCard]:
        today_start = datetime.combine(datetime.utcnow().date(), time.min)
        return (
            db.query(self.model)
            .filter(
                and_(
                    self.model.mechanic_id == mechanic_id,
                    self.model.created_at >= today_start
                )
            )
            .all()
        )

class JobCardPartRepository(BaseRepository[JobCardPart]):
    def get_by_job_card(self, db: Session, job_card_id: UUID) -> List[JobCardPart]:
        return db.query(self.model).filter(self.model.job_card_id == job_card_id).all()

    def get_part_by_id(self, db: Session, part_id: UUID) -> JobCardPart | None:
        return db.query(self.model).filter(self.model.id == part_id).first()

class JobCardAttachmentRepository(BaseRepository[JobCardAttachment]):
    def get_by_job_card(self, db: Session, job_card_id: UUID) -> List[JobCardAttachment]:
        return db.query(self.model).filter(self.model.job_card_id == job_card_id).all()

class JobCardTimelineRepository(BaseRepository[JobCardTimeline]):
    def get_by_job_card(self, db: Session, job_card_id: UUID) -> List[JobCardTimeline]:
        return db.query(self.model).filter(self.model.job_card_id == job_card_id).order_by(self.model.timestamp.asc()).all()

job_card_repo = JobCardRepository(JobCard)
job_card_part_repo = JobCardPartRepository(JobCardPart)
job_card_attachment_repo = JobCardAttachmentRepository(JobCardAttachment)
job_card_timeline_repo = JobCardTimelineRepository(JobCardTimeline)
