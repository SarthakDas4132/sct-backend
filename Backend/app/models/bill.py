from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Bill(Base):
    __tablename__ = "bills"
    __table_args__ = (
        CheckConstraint("total_amount >= 0", name="ck_bills_total_amount"),
        CheckConstraint("advance_payment >= 0", name="ck_bills_advance_payment"),
        CheckConstraint("down_payment >= 0", name="ck_bills_down_payment"),
        CheckConstraint("loan_amount >= 0", name="ck_bills_loan_amount"),
        CheckConstraint("paid_amount >= 0", name="ck_bills_paid_amount"),
        CheckConstraint("balance_amount >= 0", name="ck_bills_balance_amount"),
        CheckConstraint(
            "payment_method IN ('Cash', 'Loan', 'Loan / Finance', 'Loan / Finance Payment', 'UPI', 'Card', 'Bank Transfer', 'Advance', 'Advance Payment')",
            name="ck_bills_payment_method",
        ),
        CheckConstraint(
            "payment_status IN ('Pending', 'Partially Paid', 'Paid', 'Financed', 'Cancelled')",
            name="ck_bills_payment_status",
        ),
        Index("ix_bills_created_at", "created_at"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bill_number: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    customer_id: Mapped[int | None] = mapped_column(
        ForeignKey("customers.id", ondelete="SET NULL"), nullable=True, index=True
    )
    finance_company_id: Mapped[int | None] = mapped_column(
        ForeignKey("finance_companies.id", ondelete="SET NULL"), nullable=True, index=True
    )
    customer_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    total_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0, server_default="0")
    payment_method: Mapped[str] = mapped_column(String(50), nullable=False, default="Cash", server_default="Cash")
    payment_status: Mapped[str] = mapped_column(
        String(30), nullable=False, default="Pending", server_default="Pending"
    )
    payment_reference: Mapped[str | None] = mapped_column(String(128), nullable=True)
    finance_reference: Mapped[str | None] = mapped_column(String(128), nullable=True)
    finance_company_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    advance_payment: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=0, server_default="0"
    )
    down_payment: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=0, server_default="0"
    )
    loan_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0, server_default="0")
    paid_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False, default=0, server_default="0")
    balance_amount: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), nullable=False, default=0, server_default="0"
    )
    payment_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    customer = relationship("Customer", back_populates="bills")
    finance_company = relationship("FinanceCompany", back_populates="bills")
    quotations = relationship("Quotation", back_populates="converted_bill")
    items = relationship("BillItem", back_populates="bill", cascade="all, delete-orphan", lazy="selectin")
    warranties = relationship("Warranty", back_populates="bill", cascade="all, delete-orphan")
    customer_products = relationship("CustomerProduct", back_populates="bill", cascade="all, delete-orphan")
    emi_detail = relationship(
        "BillEMIDetail",
        back_populates="bill",
        cascade="all, delete-orphan",
        uselist=False,
    )


class FinanceCompany(Base):
    __tablename__ = "finance_companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    contact_person: Mapped[str | None] = mapped_column(String(255), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    bills = relationship("Bill", back_populates="finance_company")


class BillEMIDetail(Base):
    __tablename__ = "bill_emi_details"
    __table_args__ = (
        CheckConstraint("tenure_months > 0", name="ck_bill_emi_details_tenure_months"),
        CheckConstraint("emi_amount >= 0", name="ck_bill_emi_details_emi_amount"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    bill_id: Mapped[int] = mapped_column(
        ForeignKey("bills.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    tenure_months: Mapped[int] = mapped_column(Integer, nullable=False)
    emi_amount: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    first_emi_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    last_emi_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    remarks: Mapped[str | None] = mapped_column(Text, nullable=True)

    bill = relationship("Bill", back_populates="emi_detail")
