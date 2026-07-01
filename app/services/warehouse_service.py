from datetime import datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError, ValidationError
from app.models.warehouse import (
    ProductLocation,
    Warehouse,
    WarehouseCompartment,
    WarehouseRack,
    WarehouseShelf,
    WarehouseZone,
)
from app.models.product import Product
from app.schemas.warehouse import (
    ProductLocationAssign,
    WarehouseCompartmentCreate,
    WarehouseCreate,
    WarehouseRackCreate,
    WarehouseShelfCreate,
    WarehouseZoneCreate,
)


class WarehouseService:
    @staticmethod
    def create_warehouse(db: Session, payload: WarehouseCreate) -> Warehouse:
        warehouse = Warehouse(code=payload.code, name=payload.name, address=payload.address, phone=payload.phone, email=payload.email, is_active=payload.is_active)
        db.add(warehouse)
        db.commit()
        db.refresh(warehouse)
        return warehouse

    @staticmethod
    def list_warehouses(db: Session) -> list[Warehouse]:
        return list(db.execute(select(Warehouse).order_by(Warehouse.id)).scalars().all())

    @staticmethod
    def get_warehouse(db: Session, warehouse_id: int) -> Warehouse:
        warehouse = db.get(Warehouse, warehouse_id)
        if warehouse is None:
            raise NotFoundError("Warehouse not found.")
        return warehouse

    @staticmethod
    def create_zone(db: Session, payload: WarehouseZoneCreate) -> WarehouseZone:
        WarehouseService.get_warehouse(db, payload.warehouse_id)
        zone = WarehouseZone(warehouse_id=payload.warehouse_id, code=payload.code, name=payload.name)
        db.add(zone)
        db.commit()
        db.refresh(zone)
        return zone

    @staticmethod
    def create_rack(db: Session, payload: WarehouseRackCreate) -> WarehouseRack:
        zone = db.get(WarehouseZone, payload.zone_id)
        if zone is None:
            raise NotFoundError("Zone not found.")
        rack = WarehouseRack(zone_id=payload.zone_id, code=payload.code, name=payload.name)
        db.add(rack)
        db.commit()
        db.refresh(rack)
        return rack

    @staticmethod
    def create_shelf(db: Session, payload: WarehouseShelfCreate) -> WarehouseShelf:
        rack = db.get(WarehouseRack, payload.rack_id)
        if rack is None:
            raise NotFoundError("Rack not found.")
        shelf = WarehouseShelf(rack_id=payload.rack_id, code=payload.code, name=payload.name)
        db.add(shelf)
        db.commit()
        db.refresh(shelf)
        return shelf

    @staticmethod
    def create_compartment(db: Session, payload: WarehouseCompartmentCreate) -> WarehouseCompartment:
        shelf = db.get(WarehouseShelf, payload.shelf_id)
        if shelf is None:
            raise NotFoundError("Shelf not found.")
        compartment = WarehouseCompartment(shelf_id=payload.shelf_id, code=payload.code, name=payload.name)
        db.add(compartment)
        db.commit()
        db.refresh(compartment)
        return compartment

    @staticmethod
    def assign_product_location(db: Session, product_id: int, payload: ProductLocationAssign) -> ProductLocation:
        product = db.get(Product, product_id)
        if product is None:
            raise NotFoundError("Product not found.")
        location = db.get(ProductLocation, product_id)
        if location is None:
            location = ProductLocation(product_id=product_id)
            db.add(location)
        location.warehouse_id = payload.warehouse_id
        location.zone_id = payload.zone_id
        location.rack_id = payload.rack_id
        location.shelf_id = payload.shelf_id
        location.compartment_id = payload.compartment_id
        location.location_code = WarehouseService._build_location_code(db, payload)
        db.commit()
        db.refresh(location)
        return location

    @staticmethod
    def _build_location_code(db: Session, payload: ProductLocationAssign) -> str:
        warehouse_code = db.get(Warehouse, payload.warehouse_id).code if payload.warehouse_id else "WH00"
        zone_code = db.get(WarehouseZone, payload.zone_id).code if payload.zone_id else "ZZ"
        rack_code = db.get(WarehouseRack, payload.rack_id).code if payload.rack_id else "R00"
        shelf_code = db.get(WarehouseShelf, payload.shelf_id).code if payload.shelf_id else "S00"
        compartment_code = db.get(WarehouseCompartment, payload.compartment_id).code if payload.compartment_id else "C00"
        return f"{warehouse_code}-{zone_code}-{rack_code}-{shelf_code}-{compartment_code}"

    @staticmethod
    def get_product_location(db: Session, product_id: int) -> ProductLocation:
        location = db.get(ProductLocation, product_id)
        if location is None:
            raise NotFoundError("Product location not found.")
        return location

    @staticmethod
    def search_product_location(db: Session, warehouse_id: int | None = None, zone_id: int | None = None, rack_id: int | None = None, shelf_id: int | None = None, compartment_id: int | None = None) -> list[ProductLocation]:
        query = select(ProductLocation)
        if warehouse_id is not None:
            query = query.where(ProductLocation.warehouse_id == warehouse_id)
        if zone_id is not None:
            query = query.where(ProductLocation.zone_id == zone_id)
        if rack_id is not None:
            query = query.where(ProductLocation.rack_id == rack_id)
        if shelf_id is not None:
            query = query.where(ProductLocation.shelf_id == shelf_id)
        if compartment_id is not None:
            query = query.where(ProductLocation.compartment_id == compartment_id)
        return list(db.execute(query.order_by(ProductLocation.assigned_at.desc())).scalars().all())

    @staticmethod
    def get_smart_warehouse_map(db: Session) -> list[dict]:
        warehouses = db.execute(select(Warehouse)).scalars().all()
        result: list[dict] = []
        for warehouse in warehouses:
            result.append({
                "warehouse": warehouse.name,
                "zones": [{"id": z.id, "name": z.name, "code": z.code, "racks": [{"id": r.id, "name": r.name, "code": r.code, "shelves": [{"id": s.id, "name": s.name, "code": s.code, "compartments": [{"id": c.id, "name": c.name, "code": c.code} for c in s.compartments]} for s in r.shelves]} for r in z.racks]} for z in warehouse.zones]
            })
        return result
