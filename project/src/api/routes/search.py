"""
Unified Multi-Entity Search Endpoint
SIH26102 — Problem Statement SIH26102
"""

from fastapi import APIRouter, Depends, Query
from ..models.summary import SearchResult
from ..dependencies import get_search_service
from ..services.search_service import SearchService

router = APIRouter(prefix="/search", tags=["Global Search"])


@router.get(
    "",
    response_model=SearchResult,
    summary="Safe Bounded Keyword Search across Works and Alerts"
)
def search_entities(
    q: str = Query(..., min_length=1, description="Keyword query to search across IDs, descriptions, MPs, districts"),
    limit: int = Query(25, ge=1, le=50, description="Maximum results per entity category (default 25, max 50)"),
    search_service: SearchService = Depends(get_search_service)
) -> SearchResult:
    """Executes safe, in-memory keyword matching returning categorized matching works and alerts."""
    return search_service.search(query=q, limit=limit)
