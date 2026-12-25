"""
Phase 3G: Explainable Alert Generation and Decision-Support Layer
SIH26102 — Problem Statement SIH26102

Public interface for the alert generation package.
"""

from .constants import (
    ALERT_TYPES,
    ALERT_SEVERITIES,
    ACTION_CODES,
    ACTION_METADATA,
    ALERT_TYPE_MULTI_SIGNAL,
    ALERT_TYPE_DELAY,
    ALERT_TYPE_FINANCIAL,
    ALERT_TYPE_SIMILAR_WORK,
    ALERT_TYPE_GENERAL_ANOMALY,
    ALERT_TYPE_INFORMATIONAL,
    SEVERITY_CRITICAL,
    SEVERITY_HIGH,
    SEVERITY_MEDIUM,
    SEVERITY_LOW,
    SEVERITY_INFORMATIONAL
)

from .alert_rules import (
    classify_alert,
    apply_alert_classification
)

from .evidence_builder import (
    build_alert_evidence_records
)

from .explanation_builder import (
    build_alert_narratives
)

from .action_recommender import (
    determine_actions_for_alert,
    generate_all_actions
)

from .priority import (
    assign_review_priority,
    extract_priority_alert_queue
)

from .deduplication import (
    consolidate_and_deduplicate_alerts
)

from .validation import (
    run_20_point_validation_suite,
    generate_representative_examples
)

from .pipeline import (
    run_phase_3g_pipeline
)

__all__ = [
    "ALERT_TYPES",
    "ALERT_SEVERITIES",
    "ACTION_CODES",
    "ACTION_METADATA",
    "ALERT_TYPE_MULTI_SIGNAL",
    "ALERT_TYPE_DELAY",
    "ALERT_TYPE_FINANCIAL",
    "ALERT_TYPE_SIMILAR_WORK",
    "ALERT_TYPE_GENERAL_ANOMALY",
    "ALERT_TYPE_INFORMATIONAL",
    "SEVERITY_CRITICAL",
    "SEVERITY_HIGH",
    "SEVERITY_MEDIUM",
    "SEVERITY_LOW",
    "SEVERITY_INFORMATIONAL",
    "classify_alert",
    "apply_alert_classification",
    "build_alert_evidence_records",
    "build_alert_narratives",
    "determine_actions_for_alert",
    "generate_all_actions",
    "assign_review_priority",
    "extract_priority_alert_queue",
    "consolidate_and_deduplicate_alerts",
    "run_20_point_validation_suite",
    "generate_representative_examples",
    "run_phase_3g_pipeline"
]
