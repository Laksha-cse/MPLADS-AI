"""
Work Service Layer for Phase 4A API
SIH26102 — Problem Statement SIH26102
"""

import math
import logging
from typing import Optional, List, Dict, Any

from ..config import settings
from ..models.common import PaginatedResponse, VALID_RISK_TIERS, VALID_CHAMBERS
from ..models.work import (
    WorkListItem,
    WorkBasicInfo,
    WorkFinancialInfo,
    WorkLifecycleInfo,
    WorkRiskInfo,
    WorkDetail
)
from ..repositories.work_repository import WorkRepository
from ..repositories.alert_repository import AlertRepository

logger = logging.getLogger("WorkService")


class WorkService:
    """Business logic for querying and transforming MPLADS work entities."""

    def __init__(self, work_repo: WorkRepository, alert_repo: AlertRepository):
        self.work_repo = work_repo
        self.alert_repo = alert_repo

    def list_works(
        self,
        page: int = 1,
        page_size: int = 25,
        risk_tier: Optional[str] = None,
        state: Optional[str] = None,
        district: Optional[str] = None,
        chamber: Optional[str] = None,
        search: Optional[str] = None
    ) -> PaginatedResponse[WorkListItem]:
        """Validates query parameters, filters works, and returns paginated response."""
        # Validate filters
        if risk_tier and risk_tier not in VALID_RISK_TIERS:
            raise ValueError(f"Invalid risk_tier '{risk_tier}'. Must be one of: {sorted(list(VALID_RISK_TIERS))}")
        if chamber and chamber not in VALID_CHAMBERS:
            raise ValueError(f"Invalid chamber '{chamber}'. Must be one of: {sorted(list(VALID_CHAMBERS))}")
            
        items_raw, total = self.work_repo.list_works(
            page=page,
            page_size=page_size,
            risk_tier=risk_tier,
            state=state,
            district=district,
            chamber=chamber,
            search=search
        )
        
        items = []
        for r in items_raw:
            items.append(WorkListItem(
                work_id=str(r["work_id"]),
                work_title=r.get("work_title") if pd_notna(r.get("work_title")) else None,
                work_description=r.get("work_description") if pd_notna(r.get("work_description")) else None,
                state=str(r.get("state", "Unknown")),
                district=str(r.get("district", "Unknown")),
                chamber=str(r.get("chamber")) if pd_notna(r.get("chamber")) else None,
                constituency=str(r.get("constituency")) if pd_notna(r.get("constituency")) else None,
                mp_name=str(r.get("mp_name")) if pd_notna(r.get("mp_name")) else None,
                work_category=str(r.get("work_category")) if pd_notna(r.get("work_category")) else None,
                recommended_amount=float(r["recommended_amount"]) if pd_notna(r.get("recommended_amount")) else None,
                sanction_amount=float(r["sanction_amount"]) if pd_notna(r.get("sanction_amount")) else None,
                total_expenditure_disbursed=float(r["total_expenditure_disbursed"]) if pd_notna(r.get("total_expenditure_disbursed")) else None,
                risk_score=float(r.get("composite_risk_score", 0.0)),
                risk_tier=str(r.get("risk_tier", "STANDARD_REVIEW")),
                evidence_coverage=float(r.get("evidence_coverage_score", 0.0)),
                primary_risk_driver=str(r.get("primary_risk_driver")) if pd_notna(r.get("primary_risk_driver")) else None,
                alert_status=str(r.get("alert_status", "NO_ALERT")),
                lifecycle_stage=str(r.get("current_lifecycle_stage", r.get("lifecycle_stage"))) if pd_notna(r.get("current_lifecycle_stage", r.get("lifecycle_stage"))) else None,
                current_work_status=str(r.get("current_work_status")) if pd_notna(r.get("current_work_status")) else None
            ))
            
        total_pages = math.ceil(total / page_size) if total > 0 else 0
        
        return PaginatedResponse[WorkListItem](
            items=items,
            page=page,
            page_size=page_size,
            total=total,
            total_pages=total_pages
        )

    def get_work_detail(self, work_id: str) -> Optional[WorkDetail]:
        """Assembles 360-degree detailed work view including financial, lifecycle, and alert linkages."""
        r = self.work_repo.get_by_id(work_id)
        if not r:
            return None
            
        # Basic Info
        basic = WorkBasicInfo(
            work_id=str(r["work_id"]),
            surrogate_work_id=str(r.get("surrogate_work_id")) if pd_notna(r.get("surrogate_work_id")) else None,
            work_title=str(r.get("work_title")) if pd_notna(r.get("work_title")) else None,
            work_description=str(r.get("work_description")) if pd_notna(r.get("work_description")) else None,
            state=str(r.get("state", "Unknown")),
            district=str(r.get("district", "Unknown")),
            chamber=str(r.get("chamber")) if pd_notna(r.get("chamber")) else None,
            constituency=str(r.get("constituency")) if pd_notna(r.get("constituency")) else None,
            mp_name=str(r.get("mp_name")) if pd_notna(r.get("mp_name")) else None,
            work_category=str(r.get("work_category")) if pd_notna(r.get("work_category")) else None,
            authority_designation=str(r.get("authority_designation")) if pd_notna(r.get("authority_designation")) else None,
            raw_ida=str(r.get("raw_ida")) if pd_notna(r.get("raw_ida")) else None,
            membership_type=str(r.get("membership_type")) if pd_notna(r.get("membership_type")) else None
        )
        
        # Financial Info
        sanc = float(r["sanction_amount"]) if pd_notna(r.get("sanction_amount")) else None
        disb = float(r["total_expenditure_disbursed"]) if pd_notna(r.get("total_expenditure_disbursed")) else None
        util = round(disb / sanc, 4) if (sanc and disb and sanc > 0) else None
        
        fin = WorkFinancialInfo(
            recommended_amount=float(r["recommended_amount"]) if pd_notna(r.get("recommended_amount")) else None,
            sanction_amount=sanc,
            total_expenditure_disbursed=disb,
            disbursed_at_completion=float(r["disbursed_at_completion"]) if pd_notna(r.get("disbursed_at_completion")) else None,
            utilization_ratio=util,
            expenditure_transaction_count=int(r["expenditure_transaction_count"]) if pd_notna(r.get("expenditure_transaction_count")) else None,
            primary_vendor=str(r.get("primary_vendor")) if pd_notna(r.get("primary_vendor")) else None,
            has_expenditure=bool(r.get("has_expenditure", False))
        )
        
        # Lifecycle Info
        life = WorkLifecycleInfo(
            recommended_date=str(r.get("recommended_date")) if pd_notna(r.get("recommended_date")) else None,
            sanction_date=str(r.get("sanction_date")) if pd_notna(r.get("sanction_date")) else None,
            completion_date=str(r.get("completion_date")) if pd_notna(r.get("completion_date")) else None,
            current_work_status=str(r.get("current_work_status")) if pd_notna(r.get("current_work_status")) else None,
            current_lifecycle_stage=str(r.get("current_lifecycle_stage", r.get("lifecycle_stage"))) if pd_notna(r.get("current_lifecycle_stage", r.get("lifecycle_stage"))) else None,
            days_to_sanction=int(float(r["days_to_sanction"])) if pd_notna(r.get("days_to_sanction")) else None,
            days_to_completion=int(float(r["days_to_completion"])) if pd_notna(r.get("days_to_completion")) else None,
            is_recommended=bool(r.get("is_recommended", True)),
            is_sanctioned=bool(r.get("is_sanctioned", False)),
            is_completed=bool(r.get("is_completed", False)),
            delay_stagnation_indicators=str(r.get("delay_signal", r.get("active_stagnation_tier", "NORMAL")))
        )
        
        # Observable families list
        obs_families = []
        if r.get("observable_delay_signal"): obs_families.append("LIFECYCLE_DELAY")
        if r.get("observable_financial_signal"): obs_families.append("FINANCIAL_TRANSACTION")
        if r.get("observable_duplicate_signal"): obs_families.append("SIMILAR_WORK")
        if r.get("observable_general_signal"): obs_families.append("GENERAL_OPERATIONAL")
        
        risk = WorkRiskInfo(
            composite_risk_score=float(r.get("composite_risk_score", 0.0)),
            risk_tier=str(r.get("risk_tier", "STANDARD_REVIEW")),
            evidence_coverage_score=float(r.get("evidence_coverage_score", 0.0)),
            observable_evidence_families=obs_families,
            independent_high_signal_family_count=int(r.get("independent_high_signal_family_count", 0)),
            cross_signal_escalation_flag=int(r.get("cross_signal_escalation_flag", 0)),
            primary_risk_driver=str(r.get("primary_risk_driver", "NONE")),
            secondary_risk_driver=str(r.get("secondary_risk_driver", "NONE")),
            evidence_families_triggered=str(r.get("evidence_families_triggered")) if pd_notna(r.get("evidence_families_triggered")) else None,
            risk_explanation=str(r.get("risk_explanation")) if pd_notna(r.get("risk_explanation")) else None,
            retrospective_flag=int(r.get("retrospective_flag", 0))
        )
        
        # Linked Alerts, Evidence, Actions
        alerts = self.alert_repo.get_alerts_for_work(work_id)
        evidence = self.alert_repo.get_evidence_for_work(work_id)
        actions = self.alert_repo.get_actions_for_work(work_id)
        
        return WorkDetail(
            work_id=str(r["work_id"]),
            basic_info=basic,
            financial_info=fin,
            lifecycle_info=life,
            risk_info=risk,
            alerts=alerts,
            evidence=evidence,
            recommended_actions=actions,
            governance_note=settings.GOVERNANCE_NOTE
        )


def pd_notna(val: Any) -> bool:
    """Helper to cleanly identify non-null values."""
    if val is None:
        return False
    import pandas as pd
    return bool(pd.notna(val) and str(val).lower() != "nan" and str(val).strip() != "")
