from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, ValidationError
from app.models.accessory import Accessory, AccessoryCategory, AccessoryLocation
from app.models.warehouse import Warehouse, WarehouseCompartment, WarehouseRack, WarehouseShelf, WarehouseZone
from app.schemas.accessory import AccessoryCategoryCreate, AccessoryCreate, AccessoryLocationCreate


class AccessoryService:
    @staticmethod
    def create_category(db: Session, payload: AccessoryCategoryCreate) -> AccessoryCategory:
        category = AccessoryCategory(name=payload.name, description=payload.description)
        db.add(category)
        db.commit()
        db.refresh(category)
        return category

    @staticmethod
    def list_categories(db: Session) -> list[AccessoryCategory]:
        return list(db.execute(select(AccessoryCategory).order_by(AccessoryCategory.id)).scalars().all())

    @staticmethod
    def create_accessory(db: Session, payload: AccessoryCreate) -> Accessory:
        category = db.get(AccessoryCategory, payload.category_id)
        if category is None:
            raise NotFoundError("Accessory category not found.")
        accessory = Accessory(
            category_id=payload.category_id,
            name=payload.name,
            code=payload.code,
            description=payload.description,
            price=payload.price,
            current_stock=payload.current_stock,
            is_active=payload.is_active,
        )
        db.add(accessory)
        db.commit()
        db.refresh(accessory)
        return accessory

    @staticmethod
    def list_accessories(db: Session) -> list[Accessory]:
        return list(db.execute(select(Accessory).order_by(Accessory.id)).scalars().all())

    @staticmethod
    def assign_location(db: Session, accessory_id: int, payload: AccessoryLocationCreate) -> AccessoryLocation:
        accessory = db.get(Accessory, accessory_id)
        if accessory is None:
            raise NotFoundError("Accessory not found.")
        if payload.warehouse_id:
            warehouse = db.get(Warehouse, payload.warehouse_id)
            if warehouse is None:
                raise NotFoundError("Warehouse not found.")
        if payload.zone_id:
            zone = db.get(WarehouseZone, payload.zone_id)
            if zone is None:
                raise NotFoundError("Warehouse zone not found.")
        if payload.rack_id:
            rack = db.get(WarehouseRack, payload.rack_id)
            if rack is None:
                raise NotFoundError("Warehouse rack not found.")
        if payload.shelf_id:
            shelf = db.get(WarehouseShelf, payload.shelf_id)
            if shelf is None:
                raise NotFoundError("Warehouse shelf not found.")
        if payload.compartment_id:
            compartment = db.get(WarehouseCompartment, payload.compartment_id)
            if compartment is None:
                raise NotFoundError("Warehouse compartment not found.")
        location = AccessoryLocation(
            accessory_id=accessory_id,
            warehouse_id=payload.warehouse_id,
            zone_id=payload.zone_id,
            rack_id=payload.rack_id,
            shelf_id=payload.shelf_id,
            compartment_id=payload.compartment_id,
            location_code=payload.location_code,
        )
        db.add(location)
        db.commit()
        db.refresh(location)
        return location
