from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List
from app.models.base import Base, TimestampMixin

class RegistrationCase(Base, TimestampMixin):
    __tablename__ = "registration_cases"

    id: Mapped[str] = mapped_column(String(50), primary_key=True, index=True)
    branch: Mapped[str] = mapped_column(String(50), nullable=False) # Junnar, Ambegaon, Parner
    case_type: Mapped[str] = mapped_column(String(20), nullable=False) # NEW, TRANSFER
    status: Mapped[str] = mapped_column(String(50), nullable=False, default="Pending Documents")

    # Relationships
    customer_parties: Mapped[List["CustomerDetails"]] = relationship(
        "CustomerDetails", back_populates="registration_case", cascade="all, delete-orphan"
    )
    tractor_details: Mapped["TractorDetails"] = relationship(
        "TractorDetails", back_populates="registration_case", uselist=False, cascade="all, delete-orphan"
    )
    customer_documents: Mapped[List["CustomerDocument"]] = relationship(
        "CustomerDocument", back_populates="registration_case", cascade="all, delete-orphan"
    )
    vehicle_documents: Mapped[List["VehicleDocument"]] = relationship(
        "VehicleDocument", back_populates="registration_case", cascade="all, delete-orphan"
    )
    timeline_events: Mapped[List["TimelineEvent"]] = relationship(
        "TimelineEvent", back_populates="registration_case", cascade="all, delete-orphan"
    )
    remarks: Mapped[List["CaseRemark"]] = relationship(
        "CaseRemark", back_populates="registration_case", cascade="all, delete-orphan"
    )
    verifications: Mapped[List["DocumentVerification"]] = relationship(
        "DocumentVerification", back_populates="registration_case", cascade="all, delete-orphan"
    )

class CustomerDetails(Base, TimestampMixin):
    __tablename__ = "customer_details"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[str] = mapped_column(String(50), ForeignKey("registration_cases.id", ondelete="CASCADE"), nullable=False)
    party_type: Mapped[str] = mapped_column(String(20), nullable=False) # CUSTOMER, BUYER, SELLER
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    mobile: Mapped[str] = mapped_column(String(20), nullable=False)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # Relationships
    registration_case: Mapped["RegistrationCase"] = relationship("RegistrationCase", back_populates="customer_parties")

class TractorDetails(Base, TimestampMixin):
    __tablename__ = "tractor_details"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    case_id: Mapped[str] = mapped_column(String(50), ForeignKey("registration_cases.id", ondelete="CASCADE"), nullable=False)
    registration_number: Mapped[str | None] = mapped_column(String(100), nullable=True)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    invoice_number: Mapped[str | None] = mapped_column(String(100), nullable=True)

    # Relationships
    registration_case: Mapped["RegistrationCase"] = relationship("RegistrationCase", back_populates="tractor_details")
