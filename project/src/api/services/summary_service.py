"""
Summary Service Layer for Phase 4A API
SIH26102 — Problem Statement SIH26102
"""

import logging
from typing import Optional, List, Dict, Any

from ..models.summary import (
    OverviewSummary,
    StateSummaryItem,
    DistrictSummaryItem,
    AlertTypeSummaryItem
)
from ..repositories.summary_repository import SummaryRepository
from ..repositories.work_repository import WorkRepository
from ..repositories.alert_repository import AlertRepository

logger = logging.getLogger("SummaryService")


class SummaryService:
    """Business logic for computing and serving macroeconomic and geographic summaries."""

    def __init__(
        self,
        summary_repo: SummaryRepository,
        work_repo: WorkRepository,
        alert_repo: AlertRepository
    ):
        self.summary_repo = summary_repo
        self.work_repo = work_repo
        self.alert_repo = alert_repo

    def get_overview(self) -> OverviewSummary:
        """Returns macroeconomic portfolio KPIs."""
        total_works = self.work_repo.count()
        total_alerts = self.alert_repo.count_alerts()
        total_evidence = self.alert_repo.count_evidence()
        total_actions = self.alert_repo.count_actions()
        priority_size = self.alert_repo.count_priority()
        insufficient_count = self.alert_repo.count_insufficient()
        
        raw_overview = self.summary_repo.get_overview(
            total_works=total_works,
            total_alerts=total_alerts,
            total_evidence=total_evidence,
            total_actions=total_actions,
            priority_size=priority_size,
            insufficient_count=insufficient_count
        )
        return OverviewSummary(**raw_overview)

    def get_states(self) -> List[StateSummaryItem]:
        """Returns state-level aggregations across all 33 states/UTs."""
        raw_states = self.summary_repo.get_state_summaries()
        return [
            StateSummaryItem(
                state=str(s["state"]),
                total_scored_works=int(s.get("total_scored_works", 0)),
                total_alerts=int(s.get("total_alerts", 0)),
                critical_alerts=int(s.get("critical_alerts", 0)),
                high_alerts=int(s.get("high_alerts", 0)),
                medium_alerts=int(s.get("medium_alerts", 0)),
                low_alerts=int(s.get("low_alerts", 0)),
                informational_alerts=int(s.get("informational_alerts", 0)),
                multi_signal_alerts=int(s.get("multi_signal_alerts", 0)),
                insufficient_evidence_count=int(s.get("insufficient_evidence_count", 0)),
                mean_risk_score=float(s.get("mean_risk_score", 0.0))
            )
            for s in raw_states
        ]

    def get_districts(
        self,
        state: Optional[str] = None,
        severity: Optional[str] = None,
        risk_tier: Optional[str] = None
    ) -> List[DistrictSummaryItem]:
        """Returns district-level aggregations filtered by state or severity."""
        raw_districts = self.summary_repo.get_district_summaries(
            state=state,
            severity=severity,
            risk_tier=risk_tier
        )
        return [
            DistrictSummaryItem(
                state=str(d["state"]),
                district=str(d["district"]),
                total_scored_works=int(d.get("total_scored_works", 0)),
                total_alerts=int(d.get("total_alerts", 0)),
                critical_alerts=int(d.get("critical_alerts", 0)),
                high_alerts=int(d.get("high_alerts", 0)),
                medium_alerts=int(d.get("medium_alerts", 0)),
                low_alerts=int(d.get("low_alerts", 0)),
                informational_alerts=int(d.get("informational_alerts", 0)),
                multi_signal_alerts=int(d.get("multi_signal_alerts", 0)),
                insufficient_evidence_count=int(d.get("insufficient_evidence_count", 0)),
                mean_risk_score=float(d.get("mean_risk_score", 0.0))
            )
            for d in raw_districts
        ]

    def get_alert_types(self) -> List[AlertTypeSummaryItem]:
        """Returns cross-tabulation of counts and scores by alert type and severity."""
        raw_types = self.summary_repo.get_alert_type_summaries()
        return [
            AlertTypeSummaryItem(
                alert_type=str(t["alert_type"]),
                alert_severity=str(t["alert_severity"]),
                alert_count=int(t["alert_count"]),
                mean_risk_score=float(t["mean_risk_score"]),
                min_risk_score=float(t["min_risk_score"]),
                max_risk_score=float(t["max_risk_score"]),
                pct_of_alerts=float(t["pct_of_alerts"])
            )
            for t in raw_types
        ]
