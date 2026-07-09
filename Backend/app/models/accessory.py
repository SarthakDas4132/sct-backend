from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class AccessoryCategory(Base):
    __tablename__ = "accessory_categories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    accessories = relationship("Accessory", back_populates="category", cascade="all, delete-orphan")


class Accessory(Base):
    __tablename__ = "accessories"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("accessory_categories.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    code: Mapped[str | None] = mapped_column(String(64), nullable=True, unique=True, index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    price: Mapped[Numeric] = mapped_column(Numeric(12, 2), nullable=False, default=0)
    current_stock: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    category = relationship("AccessoryCategory", back_populates="accessories")
    locations = relationship("AccessoryLocation", back_populates="accessory", cascade="all, delete-orphan")


class AccessoryLocation(Base):
    __tablename__ = "accessory_locations"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    accessory_id: Mapped[int] = mapped_column(ForeignKey("accessories.id", ondelete="CASCADE"), nullable=False, index=True)
    warehouse_id: Mapped[int | None] = mapped_column(ForeignKey("warehouses.id", ondelete="SET NULL"), nullable=True, index=True)
    zone_id: Mapped[int | None] = mapped_column(ForeignKey("warehouse_zones.id", ondelete="SET NULL"), nullable=True, index=True)
    rack_id: Mapped[int | None] = mapped_column(ForeignKey("warehouse_racks.id", ondelete="SET NULL"), nullable=True, index=True)
    shelf_id: Mapped[int | None] = mapped_column(ForeignKey("warehouse_shelves.id", ondelete="SET NULL"), nullable=True, index=True)
    compartment_id: Mapped[int | None] = mapped_column(ForeignKey("warehouse_compartments.id", ondelete="SET NULL"), nullable=True, index=True)
    location_code: Mapped[str | None] = mapped_column(String(64), nullable=True)

    accessory = relationship("Accessory", back_populates="locations")
    warehouse = relationship("Warehouse", back_populates="accessory_locations")
    zone = relationship("WarehouseZone", back_populates="accessory_locations")
    rack = relationship("WarehouseRack", back_populates="accessory_locations")
    shelf = relationship("WarehouseShelf", back_populates="accessory_locations")
    compartment = relationship("WarehouseCompartment", back_populates="accessory_locations")
