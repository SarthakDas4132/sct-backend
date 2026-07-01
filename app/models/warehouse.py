from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Warehouse(Base):
    __tablename__ = "warehouses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(50), nullable=True)
    email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="true")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    zones = relationship("WarehouseZone", back_populates="warehouse", cascade="all, delete-orphan")
    product_locations = relationship("ProductLocation", back_populates="warehouse", cascade="all, delete-orphan")
    accessory_locations = relationship("AccessoryLocation", back_populates="warehouse", cascade="all, delete-orphan")


class WarehouseZone(Base):
    __tablename__ = "warehouse_zones"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    warehouse_id: Mapped[int] = mapped_column(ForeignKey("warehouses.id", ondelete="CASCADE"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    warehouse = relationship("Warehouse", back_populates="zones")
    racks = relationship("WarehouseRack", back_populates="zone", cascade="all, delete-orphan")
    product_locations = relationship("ProductLocation", back_populates="zone", cascade="all, delete-orphan")
    accessory_locations = relationship("AccessoryLocation", back_populates="zone", cascade="all, delete-orphan")


class WarehouseRack(Base):
    __tablename__ = "warehouse_racks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    zone_id: Mapped[int] = mapped_column(ForeignKey("warehouse_zones.id", ondelete="CASCADE"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    zone = relationship("WarehouseZone", back_populates="racks")
    shelves = relationship("WarehouseShelf", back_populates="rack", cascade="all, delete-orphan")
    product_locations = relationship("ProductLocation", back_populates="rack", cascade="all, delete-orphan")
    accessory_locations = relationship("AccessoryLocation", back_populates="rack", cascade="all, delete-orphan")


class WarehouseShelf(Base):
    __tablename__ = "warehouse_shelves"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    rack_id: Mapped[int] = mapped_column(ForeignKey("warehouse_racks.id", ondelete="CASCADE"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    rack = relationship("WarehouseRack", back_populates="shelves")
    compartments = relationship("WarehouseCompartment", back_populates="shelf", cascade="all, delete-orphan")
    product_locations = relationship("ProductLocation", back_populates="shelf", cascade="all, delete-orphan")
    accessory_locations = relationship("AccessoryLocation", back_populates="shelf", cascade="all, delete-orphan")


class WarehouseCompartment(Base):
    __tablename__ = "warehouse_compartments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    shelf_id: Mapped[int] = mapped_column(ForeignKey("warehouse_shelves.id", ondelete="CASCADE"), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(32), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)

    shelf = relationship("WarehouseShelf", back_populates="compartments")
    product_locations = relationship("ProductLocation", back_populates="compartment", cascade="all, delete-orphan")
    accessory_locations = relationship("AccessoryLocation", back_populates="compartment", cascade="all, delete-orphan")


class ProductLocation(Base):
    __tablename__ = "product_locations"

    product_id: Mapped[int] = mapped_column(
        ForeignKey("products.id", ondelete="CASCADE"), primary_key=True, index=True
    )
    warehouse_id: Mapped[int | None] = mapped_column(ForeignKey("warehouses.id", ondelete="SET NULL"), nullable=True, index=True)
    zone_id: Mapped[int | None] = mapped_column(ForeignKey("warehouse_zones.id", ondelete="SET NULL"), nullable=True, index=True)
    rack_id: Mapped[int | None] = mapped_column(ForeignKey("warehouse_racks.id", ondelete="SET NULL"), nullable=True, index=True)
    shelf_id: Mapped[int | None] = mapped_column(ForeignKey("warehouse_shelves.id", ondelete="SET NULL"), nullable=True, index=True)
    compartment_id: Mapped[int | None] = mapped_column(ForeignKey("warehouse_compartments.id", ondelete="SET NULL"), nullable=True, index=True)
    location_code: Mapped[str | None] = mapped_column(String(64), nullable=True, index=True)
    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    product = relationship("Product", back_populates="product_location")
    warehouse = relationship("Warehouse", back_populates="product_locations")
    zone = relationship("WarehouseZone", back_populates="product_locations")
    rack = relationship("WarehouseRack", back_populates="product_locations")
    shelf = relationship("WarehouseShelf", back_populates="product_locations")
    compartment = relationship("WarehouseCompartment", back_populates="product_locations")
