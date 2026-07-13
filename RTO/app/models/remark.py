from sqlalchemy import String, Integer, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin

class CaseRemark(Base, TimestampMixin):
    __tablename__ = "case_remarks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[str] = mapped_column(String(50), ForeignKey("registration_cases.id", ondelete="CASCADE"), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_by_user: Mapped[str] = mapped_column(String(100), nullable=False)

    # Relationships
    registration_case: Mapped["RegistrationCase"] = relationship("RegistrationCase", back_populates="remarks")
