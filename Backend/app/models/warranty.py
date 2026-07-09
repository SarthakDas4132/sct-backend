from datetime import date, datetime

from sqlalchemy import CheckConstraint, Date, DateTime, ForeignKey, Index, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Warranty(Base):
    __tablename__ = "warranties"
    __table_args__ = (
        CheckConstraint("expiry_date > purchase_date", name="ck_warranties_dates"),
        CheckConstraint(
            "status IN ('Active', 'Expired', 'Claimed', 'Suspended', 'Cancelled', "
            "'active', 'expired', 'claimed', 'suspended', 'cancelled')",
            name="ck_warranties_status",
        ),
        Index("ix_warranties_customer_status", "customer_id", "status"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    warranty_number: Mapped[str | None] = mapped_column(String(32), unique=True, nullable=True, index=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id", ondelete="CASCADE"), nullable=False, index=True
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    customer_product_id: Mapped[int | None] = mapped_column(
        ForeignKey("customer_products.id", ondelete="SET NULL"), nullable=True, index=True
    )
    bill_id: Mapped[int | None] = mapped_column(
        ForeignKey("bills.id", ondelete="SET NULL"), nullable=True, index=True
    )
    purchase_date: Mapped[date] = mapped_column(Date, nullable=False)
    expiry_date: Mapped[date] = mapped_column(Date, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Active", server_default="Active")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    customer = relationship("Customer", back_populates="warranties")
    product = relationship("Product", back_populates="warranties")
    bill = relationship("Bill", back_populates="warranties")
    customer_product = relationship("CustomerProduct", back_populates="warranties")
    claims = relationship(
        "WarrantyClaim",
        back_populates="warranty",
        cascade="all, delete-orphan",
        order_by="WarrantyClaim.created_at.desc()",
    )
    documents = relationship(
        "WarrantyDocument",
        back_populates="warranty",
        cascade="all, delete-orphan",
        order_by="WarrantyDocument.uploaded_at.desc()",
    )


class WarrantyClaim(Base):
    __tablename__ = "warranty_claims"
    __table_args__ = (
        CheckConstraint(
            "status IN ('Pending', 'Approved', 'Rejected', 'pending', 'approved', 'rejected')",
            name="ck_warranty_claims_status",
        ),
        Index("ix_warranty_claims_customer_id", "customer_id"),
        Index("ix_warranty_claims_product_id", "product_id"),
        Index("ix_warranty_claims_warranty_id", "warranty_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    warranty_id: Mapped[int] = mapped_column(
        ForeignKey("warranties.id", ondelete="CASCADE"), nullable=False
    )
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id", ondelete="CASCADE"), nullable=False
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), nullable=False
    )
    service_record_id: Mapped[int | None] = mapped_column(
        ForeignKey("service_records.id", ondelete="SET NULL"), nullable=True
    )
    claim_date: Mapped[date] = mapped_column(Date, nullable=False, default=date.today)
    issue_description: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="Pending", server_default="Pending")
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    warranty = relationship("Warranty", back_populates="claims")
    customer = relationship("Customer")
    product = relationship("Product")
    service_record = relationship(
        "ServiceRecord",
        back_populates="warranty_claims",
        foreign_keys=[service_record_id],
    )


class WarrantyDocument(Base):
    __tablename__ = "warranty_documents"
    __table_args__ = (Index("ix_warranty_documents_warranty_id", "warranty_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    warranty_id: Mapped[int] = mapped_column(
        ForeignKey("warranties.id", ondelete="CASCADE"), nullable=False
    )
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    document_type: Mapped[str] = mapped_column(String(100), nullable=False)
    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    warranty = relationship("Warranty", back_populates="documents")


class CustomerProduct(Base):
    __tablename__ = "customer_products"
    __table_args__ = (
        Index("ix_customer_products_customer_id", "customer_id"),
        Index("ix_customer_products_product_id", "product_id"),
        Index("ix_customer_products_bill_id", "bill_id"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    customer_id: Mapped[int] = mapped_column(
        ForeignKey("customers.id", ondelete="CASCADE"), nullable=False
    )
    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="RESTRICT"), nullable=False
    )
    bill_id: Mapped[int | None] = mapped_column(
        ForeignKey("bills.id", ondelete="SET NULL"), nullable=True
    )
    bill_item_id: Mapped[int | None] = mapped_column(
        ForeignKey("bill_items.id", ondelete="SET NULL"), nullable=True, index=True
    )
    serial_number: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    engine_number: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    chassis_number: Mapped[str | None] = mapped_column(String(100), nullable=True, index=True)
    purchase_date: Mapped[date] = mapped_column(Date, nullable=False)

    customer = relationship("Customer", back_populates="customer_products")
    product = relationship("Product", back_populates="customer_products")
    bill = relationship("Bill", back_populates="customer_products")
    bill_item = relationship("BillItem", back_populates="customer_products")
    warranties = relationship("Warranty", back_populates="customer_product")
    service_schedules = relationship("ServiceSchedule", back_populates="customer_product")
