"""
Financial Anomaly and Cost Irregularity Analytics Module
SIH26102 — Phase 3C Financial Analytics Layer
"""

from .constants import (
    SNAPSHOT_REFERENCE_DATE,
    VERY_LOW_UTILIZATION_THRESHOLD,
    MODERATE_UTILIZATION_THRESHOLD,
    HIGH_UTILIZATION_THRESHOLD,
    MICRO_AMOUNT_THRESHOLD,
    LARGE_TRANSACTION_P95,
    EXTREME_TRANSACTION_P99,
    HIGH_MULTIPLICITY_COUNT,
    EXTREME_MULTIPLICITY_COUNT,
    RAPID_INTERVAL_DAYS,
    PROLONGED_INTERVAL_DAYS,
    STALE_PAYMENT_DAYS,
    HIGH_VENDOR_MARKET_SHARE,
    EXTREME_VENDOR_MARKET_SHARE,
    HIGH_IDA_HHI_THRESHOLD,
    EXTREME_IDA_HHI_THRESHOLD,
    MIN_PEER_GROUP_SIZE,
    ISOLATION_FOREST_CONTAMINATION,
    ISOLATION_FOREST_RANDOM_STATE,
    FINANCIAL_REVIEW_TIERS
)

from .peer_benchmarks import (
    compute_robust_statistics,
    build_financial_peer_benchmarks
)

from .work_financials import analyze_work_financials
from .transaction_analysis import analyze_transactions
from .vendor_concentration import compute_vendor_concentration
from .outlier_detection import detect_financial_outliers
from .anomaly_scoring import score_work_financials, score_transaction_financials
from .validate_financial import run_comprehensive_validation
from .pipeline import run_financial_pipeline

__all__ = [
    "SNAPSHOT_REFERENCE_DATE",
    "VERY_LOW_UTILIZATION_THRESHOLD",
    "MODERATE_UTILIZATION_THRESHOLD",
    "HIGH_UTILIZATION_THRESHOLD",
    "MICRO_AMOUNT_THRESHOLD",
    "LARGE_TRANSACTION_P95",
    "EXTREME_TRANSACTION_P99",
    "HIGH_MULTIPLICITY_COUNT",
    "EXTREME_MULTIPLICITY_COUNT",
    "RAPID_INTERVAL_DAYS",
    "PROLONGED_INTERVAL_DAYS",
    "STALE_PAYMENT_DAYS",
    "HIGH_VENDOR_MARKET_SHARE",
    "EXTREME_VENDOR_MARKET_SHARE",
    "HIGH_IDA_HHI_THRESHOLD",
    "EXTREME_IDA_HHI_THRESHOLD",
    "MIN_PEER_GROUP_SIZE",
    "ISOLATION_FOREST_CONTAMINATION",
    "ISOLATION_FOREST_RANDOM_STATE",
    "FINANCIAL_REVIEW_TIERS",
    "compute_robust_statistics",
    "build_financial_peer_benchmarks",
    "analyze_work_financials",
    "analyze_transactions",
    "compute_vendor_concentration",
    "detect_financial_outliers",
    "score_work_financials",
    "score_transaction_financials",
    "run_comprehensive_validation",
    "run_financial_pipeline"
]
