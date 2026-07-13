from sqlalchemy.orm import Session
from app.models.timeline import TimelineEvent

def log_timeline_event(
    db: Session, 
    case_id: str, 
    event_name: str, 
    description: str | None = None, 
    username: str | None = None
) -> TimelineEvent:
    event = TimelineEvent(
        case_id=case_id,
        event_name=event_name,
        description=description,
        created_by_user=username
    )
    db.add(event)
    db.commit()
    db.refresh(event)
    return event
