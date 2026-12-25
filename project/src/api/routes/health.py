"""
Health and System Status Endpoints
SIH26102 — Problem Statement SIH26102
"""

from fastapi import APIRouter, Depends
from ..config import settings
from ..models.common import HealthStatus, HealthDataStatus
from ..dependencies import get_work_repository, get_alert_repository
from ..repositories.work_repository import WorkRepository
from ..repositories.alert_repository import AlertRepository

router = APIRouter(prefix="/health", tags=["System Health"])


@router.get("", response_model=HealthStatus, summary="API Service Health Check")
def get_health() -> HealthStatus:
    """Returns basic service liveness and operational metadata."""
    return HealthStatus(
        status="ok",
        project=settings.PROJECT_ID,
        service=settings.APP_TITLE,
        phase=settings.PHASE,
        data_status="loaded"
    )


@router.get("/data", response_model=HealthDataStatus, summary="Analytical Data Census Health")
def get_data_health(
    work_repo: WorkRepository = Depends(get_work_repository),
    alert_repo: AlertRepository = Depends(get_alert_repository)
) -> HealthDataStatus:
    """Returns data coverage, total works census, alert volume, and snapshot metadata."""
    return HealthDataStatus(
        total_works=work_repo.count(),
        total_alerts=alert_repo.count_alerts(),
        total_evidence_records=alert_repo.count_evidence(),
        total_recommended_actions=alert_repo.count_actions(),
        priority_queue_size=alert_repo.count_priority(),
        insufficient_evidence_count=alert_repo.count_insufficient(),
        snapshot_date=settings.SNAPSHOT_DATE,
        status="ok",
        governance_note=settings.GOVERNANCE_NOTE
    )
