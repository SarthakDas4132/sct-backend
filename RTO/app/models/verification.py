from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin

class DocumentVerification(Base, TimestampMixin):
    __tablename__ = "document_verifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[str] = mapped_column(String(50), ForeignKey("registration_cases.id", ondelete="CASCADE"), nullable=False)
    document_category: Mapped[str] = mapped_column(String(50), nullable=False) # CUSTOMER, VEHICLE, FINANCE, OTHER
    document_type: Mapped[str] = mapped_column(String(100), nullable=False) # Aadhaar, PAN, etc.
    status: Mapped[str] = mapped_column(String(50), nullable=False) # Verified, Rejected
    verified_by_user: Mapped[str] = mapped_column(String(100), nullable=False)
    remarks: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Relationships
    registration_case: Mapped["RegistrationCase"] = relationship("RegistrationCase", back_populates="verifications")
