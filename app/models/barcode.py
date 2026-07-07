from typing import TYPE_CHECKING
from sqlalchemy import String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.procurement import ProcurementItem


class Barcode(Base, TimestampMixin):
    """
    Represents a single item unit's barcode.
    
    Fields:
    - id: primary key
    - barcode: unique barcode string
    - procurement_item_id: references the line item it came from
    - status: Pending, Verified
    """
    __tablename__ = "barcodes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    barcode: Mapped[str] = mapped_column(String(100), unique=True, index=True, nullable=False)
    procurement_item_id: Mapped[int] = mapped_column(ForeignKey("procurement_items.id"), index=True, nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="Pending", nullable=False)

    procurement_item: Mapped["ProcurementItem"] = relationship("ProcurementItem", back_populates="barcodes")
