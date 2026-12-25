"""
Constants and Policy Benchmarks for Expenditure & Cost Anomaly Detection
SIH26102 — Phase 3C Financial Anomaly Analytics Layer
"""

# Fixed snapshot reference date corresponding to the latest observed record in the export batch
SNAPSHOT_REFERENCE_DATE = "2026-08-27"

# Utilization Ratio Thresholds (Observed Cumulative Expenditure / Sanction Amount)
# NOTE: Ratios represent observed expenditure in available data; not final lifetime expenditure.
VERY_LOW_UTILIZATION_THRESHOLD = 0.25
MODERATE_UTILIZATION_THRESHOLD = 0.75
HIGH_UTILIZATION_THRESHOLD = 0.95

# Micro-Amount Thresholds (₹)
# Records <= MICRO_AMOUNT_THRESHOLD represent testing, corrections, or nominal adjustments.
MICRO_AMOUNT_THRESHOLD = 100.0

# Transaction Amount Outlier Percentiles (₹) based on national distribution (N = 15,000)
LARGE_TRANSACTION_P95 = 1409531.0
EXTREME_TRANSACTION_P99 = 3293561.0

# Multi-Installment Work Multiplicity Thresholds
HIGH_MULTIPLICITY_COUNT = 6
EXTREME_MULTIPLICITY_COUNT = 20

# Payment Interval Thresholds (Days)
RAPID_INTERVAL_DAYS = 7
PROLONGED_INTERVAL_DAYS = 180
STALE_PAYMENT_DAYS = 90

# Vendor & Procurement Concentration Thresholds
HIGH_VENDOR_MARKET_SHARE = 0.30
EXTREME_VENDOR_MARKET_SHARE = 0.70
MIN_DISTRICT_TRANSACTIONS_FOR_SHARE = 10

# Economic Herfindahl-Hirschman Index (HHI) Thresholds (0 to 10,000 scale)
HIGH_IDA_HHI_THRESHOLD = 2500.0
EXTREME_IDA_HHI_THRESHOLD = 5000.0

# Minimum observation count required to calculate stable peer-group percentiles
MIN_PEER_GROUP_SIZE = 10

# Machine Learning Anomaly Detection Configuration
ISOLATION_FOREST_CONTAMINATION = 0.02
ISOLATION_FOREST_RANDOM_STATE = 42

# Financial Review Triage Tiers
FINANCIAL_REVIEW_TIERS = [
    "STANDARD_FINANCIALS",
    "LOW_FINANCIAL_REVIEW",
    "MEDIUM_FINANCIAL_REVIEW",
    "HIGH_FINANCIAL_REVIEW",
    "CRITICAL_FINANCIAL_REVIEW"
]
