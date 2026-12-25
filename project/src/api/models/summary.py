"""
Pydantic Schemas for Dashboard KPIs and Aggregations
SIH26102 — Problem Statement SIH26102
"""

from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field


class OverviewSummary(BaseModel):
    """Macro-level portfolio KPIs and census counts."""
    total_works: int = Field(..., description="Total works evaluated across all tiers (25,041)")
    critical_works: int = Field(..., description="Works in CRITICAL_REVIEW tier (85)")
    high_works: int = Field(..., description="Works in HIGH_REVIEW tier (1,883)")
    medium_works: int = Field(..., description="Works in MEDIUM_REVIEW tier (7,518)")
    low_works: int = Field(..., description="Works in LOW_REVIEW tier (6,662)")
    standard_works: int = Field(..., description="Works in STANDARD_REVIEW tier (701)")
    insufficient_evidence_works: int = Field(..., description="Works requiring administrative data verification (8,192)")
    total_alerts: int = Field(..., description="Total active alerts generated in master ledger (16,849)")
    multi_signal_alerts: int = Field(..., description="Alerts triggered by multi-family escalation (3,718)")
    total_evidence_items: int = Field(..., description="Granular evidence records available for audit (36,800)")
    total_recommended_actions: int = Field(..., description="Actionable review directives assigned (47,006)")
    priority_queue_size: int = Field(..., description="Top operational triage queue capacity (500)")
    snapshot_date: str = Field(..., description="Data snapshot reference date")
    governance_note: str = Field(..., description="Mandatory decision-support governance disclosure")


class StateSummaryItem(BaseModel):
    """State-level distribution of alerts, risk tiers, and volumes."""
    state: str = Field(..., description="State or Union Territory name")
    total_scored_works: int = Field(..., description="Total works in state portfolio")
    total_alerts: int = Field(..., description="Total active alerts in state")
    critical_alerts: int = Field(..., description="Count of CRITICAL_ALERT records")
    high_alerts: int = Field(..., description="Count of HIGH_ALERT records")
    medium_alerts: int = Field(..., description="Count of MEDIUM_ALERT records")
    low_alerts: int = Field(..., description="Count of LOW_ALERT records")
    informational_alerts: int = Field(..., description="Count of INFORMATIONAL baseline records")
    multi_signal_alerts: int = Field(..., description="Count of compound multi-signal alerts")
    insufficient_evidence_count: int = Field(..., description="Count of works with insufficient observable data")
    mean_risk_score: float = Field(..., description="Average composite risk score in state")


class DistrictSummaryItem(BaseModel):
    """District-level distribution of alerts, risk tiers, and volumes."""
    state: str = Field(..., description="State or Union Territory name")
    district: str = Field(..., description="District name")
    total_scored_works: int = Field(..., description="Total works in district portfolio")
    total_alerts: int = Field(..., description="Total active alerts in district")
    critical_alerts: int = Field(..., description="Count of CRITICAL_ALERT records")
    high_alerts: int = Field(..., description="Count of HIGH_ALERT records")
    medium_alerts: int = Field(..., description="Count of MEDIUM_ALERT records")
    low_alerts: int = Field(..., description="Count of LOW_ALERT records")
    informational_alerts: int = Field(..., description="Count of INFORMATIONAL records")
    multi_signal_alerts: int = Field(..., description="Count of compound multi-signal alerts")
    insufficient_evidence_count: int = Field(..., description="Count of works with insufficient data")
    mean_risk_score: float = Field(..., description="Average composite risk score in district")


class AlertTypeSummaryItem(BaseModel):
    """Distribution and statistical profile by alert type and severity."""
    alert_type: str = Field(..., description="Alert category from controlled vocabulary")
    alert_severity: str = Field(..., description="Alert severity level")
    alert_count: int = Field(..., description="Number of alerts in this cross-category")
    mean_risk_score: float = Field(..., description="Mean composite risk score")
    min_risk_score: float = Field(..., description="Minimum risk score observed")
    max_risk_score: float = Field(..., description="Maximum risk score observed")
    pct_of_alerts: float = Field(..., description="Share of total master alerts percentage")


class SearchResult(BaseModel):
    """Unified search response matching queries across entities."""
    query: str = Field(..., description="Search query string")
    total_works_found: int = Field(..., description="Number of matching work records")
    total_alerts_found: int = Field(..., description="Number of matching alert records")
    works: List[Dict[str, Any]] = Field(default_factory=list, description="Top matching work records")
    alerts: List[Dict[str, Any]] = Field(default_factory=list, description="Top matching alert records")
