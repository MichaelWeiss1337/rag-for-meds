from fastapi import APIRouter
from pydantic import BaseModel

from rag_for_meds import __version__
from rag_for_meds.api.schemas.health_status import HealthStatus

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: HealthStatus
    version: str


@router.get("/health")
def health() -> HealthResponse:
    return HealthResponse(
        status=HealthStatus.OK,
        version=__version__,
    )
