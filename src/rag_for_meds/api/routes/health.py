from typing import Annotated

from fastapi import APIRouter, Depends, Response, status
from pydantic import BaseModel

from rag_for_meds import __version__
from rag_for_meds.api.dependencies import check_database
from rag_for_meds.api.schemas.health_status import HealthStatus

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: HealthStatus
    version: str
    checks: dict[str, HealthStatus]


@router.get(
    "/health",
    responses={503: {"model": HealthResponse, "description": "A dependency is unavailable"}},
)
async def health(
    response: Response,
    database: Annotated[HealthStatus, Depends(check_database)],
) -> HealthResponse:
    """Check the status of the system

    Includes the following checks:
    - Does the database respond to requests?

    Returns a HealthResponse which includes the overall result as well as the result of the single detailed checks.
    """

    # create detailed list of executed checks
    checks = {
        "database": database,
    }

    # summarize all checks
    healthy = all(result is HealthStatus.OK for result in checks.values())
    overall_health = HealthStatus.OK if healthy else HealthStatus.ERROR

    response.status_code = status.HTTP_200_OK if healthy else status.HTTP_503_SERVICE_UNAVAILABLE

    return HealthResponse(
        status=overall_health,
        version=__version__,
        checks=checks,
    )
