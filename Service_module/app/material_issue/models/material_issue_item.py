import uuid
from sqlalchemy import Column, String, Float, Uuid, ForeignKey
from sqlalchemy.orm import relationship
from app.models.base import Base

class MaterialIssueItem(Base):
    __tablename__ = "material_issue_items"

    id = Column(Uuid, primary_key=True, default=uuid.uuid4)
    slip_id = Column(Uuid, ForeignKey("material_issue_slips.id", ondelete="CASCADE"), nullable=False)
    inventory_item_id = Column(Uuid, ForeignKey("spare_parts.id"), nullable=False)
    item_name = Column(String, nullable=False)
    requested_quantity = Column(Float, nullable=False, default=0.0)
    issued_quantity = Column(Float, nullable=False, default=0.0)
    returned_quantity = Column(Float, nullable=False, default=0.0)
    consumed_quantity = Column(Float, nullable=False, default=0.0)
    remarks = Column(String, nullable=True)

    # Relationships
    slip = relationship("MaterialIssueSlip", back_populates="items")
    spare_part = relationship("SparePart", backref="slip_items")
