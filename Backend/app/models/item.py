from typing import List, TYPE_CHECKING
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.procurement import ProcurementItem


class ItemMaster(Base, TimestampMixin):
    """
    Confirmed minimum Item Master schema per business specification.

    Fields: id, name, created_at, updated_at.
    Additional attributes (sku, category, unit_of_measure, brand, standard_price)
    will be added as nullable columns only when the business confirms them.
    Items are identified and deduplicated by name (exact match for MVP).
    """
    __tablename__ = "item_master"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)

    procurement_items: Mapped[List["ProcurementItem"]] = relationship(
        "ProcurementItem", back_populates="item_master"
    )
