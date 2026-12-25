"""
Administrative Review Alerts & Evidence Endpoints
SIH26102 — Problem Statement SIH26102
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException, Path

from ..models.common import PaginatedResponse, ErrorResponse
from ..models.alert import AlertListItem, AlertDetail, EvidenceItem, ActionItem
from ..dependencies import get_alert_service
from ..services.alert_service import AlertService

router = APIRouter(prefix="/alerts", tags=["Administrative Alerts"])


@router.get(
    "",
    response_model=PaginatedResponse[AlertListItem],
    responses={400: {"model": ErrorResponse, "description": "Invalid filter parameter"}},
    summary="List Master Administrative Alerts with Filtering & Pagination"
)
def list_alerts(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(25, ge=1, le=100, description="Items per page (max 100)"),
    severity: Optional[str] = Query(None, description="Filter by alert severity (e.g. CRITICAL_ALERT, HIGH_ALERT)"),
    alert_type: Optional[str] = Query(None, description="Filter by alert category (e.g. MULTI_SIGNAL_ALERT, DELAY_ALERT)"),
    state: Optional[str] = Query(None, description="Filter by state name"),
    district: Optional[str] = Query(None, description="Filter by district name"),
    risk_tier: Optional[str] = Query(None, description="Filter by risk tier"),
    multi_signal: Optional[bool] = Query(None, description="Filter for multi-signal compounding alerts"),
    retrospective: Optional[bool] = Query(None, description="Filter by concurrent (false) vs retrospective (true) evidence"),
    search: Optional[str] = Query(None, description="Search across alert ID, work ID, summary, or geographic names"),
    alert_service: AlertService = Depends(get_alert_service)
) -> PaginatedResponse[AlertListItem]:
    """Retrieves paginated master review alerts ordered by deterministic priority rank."""
    try:
        return alert_service.list_alerts(
            page=page,
            page_size=page_size,
            severity=severity,
            alert_type=alert_type,
            state=state,
            district=district,
            risk_tier=risk_tier,
            multi_signal=multi_signal,
            retrospective=retrospective,
            search=search
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={"error": "INVALID_FILTER", "message": str(e)}
        )


@router.get(
    "/{alert_id}",
    response_model=AlertDetail,
    responses={404: {"model": ErrorResponse, "description": "Alert not found"}},
    summary="Get Complete Alert Details with Evidence and Actions"
)
def get_alert(
    alert_id: str = Path(..., description="Unique alert identifier (e.g. ALT_000001)"),
    alert_service: AlertService = Depends(get_alert_service)
) -> AlertDetail:
    """Retrieves complete alert record with nested supporting evidence, action directives, and work metadata."""
    detail = alert_service.get_alert_detail(alert_id)
    if not detail:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "ALERT_NOT_FOUND",
                "message": f"No alert found for alert_id '{alert_id}'."
            }
        )
    return detail


@router.get(
    "/{alert_id}/evidence",
    response_model=List[EvidenceItem],
    responses={404: {"model": ErrorResponse, "description": "Alert not found"}},
    summary="Get Itemized Supporting Evidence for an Alert"
)
def get_alert_evidence(
    alert_id: str = Path(..., description="Unique alert identifier"),
    alert_service: AlertService = Depends(get_alert_service)
) -> List[EvidenceItem]:
    """Returns granular evidence items supporting an alert, with observed metrics vs benchmarks."""
    evidence = alert_service.get_alert_evidence(alert_id)
    if evidence is None:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "ALERT_NOT_FOUND",
                "message": f"No alert found for alert_id '{alert_id}'."
            }
        )
    return evidence


@router.get(
    "/{alert_id}/actions",
    response_model=List[ActionItem],
    responses={404: {"model": ErrorResponse, "description": "Alert not found"}},
    summary="Get Recommended Administrative Actions for an Alert"
)
def get_alert_actions(
    alert_id: str = Path(..., description="Unique alert identifier"),
    alert_service: AlertService = Depends(get_alert_service)
) -> List[ActionItem]:
    """Returns assigned administrative review directives from controlled vocabulary with designated authorities."""
    actions = alert_service.get_alert_actions(alert_id)
    if actions is None:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "ALERT_NOT_FOUND",
                "message": f"No alert found for alert_id '{alert_id}'."
            }
        )
    return actions
