"""
Alert Service Layer for Phase 4A API
SIH26102 — Problem Statement SIH26102
"""

import math
import logging
from typing import Optional, List, Dict, Any

from ..config import settings
from ..models.common import (
    PaginatedResponse,
    VALID_ALERT_SEVERITIES,
    VALID_ALERT_TYPES,
    VALID_RISK_TIERS
)
from ..models.alert import (
    AlertListItem,
    AlertDetail,
    EvidenceItem,
    ActionItem
)
from ..repositories.alert_repository import AlertRepository
from ..repositories.work_repository import WorkRepository

logger = logging.getLogger("AlertService")


class AlertService:
    """Business logic for querying and transforming administrative alerts and evidence."""

    def __init__(self, alert_repo: AlertRepository, work_repo: WorkRepository):
        self.alert_repo = alert_repo
        self.work_repo = work_repo

    def list_alerts(
        self,
        page: int = 1,
        page_size: int = 25,
        severity: Optional[str] = None,
        alert_type: Optional[str] = None,
        state: Optional[str] = None,
        district: Optional[str] = None,
        risk_tier: Optional[str] = None,
        multi_signal: Optional[bool] = None,
        retrospective: Optional[bool] = None,
        search: Optional[str] = None
    ) -> PaginatedResponse[AlertListItem]:
        """Filters, sorts, and paginates master alerts."""
        if severity and severity not in VALID_ALERT_SEVERITIES:
            raise ValueError(f"Invalid severity '{severity}'. Must be one of: {sorted(list(VALID_ALERT_SEVERITIES))}")
        if alert_type and alert_type not in VALID_ALERT_TYPES:
            raise ValueError(f"Invalid alert_type '{alert_type}'. Must be one of: {sorted(list(VALID_ALERT_TYPES))}")
        if risk_tier and risk_tier not in VALID_RISK_TIERS:
            raise ValueError(f"Invalid risk_tier '{risk_tier}'. Must be one of: {sorted(list(VALID_RISK_TIERS))}")
            
        items_raw, total = self.alert_repo.list_alerts(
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
        
        items = []
        for r in items_raw:
            items.append(AlertListItem(
                alert_id=str(r["alert_id"]),
                work_id=str(r["work_id"]),
                alert_severity=str(r.get("alert_severity", "LOW_ALERT")),
                alert_type=str(r.get("alert_type", "GENERAL_ANOMALY_ALERT")),
                risk_score=float(r.get("risk_score", 0.0)),
                risk_tier=str(r.get("risk_tier", "LOW_REVIEW")),
                evidence_coverage=float(r.get("evidence_coverage", 0.0)),
                primary_driver=str(r.get("primary_driver", "NONE")),
                secondary_drivers=str(r.get("secondary_drivers", "NONE")),
                alert_summary=str(r.get("alert_summary", "")),
                temporal_status=str(r.get("temporal_status", "Concurrent monitoring evidence")),
                retrospective_flag=int(r.get("retrospective_flag", 0)),
                review_priority=str(r.get("review_priority", "P5_LOW_REVIEW")),
                priority_rank=int(r.get("priority_rank", 0)),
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

    def get_alert_detail(self, alert_id: str) -> Optional[AlertDetail]:
        """Retrieves complete alert view including evidence items, actions, and work metadata."""
        r = self.alert_repo.get_alert_by_id(alert_id)
        if not r:
            return None
            
        work_id = str(r["work_id"])
        w_record = self.work_repo.get_by_id(work_id)
        
        # Build work_info summary dict
        work_info = None
        if w_record:
            work_info = {
                "work_id": w_record.get("work_id"),
                "work_title": w_record.get("work_title"),
                "state": w_record.get("state"),
                "district": w_record.get("district"),
                "chamber": w_record.get("chamber"),
                "constituency": w_record.get("constituency"),
                "mp_name": w_record.get("mp_name"),
                "work_category": w_record.get("work_category"),
                "sanction_amount": w_record.get("sanction_amount"),
                "total_expenditure_disbursed": w_record.get("total_expenditure_disbursed"),
                "current_work_status": w_record.get("current_work_status")
            }
            
        evidence_items_raw = self.alert_repo.get_evidence_for_alert(alert_id)
        evidence = [
            EvidenceItem(
                evidence_id=str(e.get("evidence_id", f"EVD_{idx+1}")),
                alert_id=str(e["alert_id"]),
                work_id=str(e["work_id"]),
                evidence_family=str(e["evidence_family"]),
                signal_name=str(e["signal_name"]),
                observed_value=str(e["observed_value"]),
                threshold_benchmark=str(e["threshold_benchmark"]),
                family_normalized_score=float(e.get("family_normalized_score", 0.0)),
                is_high_strength_signal=int(e.get("is_high_strength_signal", 0)),
                is_retrospective=int(e.get("is_retrospective", 0)),
                source_phase=str(e.get("source_phase", "Phase 3F")),
                evidence_context=str(e.get("evidence_context", ""))
            )
            for idx, e in enumerate(evidence_items_raw)
        ]
        
        action_items_raw = self.alert_repo.get_actions_for_alert(alert_id)
        actions = [
            ActionItem(
                alert_id=str(a["alert_id"]),
                work_id=str(a["work_id"]),
                action_code=str(a["action_code"]),
                action_description=str(a["action_description"]),
                action_priority=str(a.get("action_priority", "ROUTINE")),
                target_authority=str(a.get("target_authority", "District Authority")),
                evidence_basis=str(a.get("evidence_basis", ""))
            )
            for a in action_items_raw
        ]
        
        return AlertDetail(
            alert_id=str(r["alert_id"]),
            work_id=work_id,
            alert_severity=str(r.get("alert_severity", "LOW_ALERT")),
            alert_type=str(r.get("alert_type", "GENERAL_ANOMALY_ALERT")),
            risk_score=float(r.get("risk_score", 0.0)),
            risk_tier=str(r.get("risk_tier", "LOW_REVIEW")),
            evidence_coverage=float(r.get("evidence_coverage", 0.0)),
            primary_driver=str(r.get("primary_driver", "NONE")),
            secondary_drivers=str(r.get("secondary_drivers", "NONE")),
            evidence_family=str(r.get("evidence_family", "GENERAL")),
            evidence_description=str(r.get("evidence_description", "")),
            temporal_status=str(r.get("temporal_status", "Concurrent monitoring evidence")),
            recommended_action=str(r.get("recommended_action", "")),
            review_priority=str(r.get("review_priority", "P5_LOW_REVIEW")),
            priority_rank=int(r.get("priority_rank", 0)),
            alert_summary=str(r.get("alert_summary", "")),
            why_flagged=str(r.get("why_flagged", "")),
            evidence_explanation=str(r.get("evidence_explanation", "")),
            retrospective_flag=int(r.get("retrospective_flag", 0)),
            independent_high_signal_family_count=int(r.get("independent_high_signal_family_count", 0)),
            cross_signal_escalation_flag=int(r.get("cross_signal_escalation_flag", 0)),
            source_phase=str(r.get("source_phase", "Phase 3F")),
            generated_at=str(r.get("generated_at", settings.SNAPSHOT_DATE)),
            work_info=work_info,
            evidence=evidence,
            recommended_actions=actions,
            governance_note=settings.GOVERNANCE_NOTE
        )

    def get_alert_evidence(self, alert_id: str) -> Optional[List[EvidenceItem]]:
        """Retrieves itemized evidence items for an alert."""
        if not self.alert_repo.get_alert_by_id(alert_id):
            return None
        raw_list = self.alert_repo.get_evidence_for_alert(alert_id)
        return [
            EvidenceItem(
                evidence_id=str(e.get("evidence_id", f"EVD_{idx+1}")),
                alert_id=str(e["alert_id"]),
                work_id=str(e["work_id"]),
                evidence_family=str(e["evidence_family"]),
                signal_name=str(e["signal_name"]),
                observed_value=str(e["observed_value"]),
                threshold_benchmark=str(e["threshold_benchmark"]),
                family_normalized_score=float(e.get("family_normalized_score", 0.0)),
                is_high_strength_signal=int(e.get("is_high_strength_signal", 0)),
                is_retrospective=int(e.get("is_retrospective", 0)),
                source_phase=str(e.get("source_phase", "Phase 3F")),
                evidence_context=str(e.get("evidence_context", ""))
            )
            for idx, e in enumerate(raw_list)
        ]

    def get_alert_actions(self, alert_id: str) -> Optional[List[ActionItem]]:
        """Retrieves itemized administrative actions for an alert."""
        if not self.alert_repo.get_alert_by_id(alert_id):
            return None
        raw_list = self.alert_repo.get_actions_for_alert(alert_id)
        return [
            ActionItem(
                alert_id=str(a["alert_id"]),
                work_id=str(a["work_id"]),
                action_code=str(a["action_code"]),
                action_description=str(a["action_description"]),
                action_priority=str(a.get("action_priority", "ROUTINE")),
                target_authority=str(a.get("target_authority", "District Authority")),
                evidence_basis=str(a.get("evidence_basis", ""))
            )
            for a in raw_list
        ]


def pd_notna(val: Any) -> bool:
    if val is None:
        return False
    import pandas as pd
    return bool(pd.notna(val) and str(val).lower() != "nan" and str(val).strip() != "")
