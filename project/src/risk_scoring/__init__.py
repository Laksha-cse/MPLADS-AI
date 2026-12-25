"""
Phase 3F Composite Risk Scoring & Alert Prioritization Engine
SIH26102 — Problem Statement SIH26102

Orchestrates multi-phase forensic evidence synthesis across:
- Phase 3B: Delay Detection & Stagnation Analytics
- Phase 3C: Expenditure & Cost Anomaly Detection
- Phase 3D: Duplicate / Similar Work Detection
- Phase 3E: General Anomaly Detection
"""

from .constants import (
    WEIGHT_DELAY,
    WEIGHT_FINANCIAL,
    WEIGHT_DUPLICATE,
    WEIGHT_GENERAL,
    SIGNAL_WEIGHTS,
    HIGH_SIGNAL_DELAY_THRESHOLD,
    HIGH_SIGNAL_FINANCIAL_THRESHOLD,
    HIGH_SIGNAL_DUPLICATE_THRESHOLD,
    HIGH_SIGNAL_GENERAL_THRESHOLD,
    HIGH_SIGNAL_THRESHOLDS,
    ESCALATION_BONUS_2_FAMILIES,
    ESCALATION_BONUS_3_PLUS_FAMILIES,
    TIER_CRITICAL,
    TIER_HIGH,
    TIER_MEDIUM,
    TIER_LOW,
    TIER_STANDARD,
    TIER_INSUFFICIENT,
    RISK_TIERS,
    DEFAULT_PRIORITY_QUEUE_SIZE,
    RECOMMENDED_ACTIONS
)

from .signal_extractor import extract_all_signals
from .normalization import normalize_all_signals
from .composite_engine import compute_composite_risk
from .sensitivity_analysis import run_sensitivity_analysis
from .lineage_audit import generate_feature_lineage
from .validation import run_risk_scoring_validation
from .pipeline import run_composite_risk_pipeline

__all__ = [
    "WEIGHT_DELAY",
    "WEIGHT_FINANCIAL",
    "WEIGHT_DUPLICATE",
    "WEIGHT_GENERAL",
    "SIGNAL_WEIGHTS",
    "HIGH_SIGNAL_DELAY_THRESHOLD",
    "HIGH_SIGNAL_FINANCIAL_THRESHOLD",
    "HIGH_SIGNAL_DUPLICATE_THRESHOLD",
    "HIGH_SIGNAL_GENERAL_THRESHOLD",
    "HIGH_SIGNAL_THRESHOLDS",
    "ESCALATION_BONUS_2_FAMILIES",
    "ESCALATION_BONUS_3_PLUS_FAMILIES",
    "TIER_CRITICAL",
    "TIER_HIGH",
    "TIER_MEDIUM",
    "TIER_LOW",
    "TIER_STANDARD",
    "TIER_INSUFFICIENT",
    "RISK_TIERS",
    "DEFAULT_PRIORITY_QUEUE_SIZE",
    "RECOMMENDED_ACTIONS",
    "extract_all_signals",
    "normalize_all_signals",
    "compute_composite_risk",
    "run_sensitivity_analysis",
    "generate_feature_lineage",
    "run_risk_scoring_validation",
    "run_composite_risk_pipeline"
]
