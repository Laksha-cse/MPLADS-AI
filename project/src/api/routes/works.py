"""
MPLADS Work Information Endpoints
SIH26102 — Problem Statement SIH26102
"""

from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException, Path

from ..models.common import PaginatedResponse, ErrorResponse
from ..models.work import WorkListItem, WorkDetail
from ..dependencies import get_work_service
from ..services.work_service import WorkService

router = APIRouter(prefix="/works", tags=["Works Information"])


@router.get(
    "",
    response_model=PaginatedResponse[WorkListItem],
    responses={400: {"model": ErrorResponse, "description": "Invalid filter parameter"}},
    summary="List MPLADS Works with Filtering & Pagination"
)
def list_works(
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(25, ge=1, le=100, description="Items per page (max 100)"),
    risk_tier: Optional[str] = Query(None, description="Filter by risk tier (e.g. CRITICAL_REVIEW, HIGH_REVIEW)"),
    state: Optional[str] = Query(None, description="Filter by state name"),
    district: Optional[str] = Query(None, description="Filter by district name"),
    chamber: Optional[str] = Query(None, description="Filter by chamber ('Lok Sabha' or 'Rajya Sabha')"),
    search: Optional[str] = Query(None, description="Keyword search across title, description, MP name, constituency"),
    work_service: WorkService = Depends(get_work_service)
) -> PaginatedResponse[WorkListItem]:
    """Retrieves paginated MPLADS work records with optional administrative and demographic filters."""
    try:
        return work_service.list_works(
            page=page,
            page_size=page_size,
            risk_tier=risk_tier,
            state=state,
            district=district,
            chamber=chamber,
            search=search
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail={"error": "INVALID_FILTER", "message": str(e)}
        )


@router.get(
    "/{work_id:path}",
    response_model=WorkDetail,
    responses={404: {"model": ErrorResponse, "description": "Work not found"}},
    summary="Get Detailed 360-Degree Work View by Work ID"
)
def get_work(
    work_id: str = Path(..., description="Unique MPLADS work ID or surrogate proposal ID"),
    work_service: WorkService = Depends(get_work_service)
) -> WorkDetail:
    """Retrieves complete work profile including demographic, budgetary, timeline, risk, and linked alerts/evidence."""
    detail = work_service.get_work_detail(work_id)
    if not detail:
        raise HTTPException(
            status_code=404,
            detail={
                "error": "WORK_NOT_FOUND",
                "message": f"No work found for work_id '{work_id}'."
            }
        )
    return detail
