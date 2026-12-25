"""
Pydantic Schemas for MPLADS Alerts, Itemized Evidence, and Actions
SIH26102 — Problem Statement SIH26102
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class EvidenceItem(BaseModel):
    """Granular evidence item supporting an alert."""
    evidence_id: Optional[str] = Field(None, description="Unique evidence record identifier")
    alert_id: str = Field(..., description="Foreign key linking to master alert")
    work_id: str = Field(..., description="Foreign key linking to work record")
    evidence_family: str = Field(..., description="Analytical family: LIFECYCLE_DELAY, FINANCIAL_TRANSACTION, SIMILAR_WORK, GENERAL_OPERATIONAL")
    signal_name: str = Field(..., description="Specific indicator or anomaly name")
    observed_value: str = Field(..., description="Empirical value or metric observed in record")
    threshold_benchmark: str = Field(..., description="Statutory ceiling or historical peer percentile benchmark")
    family_normalized_score: float = Field(..., description="Normalized family anomaly score [0 to 100]")
    is_high_strength_signal: int = Field(..., description="Binary flag indicating elevated strength (0 or 1)")
    is_retrospective: int = Field(..., description="Binary flag indicating requirement of post-completion data")
    source_phase: str = Field(..., description="Originating analytical phase (e.g. Phase 3B, 3C, 3D, 3E, 3F)")
    evidence_context: str = Field(..., description="Objective explanation of operational relevance")


class ActionItem(BaseModel):
    """Specific administrative action directive assigned to competent authority."""
    alert_id: str = Field(..., description="Foreign key linking to master alert")
    work_id: str = Field(..., description="Foreign key linking to work record")
    action_code: str = Field(..., description="Standardized administrative action code from controlled vocabulary")
    action_description: str = Field(..., description="Operational protocol and procedural guidance")
    action_priority: str = Field(..., description="Action priority level: IMMEDIATE, HIGH, ROUTINE, INFORMATIONAL")
    target_authority: str = Field(..., description="Competent designated administrative body responsible for execution")
    evidence_basis: str = Field(..., description="Triggering analytical justification")


class AlertListItem(BaseModel):
    """Concise representation of an administrative alert for list queries."""
    alert_id: str = Field(..., description="Unique alert identifier")
    work_id: str = Field(..., description="MPLADS work identifier")
    alert_severity: str = Field(..., description="Severity level: CRITICAL_ALERT, HIGH_ALERT, MEDIUM_ALERT, LOW_ALERT, INFORMATIONAL")
    alert_type: str = Field(..., description="Alert category from controlled vocabulary")
    risk_score: float = Field(..., description="Phase 3F composite risk score [0 to 100]")
    risk_tier: str = Field(..., description="Phase 3F risk tier")
    evidence_coverage: float = Field(..., description="Observable evidence family coverage percentage")
    primary_driver: str = Field(..., description="Primary risk family driver")
    secondary_drivers: str = Field(..., description="Secondary compounding risk family drivers")
    alert_summary: str = Field(..., description="Human-readable synthesis headline")
    temporal_status: str = Field(..., description="Concurrent monitoring vs retrospective audit applicability")
    retrospective_flag: int = Field(..., description="Binary flag indicating reliance on completion data")
    review_priority: str = Field(..., description="Deterministic operational review priority bucket")
    priority_rank: int = Field(..., description="Ordinal priority ranking across all alerts")
    state: str = Field(..., description="State or Union Territory")
    district: str = Field(..., description="District name")
    chamber: Optional[str] = Field(None, description="Lok Sabha or Rajya Sabha")
    mp_name: Optional[str] = Field(None, description="Member of Parliament name")
    work_title: Optional[str] = Field(None, description="Title of the project")


class AlertDetail(BaseModel):
    """Comprehensive detail view of an individual administrative alert."""
    alert_id: str = Field(..., description="Unique alert identifier")
    work_id: str = Field(..., description="MPLADS work identifier")
    alert_severity: str = Field(..., description="Alert severity level")
    alert_type: str = Field(..., description="Alert category")
    risk_score: float = Field(..., description="Composite risk score [0 to 100]")
    risk_tier: str = Field(..., description="Composite risk tier")
    evidence_coverage: float = Field(..., description="Evidence coverage percentage")
    primary_driver: str = Field(..., description="Primary risk family driver")
    secondary_drivers: str = Field(..., description="Secondary compounding drivers")
    evidence_family: str = Field(..., description="Pipelined triggered evidence families string")
    evidence_description: str = Field(..., description="Synthesized technical risk explanation")
    temporal_status: str = Field(..., description="Temporal lifecycle status annotation")
    recommended_action: str = Field(..., description="Synthesized primary administrative directive")
    review_priority: str = Field(..., description="Deterministic review priority bucket")
    priority_rank: int = Field(..., description="Overall ordinal priority rank")
    alert_summary: str = Field(..., description="Concise human-readable alert headline")
    why_flagged: str = Field(..., description="Factual, non-defamatory narrative of observed conditions")
    evidence_explanation: str = Field(..., description="Detailed audit trail of underlying indicators")
    retrospective_flag: int = Field(..., description="Whether alert incorporates completion data")
    independent_high_signal_family_count: int = Field(0, description="Count of independent elevated families")
    cross_signal_escalation_flag: int = Field(0, description="Cross-signal multi-family compounding flag")
    source_phase: str = Field("Phase 3F", description="Originating analytical phase")
    generated_at: str = Field(..., description="Date alert record was generated")
    
    # Nested Relationships
    work_info: Optional[Dict[str, Any]] = Field(None, description="Demographic and budgetary metadata of work")
    evidence: List[EvidenceItem] = Field(default_factory=list, description="All itemized supporting evidence records")
    recommended_actions: List[ActionItem] = Field(default_factory=list, description="All itemized administrative action directives")
    governance_note: str = Field(..., description="Mandatory decision-support governance disclosure")
