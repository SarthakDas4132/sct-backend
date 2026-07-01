from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class ServiceRecord(Base):
    __tablename__ = "service_records"
    __table_args__ = (
        CheckConstraint("service_charge >= 0", name="ck_service_records_service_charge"),
        CheckConstraint(
            "status IN ('Scheduled', 'In Progress', 'Completed', 'Cancelled')",
            name="ck_service_records_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"), nullable=False, index=True)
    customer_product_id: Mapped[int | None] = mapped_column(
        ForeignKey("customer_products.id", ondelete="SET NULL"), nullable=True, index=True
    )
    warranty_id: Mapped[int | None] = mapped_column(
        ForeignKey("warranties.id", ondelete="SET NULL"), nullable=True, index=True
    )
    warranty_claim_id: Mapped[int | None] = mapped_column(
        ForeignKey("warranty_claims.id", ondelete="SET NULL"), nullable=True, index=True
    )
    schedule_id: Mapped[int | None] = mapped_column(
        ForeignKey("service_schedules.id", ondelete="SET NULL"), nullable=True, index=True
    )
    job_card_number: Mapped[str | None] = mapped_column(String(64), nullable=True, unique=True, index=True)
    service_type: Mapped[str] = mapped_column(
        String(30), nullable=False, default="Paid Service", server_default="Paid Service"
    )
    service_date: Mapped[date] = mapped_column(Date, nullable=False)
    current_km: Mapped[int | None] = mapped_column(Integer, nullable=True)
    due_km: Mapped[int | None] = mapped_column(Integer, nullable=True)
    issue_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)
    spare_parts_used: Mapped[str | None] = mapped_column(Text, nullable=True)
    technician_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    service_charge: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=0, server_default="0"
    )
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="Completed", server_default="Completed"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    customer = relationship("Customer", back_populates="service_records")
    product = relationship("Product", back_populates="service_records")
    customer_product = relationship("CustomerProduct")
    warranty = relationship("Warranty")
    warranty_claim = relationship("WarrantyClaim", foreign_keys=[warranty_claim_id])
    schedule = relationship("ServiceSchedule", back_populates="service_records", foreign_keys=[schedule_id])
    warranty_claims = relationship(
        "WarrantyClaim",
        back_populates="service_record",
        foreign_keys="WarrantyClaim.service_record_id",
    )


class ServiceSchedule(Base):
    __tablename__ = "service_schedules"
    __table_args__ = (
        CheckConstraint("due_km >= 0", name="ck_service_schedules_due_km"),
        CheckConstraint(
            "status IN ('Scheduled', 'Completed', 'Cancelled', 'Overdue')",
            name="ck_service_schedules_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="RESTRICT"), nullable=False, index=True)
    customer_product_id: Mapped[int] = mapped_column(
        ForeignKey("customer_products.id", ondelete="CASCADE"), nullable=False, index=True
    )
    warranty_id: Mapped[int | None] = mapped_column(
        ForeignKey("warranties.id", ondelete="SET NULL"), nullable=True, index=True
    )
    schedule_label: Mapped[str] = mapped_column(String(50), nullable=False)
    service_type: Mapped[str] = mapped_column(String(30), nullable=False)
    sequence_number: Mapped[int] = mapped_column(Integer, nullable=False)
    due_km: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default="Scheduled", server_default="Scheduled"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    customer = relationship("Customer", back_populates="service_schedules")
    product = relationship("Product", back_populates="service_schedules")
    customer_product = relationship("CustomerProduct", back_populates="service_schedules")
    warranty = relationship("Warranty")
    service_records = relationship("ServiceRecord", back_populates="schedule")
