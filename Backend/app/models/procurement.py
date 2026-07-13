from datetime import datetime
from typing import List, Optional, TYPE_CHECKING
from sqlalchemy import Text, DateTime, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.item import ItemMaster
    from app.models.barcode import Barcode


class Procurement(Base, TimestampMixin):
    """
    Represents a Procurement event – the act of recording goods arrival.

    Only confirmed fields are stored here. Metadata such as supplier, invoice number,
    purchase order, received date, and status are intentionally excluded until
    the business workflow explicitly requires them.

    The architecture is designed so these fields can be added as nullable columns
    in future iterations without any structural change.
    """
    __tablename__ = "procurements"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(String(50), default="PDI_IN_PROGRESS", server_default="PDI_IN_PROGRESS", nullable=False)

    items: Mapped[List["ProcurementItem"]] = relationship(
        "ProcurementItem", back_populates="procurement", cascade="all, delete-orphan"
    )


class ProcurementItem(Base, TimestampMixin):
    """
    A single item line belonging to a Procurement.

    Confirmed fields: item_master_id, quantity_received.
    Finance fields (unit_price, total, GST), batch tracking,
    and any other unconfirmed fields are excluded.
    """
    __tablename__ = "procurement_items"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    procurement_id: Mapped[int] = mapped_column(ForeignKey("procurements.id"), index=True, nullable=False)
    item_master_id: Mapped[int] = mapped_column(ForeignKey("item_master.id"), index=True, nullable=False)
    quantity_received: Mapped[int] = mapped_column(nullable=False)
    line_number: Mapped[int] = mapped_column(nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    procurement: Mapped["Procurement"] = relationship("Procurement", back_populates="items")
    item_master: Mapped["ItemMaster"] = relationship("ItemMaster", back_populates="procurement_items")
    barcodes: Mapped[List["Barcode"]] = relationship("Barcode", back_populates="procurement_item", cascade="all, delete-orphan")
