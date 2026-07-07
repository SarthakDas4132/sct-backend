from fastapi import APIRouter, Body, Depends, File, Form, UploadFile, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.product import (
    ProductCreate,
    ProductDetailRead,
    ProductImageRead,
    ProductQRRead,
    ProductQRScanRequest,
    ProductRead,
    ProductSpecificationCreate,
    ProductSpecificationRead,
    ProductUpdate,
)
from app.services.inventory_service import InventoryService


router = APIRouter(prefix="/products", tags=["Products"])


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, db: Session = Depends(get_db)) -> ProductRead:
    return InventoryService.create_product(db, payload)


@router.get("", response_model=list[ProductRead])
def get_products(db: Session = Depends(get_db)) -> list[ProductRead]:
    return InventoryService.list_products(db)


@router.post("/scan-qr", response_model=ProductDetailRead)
def scan_product_qr(payload: ProductQRScanRequest, db: Session = Depends(get_db)) -> ProductDetailRead:
    return InventoryService.scan_product_qr(db, payload.qr_value)


@router.get("/by-qr/{qr_code}", response_model=ProductDetailRead)
def get_product_by_qr(qr_code: str, db: Session = Depends(get_db)) -> ProductDetailRead:
    return InventoryService.get_product_by_qr_code(db, qr_code)


@router.get("/{product_id}", response_model=ProductDetailRead)
def get_product(product_id: int, db: Session = Depends(get_db)) -> ProductDetailRead:
    return InventoryService.get_product_detail(db, product_id)


@router.put("/{product_id}", response_model=ProductRead)
def update_product(product_id: int, payload: ProductUpdate, db: Session = Depends(get_db)) -> ProductRead:
    return InventoryService.update_product(db, product_id, payload)


@router.delete("/{product_id}", response_model=ProductRead)
def delete_product(product_id: int, db: Session = Depends(get_db)) -> ProductRead:
    return InventoryService.delete_product(db, product_id)


@router.post("/{product_id}/images", response_model=list[ProductImageRead], status_code=status.HTTP_201_CREATED)
def upload_product_images(
    product_id: int,
    files: list[UploadFile] = File(..., description="One or more tractor product images."),
    is_primary: bool = Form(False, description="Mark the first uploaded image as the primary image."),
    db: Session = Depends(get_db),
) -> list[ProductImageRead]:
    return InventoryService.add_product_images(db, product_id, files, is_primary=is_primary)


@router.get("/{product_id}/images", response_model=list[ProductImageRead])
def get_product_images(product_id: int, db: Session = Depends(get_db)) -> list[ProductImageRead]:
    return InventoryService.list_product_images(db, product_id)


@router.post(
    "/{product_id}/specifications",
    response_model=ProductSpecificationRead,
    status_code=status.HTTP_201_CREATED,
)
def create_product_specification(
    product_id: int,
    payload: ProductSpecificationCreate,
    db: Session = Depends(get_db),
) -> ProductSpecificationRead:
    return InventoryService.add_product_specification(db, product_id, payload)


@router.get("/{product_id}/specifications", response_model=list[ProductSpecificationRead])
def get_product_specifications(
    product_id: int, db: Session = Depends(get_db)
) -> list[ProductSpecificationRead]:
    return InventoryService.list_product_specifications(db, product_id)


@router.post("/{product_id}/generate-qr", response_model=ProductQRRead)
def generate_product_qr(
    product_id: int,
    payload: dict[str, object] | None = Body(default=None),
    db: Session = Depends(get_db),
) -> ProductQRRead:
    del payload
    return InventoryService.generate_product_qr(db, product_id)


@router.get("/{product_id}/qr", response_model=ProductQRRead)
def get_product_qr(product_id: int, db: Session = Depends(get_db)) -> ProductQRRead:
    return InventoryService.get_product_qr(db, product_id)
