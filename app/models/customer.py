from datetime import datetime

from sqlalchemy import DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Customer(Base):
    __tablename__ = "customers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    mobile: Mapped[str] = mapped_column(String(20), unique=True, nullable=False, index=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    pincode: Mapped[str | None] = mapped_column(String(20), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    # passive_deletes=True — let DB handle SET NULL on bills, don't cascade in ORM
    bills = relationship("Bill", back_populates="customer", passive_deletes=True)
    quotations = relationship("Quotation", back_populates="customer", passive_deletes=True)
    warranties = relationship("Warranty", back_populates="customer", cascade="all, delete-orphan")
    service_records = relationship("ServiceRecord", back_populates="customer", cascade="all, delete-orphan")
    customer_products = relationship("CustomerProduct", back_populates="customer", cascade="all, delete-orphan")
    service_schedules = relationship("ServiceSchedule", back_populates="customer", cascade="all, delete-orphan")
    inventory_reservations = relationship("InventoryReservation", back_populates="customer", cascade="all, delete-orphan")
    notifications = relationship("Notification", back_populates="customer", passive_deletes=True)
    audit_logs = relationship("AuditLog", back_populates="customer", passive_deletes=True)
    qr = relationship(
        "CustomerQR",
        back_populates="customer",
        cascade="all, delete-orphan",
        uselist=False,
    )
