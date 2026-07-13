from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin

class TimelineEvent(Base, TimestampMixin):
    __tablename__ = "timeline_events"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[str] = mapped_column(String(50), ForeignKey("registration_cases.id", ondelete="CASCADE"), nullable=False)
    event_name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_by_user: Mapped[str | None] = mapped_column(String(100), nullable=True) # username of user performing action

    # Relationships
    registration_case: Mapped["RegistrationCase"] = relationship("RegistrationCase", back_populates="timeline_events")
