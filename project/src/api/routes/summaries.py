"""
Portfolio Summaries & KPI Analytics Endpoints
SIH26102 — Problem Statement SIH26102
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Query

from ..models.summary import (
    OverviewSummary,
    StateSummaryItem,
    DistrictSummaryItem,
    AlertTypeSummaryItem
)
from ..dependencies import get_summary_service
from ..services.summary_service import SummaryService

router = APIRouter(prefix="/summary", tags=["Portfolio Summaries & KPIs"])


@router.get(
    "/overview",
    response_model=OverviewSummary,
    summary="Get Overall Portfolio Macro KPIs & Distribution Counts"
)
def get_overview_summary(
    summary_service: SummaryService = Depends(get_summary_service)
) -> OverviewSummary:
    """Returns top-level KPIs including total works, risk tiers, active alerts, and queue volumes."""
    return summary_service.get_overview()


@router.get(
    "/states",
    response_model=List[StateSummaryItem],
    summary="Get State-Level Alert Distributions across 33 States/UTs"
)
def get_state_summaries(
    summary_service: SummaryService = Depends(get_summary_service)
) -> List[StateSummaryItem]:
    """Returns state-by-state aggregation of total works, active alerts, severities, and average risk score."""
    return summary_service.get_states()


@router.get(
    "/districts",
    response_model=List[DistrictSummaryItem],
    summary="Get District-Level Alert Distributions across 488 Districts"
)
def get_district_summaries(
    state: Optional[str] = Query(None, description="Filter districts by state name"),
    severity: Optional[str] = Query(None, description="Filter districts with positive alert counts in severity"),
    risk_tier: Optional[str] = Query(None, description="Filter by risk tier"),
    summary_service: SummaryService = Depends(get_summary_service)
) -> List[DistrictSummaryItem]:
    """Returns granular district-by-district aggregations with optional state and severity filters."""
    return summary_service.get_districts(state=state, severity=severity, risk_tier=risk_tier)


@router.get(
    "/alert-types",
    response_model=List[AlertTypeSummaryItem],
    summary="Get Breakdown by Alert Type and Severity Category"
)
def get_alert_type_summaries(
    summary_service: SummaryService = Depends(get_summary_service)
) -> List[AlertTypeSummaryItem]:
    """Returns cross-tabulation of alert counts, shares, and score distributions by alert type."""
    return summary_service.get_alert_types()
