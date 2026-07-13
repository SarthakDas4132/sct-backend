from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin

class CustomerDocument(Base, TimestampMixin):
    __tablename__ = "customer_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[str] = mapped_column(String(50), ForeignKey("registration_cases.id", ondelete="CASCADE"), nullable=False)
    party_type: Mapped[str] = mapped_column(String(20), nullable=False) # CUSTOMER, BUYER, SELLER
    document_type: Mapped[str] = mapped_column(String(100), nullable=False) # Aadhaar, PAN, Address Proof, Photo, Signature
    file_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="Pending") # Pending, Uploaded, Verified, Rejected, Missing
    remarks: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Relationships
    registration_case: Mapped["RegistrationCase"] = relationship("RegistrationCase", back_populates="customer_documents")

class VehicleDocument(Base, TimestampMixin):
    __tablename__ = "vehicle_documents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[str] = mapped_column(String(50), ForeignKey("registration_cases.id", ondelete="CASCADE"), nullable=False)
    document_type: Mapped[str] = mapped_column(String(100), nullable=False) # Invoice, Existing RC, Existing Insurance, Engine Details, Chassis Details, etc.
    file_path: Mapped[str | None] = mapped_column(String(500), nullable=True)
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="Pending") # Pending, Uploaded, Verified, Rejected, Missing
    remarks: Mapped[str | None] = mapped_column(String(500), nullable=True)

    # Relationships
    registration_case: Mapped["RegistrationCase"] = relationship("RegistrationCase", back_populates="vehicle_documents")
