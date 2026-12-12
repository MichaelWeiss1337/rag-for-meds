from fastapi import APIRouter

from rag_for_meds.api.routes import health

api_router = APIRouter()
api_router.include_router(health.router)
