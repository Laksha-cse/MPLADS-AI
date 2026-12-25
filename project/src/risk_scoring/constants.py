"""
Constants and Policy Benchmarks for Phase 3F Composite Risk Scoring
SIH26102 — Problem Statement SIH26102
"""

# Signal Family Base Weights (Must sum to 1.00)
WEIGHT_DELAY = 0.25
WEIGHT_FINANCIAL = 0.30
WEIGHT_DUPLICATE = 0.20
WEIGHT_GENERAL = 0.25

SIGNAL_WEIGHTS = {
    "DELAY": WEIGHT_DELAY,
    "FINANCIAL": WEIGHT_FINANCIAL,
    "DUPLICATE": WEIGHT_DUPLICATE,
    "GENERAL": WEIGHT_GENERAL
}

# High-Strength Signal Thresholds (Score >= threshold indicates strong evidence)
HIGH_SIGNAL_DELAY_THRESHOLD = 60.0
HIGH_SIGNAL_FINANCIAL_THRESHOLD = 40.0
HIGH_SIGNAL_DUPLICATE_THRESHOLD = 60.0
HIGH_SIGNAL_GENERAL_THRESHOLD = 50.0

HIGH_SIGNAL_THRESHOLDS = {
    "DELAY": HIGH_SIGNAL_DELAY_THRESHOLD,
    "FINANCIAL": HIGH_SIGNAL_FINANCIAL_THRESHOLD,
    "DUPLICATE": HIGH_SIGNAL_DUPLICATE_THRESHOLD,
    "GENERAL": HIGH_SIGNAL_GENERAL_THRESHOLD
}

# Multi-Signal Cross-Family Escalation Bonuses
ESCALATION_BONUS_2_FAMILIES = 8.0
ESCALATION_BONUS_3_PLUS_FAMILIES = 15.0

# Composite Risk Tiers
TIER_CRITICAL = "CRITICAL_REVIEW"
TIER_HIGH = "HIGH_REVIEW"
TIER_MEDIUM = "MEDIUM_REVIEW"
TIER_LOW = "LOW_REVIEW"
TIER_STANDARD = "STANDARD_REVIEW"
TIER_INSUFFICIENT = "INSUFFICIENT_EVIDENCE"

RISK_TIERS = [
    TIER_CRITICAL,
    TIER_HIGH,
    TIER_MEDIUM,
    TIER_LOW,
    TIER_STANDARD,
    TIER_INSUFFICIENT
]

# Priority Queue Default Size
DEFAULT_PRIORITY_QUEUE_SIZE = 500

# Recommended Administrative Actions Mapping
RECOMMENDED_ACTIONS = {
    "DELAY_STAGNATION": "Conduct administrative review of sanction order, verify cause of active project stagnation, and audit physical site progress with the Executive Engineer.",
    "FINANCIAL_MISMATCH": "Conduct financial voucher audit; cross-examine treasury disbursement tokens against physical progress certificates and bank transaction statements.",
    "DUPLICATE_CANDIDATE": "Conduct site-specific spatial and BOQ verification; cross-reference GPS coordinates and physical assets to verify works are physically distinct.",
    "GENERAL_CLUSTER": "Conduct procedural audit of administrative approvals, tender splitting limits, and verify DPC meeting resolutions for omnibus tranches.",
    "MULTI_SIGNAL_COMPOUND": "Initiate comprehensive joint administrative, financial, and physical on-site audit prior to any further fund disbursements.",
    "STANDARD_ROUTINE": "Routine monitoring via public portal; no expedited physical inspection required.",
    "INSUFFICIENT_DATA": "Request field office to upload pending milestone documentation (sanction order, completion certificate, or expenditure vouchers)."
}
