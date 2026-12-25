"""
Common Pydantic Models, Generic Paginated Envelope, and Error Models
SIH26102 — Problem Statement SIH26102
"""

from typing import Generic, TypeVar, List, Optional, Any
from pydantic import BaseModel, Field

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    """Standard paginated collection envelope."""
    items: List[T] = Field(..., description="List of items for current page")
    page: int = Field(..., ge=1, description="Current page number (1-indexed)")
    page_size: int = Field(..., ge=1, le=100, description="Items per page")
    total: int = Field(..., ge=0, description="Total matching items across all pages")
    total_pages: int = Field(..., ge=0, description="Total pages available")


class ErrorResponse(BaseModel):
    """Standard clean JSON error response."""
    error: str = Field(..., description="Machine-readable error code")
    message: str = Field(..., description="Human-readable explanation of the error")
    details: Optional[Any] = Field(None, description="Optional extra error details or invalid fields")


class HealthStatus(BaseModel):
    """API service health report."""
    status: str = Field("ok", description="Service health status")
    project: str = Field("SIH26102", description="Smart India Hackathon project identifier")
    service: str = Field("MPLADS AI Monitoring API", description="Microservice name")
    phase: str = Field("Phase 4A", description="Development and integration phase")
    data_status: str = Field("loaded", description="Analytical datasets memory load status")


class HealthDataStatus(BaseModel):
    """Analytical dataset volume and coverage health report."""
    total_works: int = Field(..., description="Total scored works in census")
    total_alerts: int = Field(..., description="Total actionable and informational master alerts")
    total_evidence_records: int = Field(..., description="Itemized supporting evidence records")
    total_recommended_actions: int = Field(..., description="Itemized administrative actions")
    priority_queue_size: int = Field(..., description="Top operational priority queue capacity")
    insufficient_evidence_count: int = Field(..., description="Unobserved records routed to verification queue")
    snapshot_date: str = Field(..., description="Reference date for public data snapshot")
    status: str = Field("ok", description="Data integrity status")
    governance_note: str = Field(..., description="Mandatory decision-support governance disclosure")


# Valid Controlled Vocabulary Sets for Validation
VALID_RISK_TIERS = {
    "CRITICAL_REVIEW",
    "HIGH_REVIEW",
    "MEDIUM_REVIEW",
    "LOW_REVIEW",
    "STANDARD_REVIEW",
    "INSUFFICIENT_EVIDENCE"
}

VALID_ALERT_SEVERITIES = {
    "CRITICAL_ALERT",
    "HIGH_ALERT",
    "MEDIUM_ALERT",
    "LOW_ALERT",
    "INFORMATIONAL"
}

VALID_ALERT_TYPES = {
    "MULTI_SIGNAL_ALERT",
    "DELAY_ALERT",
    "FINANCIAL_ALERT",
    "SIMILAR_WORK_ALERT",
    "GENERAL_ANOMALY_ALERT",
    "INFORMATIONAL"
}

VALID_CHAMBERS = {
    "Lok Sabha",
    "Rajya Sabha"
}
