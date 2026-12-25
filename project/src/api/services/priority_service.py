"""
Priority Queue Service Layer for Phase 4A API
SIH26102 — Problem Statement SIH26102
"""

import math
import logging
from typing import Optional, List, Dict, Any

from ..models.common import PaginatedResponse, VALID_ALERT_SEVERITIES
from ..models.alert import AlertListItem
from ..repositories.alert_repository import AlertRepository

logger = logging.getLogger("PriorityService")


class PriorityService:
    """Business logic for accessing the top operational review queue."""

    def __init__(self, alert_repo: AlertRepository):
        self.alert_repo = alert_repo

    def list_priority(
        self,
        page: int = 1,
        page_size: int = 25,
        severity: Optional[str] = None,
        state: Optional[str] = None,
        district: Optional[str] = None,
        search: Optional[str] = None
    ) -> PaginatedResponse[AlertListItem]:
        """Filters, paginates, and returns priority queue items maintaining priority queue rank."""
        if severity and severity not in VALID_ALERT_SEVERITIES:
            raise ValueError(f"Invalid severity '{severity}'. Must be one of: {sorted(list(VALID_ALERT_SEVERITIES))}")
            
        items_raw, total = self.alert_repo.list_priority_queue(
            page=page,
            page_size=page_size,
            severity=severity,
            state=state,
            district=district,
            search=search
        )
        
        items = []
        for r in items_raw:
            items.append(AlertListItem(
                alert_id=str(r["alert_id"]),
                work_id=str(r["work_id"]),
                alert_severity=str(r.get("alert_severity", "CRITICAL_ALERT")),
                alert_type=str(r.get("alert_type", "MULTI_SIGNAL_ALERT")),
                risk_score=float(r.get("risk_score", 0.0)),
                risk_tier=str(r.get("risk_tier", "CRITICAL_REVIEW")),
                evidence_coverage=float(r.get("evidence_coverage", 100.0)),
                primary_driver=str(r.get("primary_driver", "NONE")),
                secondary_drivers=str(r.get("secondary_drivers", "NONE")),
                alert_summary=str(r.get("alert_summary", "")),
                temporal_status=str(r.get("temporal_status", "Concurrent monitoring evidence")),
                retrospective_flag=int(r.get("retrospective_flag", 0)),
                review_priority=str(r.get("review_priority", "P1_CRITICAL_MULTI_SIGNAL")),
                priority_rank=int(r.get("priority_rank", r.get("queue_rank", 0))),
                state=str(r.get("state", "Unknown")),
                district=str(r.get("district", "Unknown")),
                chamber=str(r.get("chamber")) if pd_notna(r.get("chamber")) else None,
                mp_name=str(r.get("mp_name")) if pd_notna(r.get("mp_name")) else None,
                work_title=str(r.get("work_title")) if pd_notna(r.get("work_title")) else None
            ))
            
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        
        return PaginatedResponse[AlertListItem](
            items=items,
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages
        )

    def get_top_priority(self, limit: int = 10) -> List[AlertListItem]:
        """Returns the highest priority queue records preserving rank."""
        clamped_limit = max(1, min(limit, 100))
        items_raw = self.alert_repo.get_top_priority(clamped_limit)
        
        items = []
        for r in items_raw:
            items.append(AlertListItem(
                alert_id=str(r["alert_id"]),
                work_id=str(r["work_id"]),
                alert_severity=str(r.get("alert_severity", "CRITICAL_ALERT")),
                alert_type=str(r.get("alert_type", "MULTI_SIGNAL_ALERT")),
                risk_score=float(r.get("risk_score", 0.0)),
                risk_tier=str(r.get("risk_tier", "CRITICAL_REVIEW")),
                evidence_coverage=float(r.get("evidence_coverage", 100.0)),
                primary_driver=str(r.get("primary_driver", "NONE")),
                secondary_drivers=str(r.get("secondary_drivers", "NONE")),
                alert_summary=str(r.get("alert_summary", "")),
                temporal_status=str(r.get("temporal_status", "Concurrent monitoring evidence")),
                retrospective_flag=int(r.get("retrospective_flag", 0)),
                review_priority=str(r.get("review_priority", "P1_CRITICAL_MULTI_SIGNAL")),
                priority_rank=int(r.get("priority_rank", r.get("queue_rank", 0))),
                state=str(r.get("state", "Unknown")),
                district=str(r.get("district", "Unknown")),
                chamber=str(r.get("chamber")) if pd_notna(r.get("chamber")) else None,
                mp_name=str(r.get("mp_name")) if pd_notna(r.get("mp_name")) else None,
                work_title=str(r.get("work_title")) if pd_notna(r.get("work_title")) else None
            ))
        return items


def pd_notna(val: Any) -> bool:
    if val is None:
        return False
    import pandas as pd
    return bool(pd.notna(val) and str(val).lower() != "nan" and str(val).strip() != "")
