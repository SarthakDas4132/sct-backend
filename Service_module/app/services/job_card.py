import logging
from datetime import datetime
from uuid import UUID
from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.job_card import JobCard
from app.models.job_card_part import JobCardPart
from app.models.job_card_attachment import JobCardAttachment
from app.models.job_card_timeline import JobCardTimeline
from app.repositories.job_card import (
    job_card_repo,
    job_card_part_repo,
    job_card_attachment_repo,
    job_card_timeline_repo,
)
from app.repositories.service_request import service_request_repo
from app.schemas.job_card import JobCardInspectionUpdate, JobCardPartCreate, JobCardUpdate

logger = logging.getLogger(__name__)

class JobCardService:
    ALLOWED_TRANSITIONS = {
        "Assigned": ["Travelling", "In Progress"],
        "Travelling": ["Reached Customer"],
        "Reached Customer": ["Service Started"],
        "Service Started": ["Repair In Progress"],
        "In Progress": ["Waiting For Parts", "Completed", "Service Completed"],
        "Repair In Progress": ["Waiting For Parts", "Service Completed"],
        "Waiting For Parts": ["Repair In Progress", "In Progress", "Travelling"],
        "Completed": ["Closed"],
        "Service Completed": ["Closed"],
        "Closed": [] # Terminal state
    }

    @classmethod
    def check_closed_lock(cls, job_card: JobCard, admin_override: bool = False):
        """
        Enforce read-only constraint for Closed job cards unless admin_override is enabled.
        """
        if job_card.status == "Closed" and not admin_override:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Closed job cards are read-only and cannot be modified."
            )

    @classmethod
    def add_timeline_event(cls, db: Session, job_card_id: UUID, event_name: str, notes: str = None) -> JobCardTimeline:
        """
        Helper method to log timeline audit trail events.
        """
        timeline_event = JobCardTimeline(
            job_card_id=job_card_id,
            event_name=event_name,
            timestamp=datetime.utcnow(),
            notes=notes
        )
        db.add(timeline_event)
        db.flush()
        return timeline_event

    @classmethod
    def update_job_card_status(
        cls, db: Session, *, job_card_id: UUID, status_name: str, admin_override: bool = False
    ) -> JobCard:
        """
        Updates the status of a Job Card and executes lifecycle transitions and timeline audits.
        """
        job_card = job_card_repo.get(db, id=job_card_id)
        if not job_card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job Card {job_card_id} not found."
            )

        current_status = job_card.status
        if current_status == status_name:
            return job_card # No-op

        # 1. Enforce Closed Lock
        cls.check_closed_lock(job_card, admin_override)

        # 2. Validate Transitions
        allowed_next_states = cls.ALLOWED_TRANSITIONS.get(current_status, [])
        if status_name not in allowed_next_states and not admin_override:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status transition from '{current_status}' to '{status_name}'."
            )

        # 3. Process Side Effects & Log Timeline Events
        if status_name == "Travelling":
            cls.add_timeline_event(db, job_card.id, "Travelling", "Mechanic is travelling to customer.")
            # Update mechanic status to Working
            mechanic = job_card.mechanic
            if mechanic and mechanic.current_status == "Available":
                mechanic.current_status = "Working"
                db.add(mechanic)
            # Update associated ServiceRequest status
            service_request = job_card.service_request
            if service_request:
                service_request.status = "In Progress"
                db.add(service_request)

        elif status_name == "Reached Customer":
            cls.add_timeline_event(db, job_card.id, "Reached Customer", "Mechanic reached customer location.")

        elif status_name == "Service Started":
            cls.add_timeline_event(db, job_card.id, "Service Started", "Tractor servicing started.")

        elif status_name == "Repair In Progress":
            cls.add_timeline_event(db, job_card.id, "Repair In Progress", "Tractor repairs are in progress.")

        elif status_name == "In Progress":
            if current_status == "Assigned":
                cls.add_timeline_event(db, job_card.id, "Mechanic Accepted", "Mechanic accepted job card assignment.")
                cls.add_timeline_event(db, job_card.id, "Inspection Started", "Initial tractor diagnostic inspection started.")
            elif current_status == "Waiting For Parts":
                cls.add_timeline_event(db, job_card.id, "Service Started", "Spare parts arrived. Servicing work resumed.")

            mechanic = job_card.mechanic
            if mechanic and mechanic.current_status == "Available":
                mechanic.current_status = "Working"
                db.add(mechanic)

            service_request = job_card.service_request
            if service_request:
                service_request.status = "In Progress"
                db.add(service_request)

        elif status_name == "Waiting For Parts":
            cls.add_timeline_event(db, job_card.id, "Waiting For Parts", "Servicing paused. Awaiting required spare parts.")
            service_request = job_card.service_request
            if service_request:
                service_request.status = "Waiting For Parts"
                db.add(service_request)

        elif status_name in ["Completed", "Service Completed"]:
            job_card.completed_at = datetime.utcnow()
            cls.add_timeline_event(db, job_card.id, "Service Completed", "Tractor servicing successfully completed.")
            
            mechanic = job_card.mechanic
            if mechanic:
                if mechanic.current_active_jobs > 0:
                    mechanic.current_active_jobs -= 1
                if mechanic.current_status == "Working":
                    mechanic.current_status = "Available"
                db.add(mechanic)

            service_request = job_card.service_request
            if service_request:
                service_request.status = "Completed"
                db.add(service_request)

        elif status_name == "Closed":
            cls.add_timeline_event(db, job_card.id, "Closed", "Job Card closed and archived.")
            service_request = job_card.service_request
            if service_request:
                service_request.status = "Closed"
                db.add(service_request)

        job_card.status = status_name
        db.add(job_card)
        db.commit()
        db.refresh(job_card)
        return job_card

    @classmethod
    def update_job_card_inspection(
        cls, db: Session, *, job_card_id: UUID, inspection_in: JobCardInspectionUpdate, admin_override: bool = False
    ) -> JobCard:
        """
        Fills out diagnostic inspection findings post-inspection and logs it.
        """
        job_card = job_card_repo.get(db, id=job_card_id)
        if not job_card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job Card {job_card_id} not found."
            )

        cls.check_closed_lock(job_card, admin_override)

        # Update inspection fields
        job_card.observed_problem = inspection_in.observed_problem
        job_card.diagnosis = inspection_in.diagnosis
        job_card.estimated_repair_time = inspection_in.estimated_repair_time
        job_card.service_type = inspection_in.service_type
        job_card.inspection_notes = inspection_in.inspection_notes

        # Log timeline event
        cls.add_timeline_event(
            db, job_card.id, "Inspection Completed", 
            f"Diagnosis: {inspection_in.diagnosis[:100]}. Estimated Repair: {inspection_in.estimated_repair_time} hrs."
        )

        db.add(job_card)
        db.commit()
        db.refresh(job_card)
        return job_card

    @classmethod
    def add_required_part(
        cls, db: Session, *, job_card_id: UUID, part_in: JobCardPartCreate, admin_override: bool = False
    ) -> JobCardPart:
        """
        Adds required spare parts to the job card. Quantity must be at least 1.
        """
        job_card = job_card_repo.get(db, id=job_card_id)
        if not job_card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job Card {job_card_id} not found."
            )

        cls.check_closed_lock(job_card, admin_override)

        if part_in.quantity_required < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Required parts quantity cannot be less than 1."
            )

        db_part = JobCardPart(
            job_card_id=job_card.id,
            item=part_in.item,
            quantity_required=part_in.quantity_required,
            remarks=part_in.remarks
        )
        db.add(db_part)
        
        # Log to timeline
        cls.add_timeline_event(
            db, job_card.id, "Waiting For Parts" if job_card.status == "Waiting For Parts" else "In Progress",
            f"Required Part Added: {part_in.item} (Qty: {part_in.quantity_required})."
        )
        
        db.commit()
        db.refresh(db_part)
        return db_part

    @classmethod
    def remove_required_part(
        cls, db: Session, *, job_card_id: UUID, part_id: UUID, admin_override: bool = False
    ) -> JobCardPart:
        """
        Removes a required part from the job card.
        """
        job_card = job_card_repo.get(db, id=job_card_id)
        if not job_card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job Card {job_card_id} not found."
            )

        cls.check_closed_lock(job_card, admin_override)

        part = job_card_part_repo.get_part_by_id(db, part_id=part_id)
        if not part or part.job_card_id != job_card_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Part {part_id} does not belong to Job Card {job_card_id}."
            )

        db.delete(part)
        
        # Log to timeline
        cls.add_timeline_event(
            db, job_card.id, job_card.status,
            f"Required Part Removed: {part.item}."
        )
        
        db.commit()
        return part

    @classmethod
    def add_attachment(
        cls, db: Session, *, job_card_id: UUID, file_path: str, file_name: str, attachment_type: str, admin_override: bool = False
    ) -> JobCardAttachment:
        """
        Registers an upload attachment reference.
        """
        job_card = job_card_repo.get(db, id=job_card_id)
        if not job_card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job Card {job_card_id} not found."
            )

        cls.check_closed_lock(job_card, admin_override)

        attachment = JobCardAttachment(
            job_card_id=job_card.id,
            file_path=file_path,
            file_name=file_name,
            attachment_type=attachment_type
        )
        db.add(attachment)
        
        # Log to timeline
        cls.add_timeline_event(
            db, job_card.id, job_card.status,
            f"Attachment Uploaded: {file_name} ({attachment_type})."
        )
        
        db.commit()
        db.refresh(attachment)
        return attachment

    @classmethod
    def update_job_card(
        cls, db: Session, *, job_card_id: UUID, job_card_update: JobCardUpdate, admin_override: bool = False
    ) -> JobCard:
        """
        Updates basic complaints lists or completion information.
        """
        job_card = job_card_repo.get(db, id=job_card_id)
        if not job_card:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Job Card {job_card_id} not found."
            )

        cls.check_closed_lock(job_card, admin_override)

        update_data = job_card_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(job_card, field, value)

        db.add(job_card)
        db.commit()
        db.refresh(job_card)
        return job_card

job_card_service = JobCardService()
