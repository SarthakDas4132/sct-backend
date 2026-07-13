import uuid
from sqlalchemy import Column, String, Float, DateTime, Uuid, ForeignKey
from sqlalchemy.sql import func
from app.models.base import Base

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    invoice_number = Column(String, unique=True, nullable=False, index=True)
    job_card_id = Column(Uuid, ForeignKey("job_cards.id"), unique=True, nullable=False)
    customer_id = Column(Uuid, ForeignKey("customers.id"), nullable=False)
    mechanic_id = Column(Uuid, ForeignKey("mechanics.id"), nullable=False)
    branch_id = Column(Uuid, ForeignKey("branches.id"), nullable=False)
    service_date = Column(DateTime(timezone=True), nullable=False)

    parts_total = Column(Float, nullable=False, default=0.0)
    labour_total = Column(Float, nullable=False, default=0.0)
    inspection_charges = Column(Float, nullable=False, default=0.0)
    repair_charges = Column(Float, nullable=False, default=0.0)
    visiting_charges = Column(Float, nullable=False, default=0.0)
    other_charges = Column(Float, nullable=False, default=0.0)
    gst_amount = Column(Float, nullable=False, default=0.0)
    discount_amount = Column(Float, nullable=False, default=0.0)
    grand_total = Column(Float, nullable=False, default=0.0)

    payment_status = Column(String, nullable=False, default="Pending")  # Pending, Partial, Paid
    payment_mode = Column(String, nullable=True)  # Cash, UPI, Card, Cheque, Bank Transfer
    created_at = Column(DateTime(timezone=True), server_default=func.now())
