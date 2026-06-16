from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import Base, engine
from app.core.exceptions import InsufficientStockError, InventoryError, NotFoundError, ValidationError
from app.models import bill, bill_item, product  # noqa: F401 - registers models with Base
from app.routers.bills import router as bills_router
from app.routers.dashboard import router as dashboard_router
from app.routers.products import router as products_router
from app.routers.stock import router as stock_router


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    debug=settings.debug,
    version="1.0.0",
    description="FastAPI backend for inventory, stock, billing, invoice generation, and dashboard reporting.",
)

if settings.cors_origins:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"] if settings.cors_origins == ["*"] else settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )


@app.exception_handler(NotFoundError)
def not_found_exception_handler(_: Request, exc: NotFoundError) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(ValidationError)
def validation_exception_handler(_: Request, exc: ValidationError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.exception_handler(InsufficientStockError)
def stock_exception_handler(_: Request, exc: InsufficientStockError) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(InventoryError)
def inventory_exception_handler(_: Request, exc: InventoryError) -> JSONResponse:
    return JSONResponse(status_code=400, content={"detail": str(exc)})


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Inventory & Billing System API"}


app.include_router(products_router)
app.include_router(stock_router)
app.include_router(bills_router)
app.include_router(dashboard_router)
