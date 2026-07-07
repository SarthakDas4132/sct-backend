from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.core.database import Base, engine
from app.core.exceptions import (
    InsufficientStockError,
    InventoryError,
    InvoiceGenerationError,
    NotFoundError,
    QRCodeGenerationError,
    ValidationError,
    AuthenticationException,
    DuplicateEntityException,
    EntityNotFoundException,
    ProcurementValidationException,
)
from app.core.schema_sync import (
    sync_legacy_customer_schema,
    sync_legacy_product_schema,
    sync_legacy_warranty_schema,
)
from app.middleware.audit import AuditLogMiddleware
from app.models import accessory, audit_log, bill, bill_item, customer, customer_qr, inventory, notification, product, quotation, quotation_item, service_record, user, warehouse, warranty  # noqa: F401
from app.routers.audit_logs import router as audit_logs_router
from app.routers.bills import router as bills_router
from app.routers.customer_services import router as customer_services_router
from app.routers.customers import router as customers_router
from app.routers.dashboard import router as dashboard_router
from app.routers.notifications import router as notifications_router
from app.routers.products import router as products_router
from app.routers.quotations import router as quotations_router
from app.routers.warranties import router as warranties_router
from app.routers.services import router as services_router
from app.routers.stock import router as stock_router
from app.routers.warehouses import router as warehouses_router
from app.api.v1.router import api_router

Base.metadata.create_all(bind=engine)
sync_legacy_product_schema(engine)
sync_legacy_warranty_schema(engine)
sync_legacy_customer_schema(engine)
product_upload_dir = Path(settings.product_image_upload_dir)
product_upload_dir.mkdir(parents=True, exist_ok=True)
warranty_upload_dir = Path(settings.warranty_document_upload_dir)
warranty_upload_dir.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    version="1.0.0",
    description="FastAPI backend for inventory, billing, customers, warranty, service records and dashboard.",
)

if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.cors_origins == ["*"] else settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.add_middleware(AuditLogMiddleware)

app.mount("/uploads", StaticFiles(directory=str(product_upload_dir.parent)), name="uploads")


@app.exception_handler(NotFoundError)
def not_found_handler(_: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(ValidationError)
def validation_handler(_: Request, exc: ValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(InsufficientStockError)
def stock_handler(_: Request, exc: InsufficientStockError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(QRCodeGenerationError)
def qr_code_handler(_: Request, exc: QRCodeGenerationError) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": str(exc)})


@app.exception_handler(InvoiceGenerationError)
def invoice_generation_handler(_: Request, exc: InvoiceGenerationError) -> JSONResponse:
    return JSONResponse(status_code=500, content={"detail": str(exc)})


@app.exception_handler(InventoryError)
def inventory_handler(_: Request, exc: InventoryError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(EntityNotFoundException)
def entity_not_found_handler(_: Request, exc: EntityNotFoundException) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": exc.message})


@app.exception_handler(DuplicateEntityException)
def duplicate_entity_handler(_: Request, exc: DuplicateEntityException) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": exc.message})


@app.exception_handler(AuthenticationException)
def auth_exception_handler(_: Request, exc: AuthenticationException) -> JSONResponse:
    return JSONResponse(status_code=401, content={"detail": exc.message})


@app.exception_handler(ProcurementValidationException)
def procurement_validation_handler(_: Request, exc: ProcurementValidationException) -> JSONResponse:
    return JSONResponse(status_code=422, content={"detail": exc.message})


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Inventory & Billing System API"}


app.include_router(products_router)
app.include_router(stock_router)
app.include_router(warehouses_router)
app.include_router(bills_router)
app.include_router(quotations_router)
app.include_router(customers_router)
app.include_router(customer_services_router)
app.include_router(services_router)
app.include_router(warranties_router)
app.include_router(dashboard_router)
app.include_router(notifications_router)
app.include_router(audit_logs_router)
app.include_router(api_router, prefix="/api/v1")
