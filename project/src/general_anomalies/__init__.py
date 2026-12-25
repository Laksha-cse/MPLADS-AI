"""
Phase 3E General Anomaly Detection Module
SIH26102 — Problem Statement SIH26102

Transparent, auditable general anomaly detection layer covering:
- Hierarchical peer-group baselines (Median, MAD, p95, Modified Z-score)
- Temporal bursts (MP recommendation, IDA sanction, district completion, March rush)
- Amount allocation anomalies (Round lump sums, threshold-adjacent clustering, Benford analysis)
- Lifecycle consistency & cohort boundaries
- Geographic concentration & sector category dominance
- Administrative volume concentration (MP and IDA)
- Vendor implementation breadth
- Data quality & structural metadata flags
- Transparent additive scoring and mutually exclusive triage tiers
- Strict governance compliance (zero fabricated fraud labels)
"""

from .constants import (
    SNAPSHOT_REFERENCE_DATE,
    MIN_PEER_GROUP_SIZE,
    SAME_DAY_BURST_THRESHOLD,
    EXTREME_SAME_DAY_BURST_THRESHOLD,
    MARCH_RUSH_START_DAY,
    MARCH_RUSH_MONTH,
    ROUND_AMOUNT_50K,
    ROUND_AMOUNT_1LAKH,
    ROUND_AMOUNT_5LAKH,
    THRESHOLD_10L_LOWER,
    THRESHOLD_10L_UPPER,
    THRESHOLD_25L_LOWER,
    THRESHOLD_25L_UPPER,
    THRESHOLD_50L_LOWER,
    THRESHOLD_50L_UPPER,
    CATEGORY_DOMINANCE_THRESHOLD,
    MIN_DISTRICT_WORKS_FOR_DOMINANCE,
    CROSS_DISTRICT_VENDOR_SPREAD,
    HIGH_MULTI_PROJECT_VENDOR_WORKS,
    MIN_DESCRIPTION_LENGTH_CHARS,
    CRITICAL_ANOMALY_THRESHOLD,
    HIGH_ANOMALY_THRESHOLD,
    MEDIUM_ANOMALY_THRESHOLD,
    LOW_ANOMALY_THRESHOLD,
    GENERAL_ANOMALY_TIERS,
    LEAKAGE_TIERS
)

from .peer_baselines import (
    compute_robust_peer_stats,
    build_hierarchical_peer_benchmarks
)

from .temporal_anomalies import detect_temporal_anomalies
from .amount_anomalies import detect_amount_anomalies
from .lifecycle_anomalies import detect_lifecycle_anomalies
from .geographic_anomalies import detect_geographic_anomalies
from .administrative_anomalies import detect_administrative_anomalies
from .vendor_anomalies import detect_vendor_anomalies
from .data_quality_anomalies import detect_data_quality_anomalies
from .anomaly_scoring import score_general_anomalies
from .validation import run_general_anomaly_validation
from .pipeline import run_general_anomaly_pipeline

__all__ = [
    "SNAPSHOT_REFERENCE_DATE",
    "MIN_PEER_GROUP_SIZE",
    "SAME_DAY_BURST_THRESHOLD",
    "EXTREME_SAME_DAY_BURST_THRESHOLD",
    "MARCH_RUSH_START_DAY",
    "MARCH_RUSH_MONTH",
    "ROUND_AMOUNT_50K",
    "ROUND_AMOUNT_1LAKH",
    "ROUND_AMOUNT_5LAKH",
    "THRESHOLD_10L_LOWER",
    "THRESHOLD_10L_UPPER",
    "THRESHOLD_25L_LOWER",
    "THRESHOLD_25L_UPPER",
    "THRESHOLD_50L_LOWER",
    "THRESHOLD_50L_UPPER",
    "CATEGORY_DOMINANCE_THRESHOLD",
    "MIN_DISTRICT_WORKS_FOR_DOMINANCE",
    "CROSS_DISTRICT_VENDOR_SPREAD",
    "HIGH_MULTI_PROJECT_VENDOR_WORKS",
    "MIN_DESCRIPTION_LENGTH_CHARS",
    "CRITICAL_ANOMALY_THRESHOLD",
    "HIGH_ANOMALY_THRESHOLD",
    "MEDIUM_ANOMALY_THRESHOLD",
    "LOW_ANOMALY_THRESHOLD",
    "GENERAL_ANOMALY_TIERS",
    "LEAKAGE_TIERS",
    "compute_robust_peer_stats",
    "build_hierarchical_peer_benchmarks",
    "detect_temporal_anomalies",
    "detect_amount_anomalies",
    "detect_lifecycle_anomalies",
    "detect_geographic_anomalies",
    "detect_administrative_anomalies",
    "detect_vendor_anomalies",
    "detect_data_quality_anomalies",
    "score_general_anomalies",
    "run_general_anomaly_validation",
    "run_general_anomaly_pipeline"
]
