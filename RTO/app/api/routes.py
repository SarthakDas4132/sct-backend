from fastapi import APIRouter
from app.api.endpoints.auth import router as auth_router
from app.api.endpoints.cases import router as cases_router
from app.api.endpoints.documents import router as docs_router
from app.api.endpoints.dashboard import router as dashboard_router

router = APIRouter()

router.include_router(auth_router, prefix="/auth", tags=["Authentication"])
router.include_router(cases_router, prefix="/cases", tags=["Registration Cases"])
router.include_router(docs_router, prefix="/documents", tags=["Document Checklist & Uploads"])
router.include_router(dashboard_router, prefix="/dashboard", tags=["Dashboard & Analytics"])
