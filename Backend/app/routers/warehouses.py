from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.accessory import AccessoryCategoryCreate, AccessoryCategoryRead, AccessoryCreate, AccessoryLocationCreate, AccessoryLocationRead, AccessoryRead
from app.schemas.inventory import InventoryReservationCreate, InventoryReservationRead, StockTransferCreate, StockTransferRead
from app.schemas.warehouse import (
    ProductLocationAssign,
    ProductLocationRead,
    WarehouseCompartmentCreate,
    WarehouseCompartmentRead,
    WarehouseCreate,
    WarehouseRackCreate,
    WarehouseRackRead,
    WarehouseRead,
    WarehouseShelfCreate,
    WarehouseShelfRead,
    WarehouseZoneCreate,
    WarehouseZoneRead,
)
from app.services.accessory_service import AccessoryService
from app.services.inventory_service import InventoryService
from app.services.warehouse_service import WarehouseService

router = APIRouter(prefix="/warehouse", tags=["Warehouse"])

@router.post("", response_model=WarehouseRead, status_code=status.HTTP_201_CREATED)
def create_warehouse(payload: WarehouseCreate, db: Session = Depends(get_db)) -> WarehouseRead:
    return WarehouseService.create_warehouse(db, payload)

@router.get("", response_model=list[WarehouseRead])
def list_warehouses(db: Session = Depends(get_db)) -> list[WarehouseRead]:
    return WarehouseService.list_warehouses(db)

@router.post("/zones", response_model=WarehouseZoneRead, status_code=status.HTTP_201_CREATED)
def create_zone(payload: WarehouseZoneCreate, db: Session = Depends(get_db)) -> WarehouseZoneRead:
    return WarehouseService.create_zone(db, payload)

@router.post("/racks", response_model=WarehouseRackRead, status_code=status.HTTP_201_CREATED)
def create_rack(payload: WarehouseRackCreate, db: Session = Depends(get_db)) -> WarehouseRackRead:
    return WarehouseService.create_rack(db, payload)

@router.post("/shelves", response_model=WarehouseShelfRead, status_code=status.HTTP_201_CREATED)
def create_shelf(payload: WarehouseShelfCreate, db: Session = Depends(get_db)) -> WarehouseShelfRead:
    return WarehouseService.create_shelf(db, payload)

@router.post("/compartments", response_model=WarehouseCompartmentRead, status_code=status.HTTP_201_CREATED)
def create_compartment(payload: WarehouseCompartmentCreate, db: Session = Depends(get_db)) -> WarehouseCompartmentRead:
    return WarehouseService.create_compartment(db, payload)

@router.post("/products/{product_id}/location", response_model=ProductLocationRead)
def assign_product_location(product_id: int, payload: ProductLocationAssign, db: Session = Depends(get_db)) -> ProductLocationRead:
    return WarehouseService.assign_product_location(db, product_id, payload)

@router.get("/map", response_model=list[dict])
def get_smart_warehouse_map(db: Session = Depends(get_db)):
    return WarehouseService.get_smart_warehouse_map(db)

@router.post("/transfers", response_model=StockTransferRead, status_code=status.HTTP_201_CREATED)
def create_stock_transfer(payload: StockTransferCreate, db: Session = Depends(get_db)) -> StockTransferRead:
    return InventoryService.create_stock_transfer(db, payload)

@router.get("/transfers", response_model=list[StockTransferRead])
def list_stock_transfers(db: Session = Depends(get_db)) -> list[StockTransferRead]:
    return InventoryService.list_stock_transfers(db)

@router.post("/reservations", response_model=InventoryReservationRead, status_code=status.HTTP_201_CREATED)
def create_reservation(payload: InventoryReservationCreate, db: Session = Depends(get_db)) -> InventoryReservationRead:
    return InventoryService.reserve_product(db, payload)

@router.get("/reservations", response_model=list[InventoryReservationRead])
def list_reservations(db: Session = Depends(get_db)) -> list[InventoryReservationRead]:
    return InventoryService.list_reservations(db)

@router.post("/accessory-categories", response_model=AccessoryCategoryRead, status_code=status.HTTP_201_CREATED)
def create_accessory_category(payload: AccessoryCategoryCreate, db: Session = Depends(get_db)) -> AccessoryCategoryRead:
    return AccessoryService.create_category(db, payload)

@router.get("/accessory-categories", response_model=list[AccessoryCategoryRead])
def list_accessory_categories(db: Session = Depends(get_db)) -> list[AccessoryCategoryRead]:
    return AccessoryService.list_categories(db)

@router.post("/accessories", response_model=AccessoryRead, status_code=status.HTTP_201_CREATED)
def create_accessory(payload: AccessoryCreate, db: Session = Depends(get_db)) -> AccessoryRead:
    return AccessoryService.create_accessory(db, payload)

@router.get("/accessories", response_model=list[AccessoryRead])
def list_accessories(db: Session = Depends(get_db)) -> list[AccessoryRead]:
    return AccessoryService.list_accessories(db)

@router.post("/accessories/{accessory_id}/location", response_model=AccessoryLocationRead, status_code=status.HTTP_201_CREATED)
def assign_accessory_location(accessory_id: int, payload: AccessoryLocationCreate, db: Session = Depends(get_db)) -> AccessoryLocationRead:
    return AccessoryService.assign_location(db, accessory_id, payload)
