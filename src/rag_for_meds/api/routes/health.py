from enum import StrEnum

from fastapi import APIRouter
from pydantic import BaseModel

from rag_for_meds import __version__

router = APIRouter(tags=["health"])


class HealthStatus(StrEnum):
    OK = "ok"
    ERROR = "error"


class HealthResponse(BaseModel):
    status: HealthStatus
    version: str


@router.get("/health")
def health() -> HealthResponse:
    return HealthResponse(
        status=HealthStatus.OK,
        version=__version__,
    )
