from fastapi import APIRouter
from app.api.v1.endpoints import auth, suppliers, items, procurements, pdi

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["Authentication"])
api_router.include_router(suppliers.router, prefix="/suppliers", tags=["Suppliers"])
api_router.include_router(items.router, prefix="/items", tags=["Item Master"])
api_router.include_router(procurements.router, prefix="/procurements", tags=["Procurement & Goods Arrival"])
api_router.include_router(pdi.router, prefix="/pdi", tags=["PDI Verification"])
