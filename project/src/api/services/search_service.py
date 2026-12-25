"""
Search Service Layer for Phase 4A API
SIH26102 — Problem Statement SIH26102
"""

import logging
from typing import Dict, Any

from ..models.summary import SearchResult
from ..repositories.work_repository import WorkRepository
from ..repositories.alert_repository import AlertRepository

logger = logging.getLogger("SearchService")


class SearchService:
    """Business logic for bounded, safe multi-entity search queries."""

    def __init__(self, work_repo: WorkRepository, alert_repo: AlertRepository):
        self.work_repo = work_repo
        self.alert_repo = alert_repo

    def search(self, query: str, limit: int = 25) -> SearchResult:
        """Searches across works and alerts matching keyword."""
        q = query.strip()
        if not q:
            return SearchResult(
                query=query,
                total_works_found=0,
                total_alerts_found=0,
                works=[],
                alerts=[]
            )
            
        clamped_limit = max(1, min(limit, 50))
        matching_works = self.work_repo.search_works(q, limit=clamped_limit)
        matching_alerts = self.alert_repo.search_alerts(q, limit=clamped_limit)
        
        # Format concise work items
        formatted_works = []
        for w in matching_works:
            formatted_works.append({
                "work_id": w.get("work_id"),
                "friendly_id": w.get("friendly_id"),
                "display_code": w.get("display_code") or f"#{w.get('friendly_id', '')}",
                "work_title": w.get("work_title"),
                "state": w.get("state"),
                "district": w.get("district"),
                "chamber": w.get("chamber"),
                "mp_name": w.get("mp_name"),
                "risk_score": w.get("composite_risk_score"),
                "risk_tier": w.get("risk_tier"),
                "alert_status": w.get("alert_status")
            })
            
        # Format concise alert items
        formatted_alerts = []
        for a in matching_alerts:
            formatted_alerts.append({
                "alert_id": a.get("alert_id"),
                "work_id": a.get("work_id"),
                "alert_severity": a.get("alert_severity"),
                "alert_type": a.get("alert_type"),
                "risk_score": a.get("risk_score"),
                "alert_summary": a.get("alert_summary"),
                "state": a.get("state"),
                "district": a.get("district")
            })
            
        return SearchResult(
            query=q,
            total_works_found=len(formatted_works),
            total_alerts_found=len(formatted_alerts),
            works=formatted_works,
            alerts=formatted_alerts
        )
