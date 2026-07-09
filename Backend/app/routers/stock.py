from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.stock import LowStockResponse, StockAddRequest, StockAddResponse
from app.services.inventory_service import InventoryService


router = APIRouter(prefix="/stock", tags=["Stock"])


@router.post("/add", response_model=StockAddResponse)
def add_stock(payload: StockAddRequest, db: Session = Depends(get_db)) -> StockAddResponse:
    product = InventoryService.add_stock(db, payload)
    return {"message": "Stock added successfully.", "product": product}


@router.get("/low", response_model=LowStockResponse)
def get_low_stock(db: Session = Depends(get_db)) -> LowStockResponse:
    products = InventoryService.get_low_stock_products(db)
    return {"count": len(products), "products": products}

