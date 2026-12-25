"""
Pydantic Schemas for MPLADS Works
SIH26102 — Problem Statement SIH26102
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


class WorkListItem(BaseModel):
    """Concise representation of an MPLADS work for list queries."""
    work_id: str = Field(..., description="Unique MPLADS work identifier")
    work_title: Optional[str] = Field(None, description="Title of the project or asset")
    work_description: Optional[str] = Field(None, description="Detailed physical scope of work")
    state: str = Field(..., description="State or Union Territory")
    district: str = Field(..., description="District name")
    chamber: Optional[str] = Field(None, description="Parliamentary chamber: Lok Sabha or Rajya Sabha")
    constituency: Optional[str] = Field(None, description="Parliamentary constituency name where applicable")
    mp_name: Optional[str] = Field(None, description="Member of Parliament name")
    work_category: Optional[str] = Field(None, description="Sectoral development category")
    recommended_amount: Optional[float] = Field(None, description="Original proposed amount in INR")
    sanction_amount: Optional[float] = Field(None, description="Administratively sanctioned amount in INR")
    total_expenditure_disbursed: Optional[float] = Field(None, description="Cumulative fund disbursement in INR")
    risk_score: float = Field(..., description="Composite risk score [0 to 100]")
    risk_tier: str = Field(..., description="Assigned administrative risk tier")
    evidence_coverage: float = Field(..., description="Percentage of observable evidence families [0 to 100]")
    primary_risk_driver: Optional[str] = Field(None, description="Primary analytical risk family driver")
    alert_status: Optional[str] = Field(None, description="Current alert severity status (or INSUFFICIENT_EVIDENCE)")
    lifecycle_stage: Optional[str] = Field(None, description="Current milestone lifecycle stage")
    current_work_status: Optional[str] = Field(None, description="Official portal implementation status")


class WorkBasicInfo(BaseModel):
    """Administrative and demographic metadata of an MPLADS work."""
    work_id: str = Field(..., description="Unique MPLADS work identifier")
    surrogate_work_id: Optional[str] = Field(None, description="Deterministic surrogate identifier if proposal ID")
    work_title: Optional[str] = Field(None, description="Title of the work")
    work_description: Optional[str] = Field(None, description="Physical description of the work")
    state: str = Field(..., description="State or Union Territory")
    district: str = Field(..., description="Administrative district")
    chamber: Optional[str] = Field(None, description="Lok Sabha or Rajya Sabha")
    constituency: Optional[str] = Field(None, description="Parliamentary constituency name")
    mp_name: Optional[str] = Field(None, description="Member of Parliament name")
    work_category: Optional[str] = Field(None, description="Work category")
    authority_designation: Optional[str] = Field(None, description="Nodal implementing authority designation")
    raw_ida: Optional[str] = Field(None, description="Raw Implementing District Authority name")
    membership_type: Optional[str] = Field(None, description="Elected or Nominated membership type")


class WorkFinancialInfo(BaseModel):
    """Detailed financial allocation and expenditure disbursement metrics."""
    recommended_amount: Optional[float] = Field(None, description="Proposed allocation in INR")
    sanction_amount: Optional[float] = Field(None, description="Sanctioned budget in INR")
    total_expenditure_disbursed: Optional[float] = Field(None, description="Disbursed expenditure in INR")
    disbursed_at_completion: Optional[float] = Field(None, description="Expenditure recorded upon completion in INR")
    utilization_ratio: Optional[float] = Field(None, description="Ratio of disbursed expenditure to sanction amount")
    expenditure_transaction_count: Optional[int] = Field(None, description="Number of ledger payment tranches")
    primary_vendor: Optional[str] = Field(None, description="Executing agency or vendor name where available")
    has_expenditure: bool = Field(False, description="Flag indicating presence of expenditure vouchers")


class WorkLifecycleInfo(BaseModel):
    """Milestone timelines, durations, and administrative status."""
    recommended_date: Optional[str] = Field(None, description="Date MP recommended the work (YYYY-MM-DD)")
    sanction_date: Optional[str] = Field(None, description="Date administrative sanction was issued (YYYY-MM-DD)")
    completion_date: Optional[str] = Field(None, description="Date physical work was marked completed (YYYY-MM-DD)")
    current_work_status: Optional[str] = Field(None, description="Reported portal status")
    current_lifecycle_stage: Optional[str] = Field(None, description="Standardized milestone lifecycle stage")
    days_to_sanction: Optional[int] = Field(None, description="Elapsed days between recommendation and sanction")
    days_to_completion: Optional[int] = Field(None, description="Elapsed days between sanction and completion")
    is_recommended: bool = Field(True, description="Whether recommendation milestone exists")
    is_sanctioned: bool = Field(False, description="Whether sanction milestone exists")
    is_completed: bool = Field(False, description="Whether completion milestone exists")
    delay_stagnation_indicators: Optional[str] = Field(None, description="Stagnation classification or duration note")


class WorkRiskInfo(BaseModel):
    """Composite risk scores, multi-signal escalations, and family lineage."""
    composite_risk_score: float = Field(..., description="Authoritative composite risk score [0 to 100]")
    risk_tier: str = Field(..., description="Administrative review priority tier")
    evidence_coverage_score: float = Field(..., description="Observable evidence family coverage percentage")
    observable_evidence_families: List[str] = Field(default_factory=list, description="Families with observable features")
    independent_high_signal_family_count: int = Field(0, description="Count of independent elevated families")
    cross_signal_escalation_flag: int = Field(0, description="Multi-signal compounding escalation flag (0 or 1)")
    primary_risk_driver: str = Field(..., description="Primary risk family driver")
    secondary_risk_driver: str = Field(..., description="Secondary compounding risk family driver")
    evidence_families_triggered: Optional[str] = Field(None, description="Pipelined active evidence families string")
    risk_explanation: Optional[str] = Field(None, description="Auditable reasoning behind assigned risk tier")
    retrospective_flag: int = Field(0, description="Binary flag: 1 if risk calculation incorporates post-completion data")


class WorkDetail(BaseModel):
    """Comprehensive 360-degree view of an individual MPLADS work record."""
    work_id: str = Field(..., description="Unique MPLADS work identifier")
    basic_info: WorkBasicInfo = Field(..., description="Administrative and descriptive metadata")
    financial_info: WorkFinancialInfo = Field(..., description="Budgetary allocations and disbursement metrics")
    lifecycle_info: WorkLifecycleInfo = Field(..., description="Milestone progression and duration timeline")
    risk_info: WorkRiskInfo = Field(..., description="Composite risk scores and multi-signal metrics")
    alerts: List[Dict[str, Any]] = Field(default_factory=list, description="Associated review alerts")
    evidence: List[Dict[str, Any]] = Field(default_factory=list, description="Granular supporting evidence items")
    recommended_actions: List[Dict[str, Any]] = Field(default_factory=list, description="Assigned administrative directives")
    governance_note: str = Field(..., description="Mandatory decision-support governance disclosure")
