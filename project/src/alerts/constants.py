"""
Constants, Controlled Vocabularies, and Policy Benchmarks for Phase 3G
SIH26102 — Problem Statement SIH26102

Alert Generation and Decision-Support Layer
"""

# Alert Types (Controlled Vocabulary)
ALERT_TYPE_MULTI_SIGNAL = "MULTI_SIGNAL_ALERT"
ALERT_TYPE_DELAY = "DELAY_ALERT"
ALERT_TYPE_FINANCIAL = "FINANCIAL_ALERT"
ALERT_TYPE_SIMILAR_WORK = "SIMILAR_WORK_ALERT"
ALERT_TYPE_GENERAL_ANOMALY = "GENERAL_ANOMALY_ALERT"
ALERT_TYPE_INFORMATIONAL = "INFORMATIONAL"

ALERT_TYPES = [
    ALERT_TYPE_MULTI_SIGNAL,
    ALERT_TYPE_DELAY,
    ALERT_TYPE_FINANCIAL,
    ALERT_TYPE_SIMILAR_WORK,
    ALERT_TYPE_GENERAL_ANOMALY,
    ALERT_TYPE_INFORMATIONAL
]

# Alert Severities (Controlled Vocabulary mapped directly to Phase 3F Risk Tiers)
SEVERITY_CRITICAL = "CRITICAL_ALERT"
SEVERITY_HIGH = "HIGH_ALERT"
SEVERITY_MEDIUM = "MEDIUM_ALERT"
SEVERITY_LOW = "LOW_ALERT"
SEVERITY_INFORMATIONAL = "INFORMATIONAL"

ALERT_SEVERITIES = [
    SEVERITY_CRITICAL,
    SEVERITY_HIGH,
    SEVERITY_MEDIUM,
    SEVERITY_LOW,
    SEVERITY_INFORMATIONAL
]

# Mapping from Phase 3F Risk Tier to Alert Severity
TIER_TO_SEVERITY_MAP = {
    "CRITICAL_REVIEW": SEVERITY_CRITICAL,
    "HIGH_REVIEW": SEVERITY_HIGH,
    "MEDIUM_REVIEW": SEVERITY_MEDIUM,
    "LOW_REVIEW": SEVERITY_LOW,
    "STANDARD_REVIEW": SEVERITY_INFORMATIONAL,
    "INSUFFICIENT_EVIDENCE": "INSUFFICIENT_EVIDENCE"
}

# Controlled Administrative Review Action Vocabulary
ACTION_CODES = [
    "REVIEW_SANCTION_RECORDS",
    "REVIEW_PROJECT_TIMELINE",
    "VERIFY_PHYSICAL_PROGRESS",
    "REVIEW_EXPENDITURE_DOCUMENTS",
    "VERIFY_PAYMENT_RECORDS",
    "VERIFY_WORK_LOCATION",
    "VERIFY_ASSET_IDENTITY",
    "REVIEW_SIMILAR_WORKS",
    "REVIEW_VENDOR_PATTERN",
    "REVIEW_ADMINISTRATIVE_DATA",
    "PRIORITIZE_FIELD_INSPECTION",
    "ROUTINE_MONITORING",
    "INSUFFICIENT_DATA_FOR_ASSESSMENT"
]

# Action Descriptions and Target Authorities Mapping
ACTION_METADATA = {
    "REVIEW_SANCTION_RECORDS": {
        "description": "Examine original administrative sanction order, date of issuance, and technical approval notes.",
        "target_authority": "District Planning Committee / District Collector"
    },
    "REVIEW_PROJECT_TIMELINE": {
        "description": "Audit chronological milestone progression to identify causes of recommendation-to-sanction or sanction-to-completion delays.",
        "target_authority": "District Authority / Implementing Agency"
    },
    "VERIFY_PHYSICAL_PROGRESS": {
        "description": "Conduct site inspection to measure physical asset milestone completion against reported status.",
        "target_authority": "Executive Engineer (PWD / Rural Development / IDA)"
    },
    "REVIEW_EXPENDITURE_DOCUMENTS": {
        "description": "Cross-examine payment disbursement tokens, contractor invoices, and Treasury utilization certificates.",
        "target_authority": "District Treasury / Finance Accounts Officer"
    },
    "VERIFY_PAYMENT_RECORDS": {
        "description": "Verify bank statement disbursements and contractor receipt confirmations for rapid or multi-tranche payments.",
        "target_authority": "District Treasury Officer"
    },
    "VERIFY_WORK_LOCATION": {
        "description": "Verify physical site coordinates, revenue village boundary, and asset demarcation to confirm distinct location.",
        "target_authority": "Sub-Divisional Magistrate / Tehsildar"
    },
    "VERIFY_ASSET_IDENTITY": {
        "description": "Inspect asset identification board and physical structure to ensure work is not duplicative of another sanctioned asset.",
        "target_authority": "Executive Engineer / Field Junior Engineer"
    },
    "REVIEW_SIMILAR_WORKS": {
        "description": "Cross-reference Bill of Quantities (BOQ) and technical estimates across similarly titled works in the district.",
        "target_authority": "District Planning Officer / Technical Sanction Committee"
    },
    "REVIEW_VENDOR_PATTERN": {
        "description": "Review vendor contract awards, procurement competitive statements, and cross-district execution capacity.",
        "target_authority": "Implementing District Authority / State Nodal Department"
    },
    "REVIEW_ADMINISTRATIVE_DATA": {
        "description": "Verify portal data entry accuracy against physical file ledgers to rectify missing dates or truncated descriptions.",
        "target_authority": "District MIS Portal Operator / Nodal Officer"
    },
    "PRIORITIZE_FIELD_INSPECTION": {
        "description": "Deploy a joint administrative and technical inspection team for on-site physical measurement prior to further disbursements.",
        "target_authority": "Joint Inspection Team (District Collector Nominee + Executive Engineer)"
    },
    "ROUTINE_MONITORING": {
        "description": "Continue routine administrative tracking through quarterly portal progress reports; no expedited inspection required.",
        "target_authority": "District Nodal Officer"
    },
    "INSUFFICIENT_DATA_FOR_ASSESSMENT": {
        "description": "Direct implementing agency to upload pending milestone records, sanction orders, or expenditure vouchers.",
        "target_authority": "Implementing District Authority / MoSPI"
    }
}

# Temporal Status Descriptions
TEMPORAL_STATUS_CONCURRENT = "Concurrent monitoring evidence — observable during project execution"
TEMPORAL_STATUS_RETROSPECTIVE = "Retrospective evidence — includes post-completion data"

# Snapshot Reference Date
SNAPSHOT_DATE = "2026-08-27"
