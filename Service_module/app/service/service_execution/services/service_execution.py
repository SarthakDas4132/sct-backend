from datetime import datetime
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.job_card import JobCard
from app.services.job_card import job_card_service
from app.repositories.job_card import job_card_repo
from app.material_issue.models.material_issue_slip import MaterialIssueSlip
from app.service.service_execution.schemas.service_execution import JobCardComplete

class ServiceExecutionService:
    @classmethod
    def arrived(cls, db: Session, job_card_id: UUID, admin_override: bool = False) -> JobCard:
        # Travel to Reached Customer
        return job_card_service.update_job_card_status(
            db, job_card_id=job_card_id, status_name="Reached Customer", admin_override=admin_override
        )

    @classmethod
    def start(cls, db: Session, job_card_id: UUID, admin_override: bool = False) -> JobCard:
        # Validate parts issued
        # We query the MaterialIssueSlip records associated with this JobCard
        slips = db.query(MaterialIssueSlip).filter(MaterialIssueSlip.job_card_id == job_card_id).all()
        
        # If slips exist, all must be Issued or Collected. Any draft/requested blocks starting service.
        for slip in slips:
            if slip.status not in ["Issued", "Collected", "Approved"]:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Cannot start service before parts are issued. Material slip {slip.slip_number} is in '{slip.status}' state."
                )

        job_card = job_card_repo.get(db, id=job_card_id)
        if not job_card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job Card not found."
            )

        job_card_service.check_closed_lock(job_card, admin_override)

        # Transition status
        job_card = job_card_service.update_job_card_status(
            db, job_card_id=job_card_id, status_name="Service Started", admin_override=admin_override
        )
        
        # Store started_at timestamp
        job_card.started_at = datetime.utcnow()
        db.add(job_card)
        db.commit()
        db.refresh(job_card)
        return job_card

    @classmethod
    def progress(cls, db: Session, job_card_id: UUID, admin_override: bool = False) -> JobCard:
        return job_card_service.update_job_card_status(
            db, job_card_id=job_card_id, status_name="Repair In Progress", admin_override=admin_override
        )

    @classmethod
    def complete(cls, db: Session, job_card_id: UUID, complete_in: JobCardComplete, admin_override: bool = False) -> JobCard:
        job_card = job_card_repo.get(db, id=job_card_id)
        if not job_card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Job Card not found."
            )

        job_card_service.check_closed_lock(job_card, admin_override)

        # "Cannot complete service before it has started."
        if job_card.status != "Repair In Progress" and not admin_override:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot complete service. Current status must be 'Repair In Progress' (is '{job_card.status}')."
            )

        # Transition status to Service Completed
        job_card = job_card_service.update_job_card_status(
            db, job_card_id=job_card_id, status_name="Service Completed", admin_override=admin_override
        )

        # Fill completion details
        job_card.work_performed = complete_in.work_performed
        job_card.mechanic_notes = complete_in.mechanic_remarks
        job_card.work_summary = complete_in.service_summary
        
        # Calculate duration
        if complete_in.actual_service_duration is not None:
            job_card.actual_service_duration = complete_in.actual_service_duration
        elif job_card.started_at:
            duration_sec = (job_card.completed_at - job_card.started_at).total_seconds()
            job_card.actual_service_duration = max(0.1, round(duration_sec / 3600.0, 2))
        else:
            job_card.actual_service_duration = 1.0  # default fallback

        db.add(job_card)
        db.commit()
        db.refresh(job_card)
        return job_card

service_execution_service = ServiceExecutionService()
