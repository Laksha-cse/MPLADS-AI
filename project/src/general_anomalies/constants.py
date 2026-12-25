"""
Constants and Policy Benchmarks for Phase 3E General Anomaly Detection
SIH26102 — Problem Statement SIH26102
"""

# Snapshot Reference Date
SNAPSHOT_REFERENCE_DATE = "2026-08-27"

# Minimum Sample Size for Stable Peer-Group Calculations
MIN_PEER_GROUP_SIZE = 10

# Temporal Burst Thresholds (Works per Single Calendar Date)
SAME_DAY_BURST_THRESHOLD = 20          # >= 20 works on the exact same date
EXTREME_SAME_DAY_BURST_THRESHOLD = 50  # >= 50 works on the exact same date

# Fiscal Year-End "March Rush" Window (Late March: March 16 through March 31)
MARCH_RUSH_START_DAY = 16
MARCH_RUSH_MONTH = 3

# Amount Rounding Multiples (₹)
ROUND_AMOUNT_50K = 50000.0
ROUND_AMOUNT_1LAKH = 100000.0
ROUND_AMOUNT_5LAKH = 500000.0

# Threshold-Adjacent Bands (Just Below Standard Procurement/Delegation Caps)
THRESHOLD_10L_LOWER = 950000.0
THRESHOLD_10L_UPPER = 1000000.0

THRESHOLD_25L_LOWER = 2400000.0
THRESHOLD_25L_UPPER = 2500000.0

THRESHOLD_50L_LOWER = 4800000.0
THRESHOLD_50L_UPPER = 5000000.0

# Category Dominance Threshold in District (Share of Total District Works)
CATEGORY_DOMINANCE_THRESHOLD = 0.80    # Single category accounts for >= 80% of district works
MIN_DISTRICT_WORKS_FOR_DOMINANCE = 20  # Minimum total district works to evaluate dominance

# Vendor Behavioral Thresholds
CROSS_DISTRICT_VENDOR_SPREAD = 5       # Vendor operating across >= 5 distinct districts
HIGH_MULTI_PROJECT_VENDOR_WORKS = 20   # Vendor receiving payments across >= 20 distinct works

# Data Quality Thresholds
MIN_DESCRIPTION_LENGTH_CHARS = 10      # Descriptions < 10 chars considered severely truncated

# Anomaly Scoring Tiers (0 to 100 Scale)
CRITICAL_ANOMALY_THRESHOLD = 75.0
HIGH_ANOMALY_THRESHOLD = 50.0
MEDIUM_ANOMALY_THRESHOLD = 25.0
LOW_ANOMALY_THRESHOLD = 10.0

GENERAL_ANOMALY_TIERS = [
    "STANDARD_PATTERN",
    "LOW_ANOMALY_REVIEW",
    "MEDIUM_ANOMALY_REVIEW",
    "HIGH_ANOMALY_REVIEW",
    "CRITICAL_ANOMALY_REVIEW"
]

# Lifecycle Availability / Leakage Tiers
LEAKAGE_TIERS = {
    "TIER_1_PROPOSAL": "Observable at initial MP recommendation stage",
    "TIER_2_SANCTION": "Observable at administrative sanction stage",
    "TIER_3_EXECUTION": "Observable during fund disbursement and contractor execution",
    "TIER_4_COMPLETION": "Observable only upon physical and financial completion"
}
