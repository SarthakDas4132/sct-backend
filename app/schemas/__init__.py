"""Pydantic schemas."""
from app.schemas.bill import BillCreate, BillRead
from app.schemas.customer import CustomerCreate, CustomerProfileRead, CustomerRead, CustomerUpdate
from app.schemas.product import ProductCreate, ProductRead, ProductUpdate
from app.schemas.service_record import ServiceRecordCreate, ServiceRecordRead
from app.schemas.stock import LowStockResponse, StockAddRequest, StockAddResponse
from app.schemas.warranty import WarrantyRead, WarrantyStatusRead

__all__ = [
    "BillCreate",
    "BillRead",
    "CustomerCreate",
    "CustomerProfileRead",
    "CustomerRead",
    "CustomerUpdate",
    "LowStockResponse",
    "ProductCreate",
    "ProductRead",
    "ProductUpdate",
    "ServiceRecordCreate",
    "ServiceRecordRead",
    "StockAddRequest",
    "StockAddResponse",
    "WarrantyRead",
    "WarrantyStatusRead",
]
