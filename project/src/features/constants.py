"""
Constants and Policy Benchmarks for Forensic Feature Engineering
SIH26102 — MPLADS AI-Powered Anomaly, Delay & Governance Analytics
"""

# Fixed snapshot reference date corresponding to the latest observed record in the export batch
SNAPSHOT_REFERENCE_DATE = "2026-08-27"

# MoSPI (Ministry of Statistics and Programme Implementation) administrative guideline benchmark
MOSPI_SANCTION_GUIDELINE_DAYS = 75

# Extreme administrative delay threshold (6 months)
SEVERE_SANCTION_DELAY_DAYS = 180

# Maximum expected payment processing window for pending disbursements (days)
STALE_PAYMENT_DAYS = 90

# Threshold for micro-transactions (likely testing / portal adjustment entries)
MICRO_AMOUNT_THRESHOLD = 100.0

# Threshold for high disbursement on incomplete works (progress mismatch)
PROGRESS_MISMATCH_DISBURSEMENT_RATIO = 0.80

# Minimum sample size to compute peer-group statistical Z-scores reliably
MIN_PEER_GROUP_SIZE = 5

# Canonical work categories
VALID_WORK_CATEGORIES = [
    "Normal/Others",
    "Repair and Renovation",
    "Trust and Society",
    "Bar and Associations"
]
