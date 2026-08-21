from fastapi import APIRouter
from .health import router as health_router
from .auth import router as auth_router
from .cases import router as cases_router
from .evidence import router as evidence_router
from .analysis import router as analysis_router
from .reports import router as reports_router

api_router = APIRouter(prefix="/api")

# Register sub-routers
api_router.include_router(health_router)
api_router.include_router(auth_router)
api_router.include_router(cases_router)
api_router.include_router(evidence_router)
api_router.include_router(analysis_router)
api_router.include_router(reports_router)
