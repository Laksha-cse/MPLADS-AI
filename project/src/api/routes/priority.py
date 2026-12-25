"""
Priority Review Queue Endpoints
SIH26102 — Problem Statement SIH26102
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Query, HTTPException

from ..models.common import PaginatedResponse, ErrorResponse
from ..models.alert import AlertListItem
from ..dependencies import get_priority_service
from ..services.priority_service import PriorityService

router = APIRouter(prefix="/priority", tags=["Priority Review Queue"])


@router.get(
    "",
    response_model=PaginatedResponse[AlertListItem],
    responses={400: {"model": ErrorResponse, "description": "Invalid filter parameter"}},
    summary="List Operational Priority Review Queue (Top 500 Candidates)"
)
def list_priority(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(25, ge=1, le=100, description="Items per page (max 100)"),
    severity: Optional[str] = Query(None, description="Filter by severity (e.g. CRITICAL_ALERT, HIGH_ALERT)"),
    state: Optional[str] = Query(None, description="Filter by state"),
    district: Optional[str] = Query(None, description="Filter by district"),
    search: Optional[str] = Query(None, description="Search keyword"),
    priority_service: PriorityService = Depends(get_priority_service)
) -> PaginatedResponse[AlertListItem]:
    """Retrieves operational priority review queue ordered strictly by urgency rank (P1 -> P2 -> P3)."""
    try:
        return priority_service.list_priority(
            page=page,
            page_size=page_size,
            severity=severity,
            state=state,
            district=district,
            search=search
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={"error": "INVALID_FILTER", "message": str(e)}
        )


@router.get(
    "/top",
    response_model=List[AlertListItem],
    summary="Get Highest Priority Critical Review Candidates"
)
def get_top_priority(
    limit: int = Query(10, ge=1, le=100, description="Number of top records to return (default 10, max 100)"),
    priority_service: PriorityService = Depends(get_priority_service)
) -> List[AlertListItem]:
    """Returns top N urgent administrative candidates for immediate field inspection and review."""
    return priority_service.get_top_priority(limit=limit)
