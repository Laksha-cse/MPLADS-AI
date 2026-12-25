"""
Lineage Audit and Leakage Control Module for Phase 3F Composite Risk Scoring
SIH26102 — Problem Statement SIH26102

Generates risk_feature_lineage.csv documenting the origin, lifecycle stage,
retrospective status, and administrative audit availability for all component features.
"""

import logging
import pandas as pd
from typing import Dict, Any, Tuple

logger = logging.getLogger("Phase3F_Lineage")


def generate_feature_lineage() -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Constructs an auditable data dictionary and lineage registry for all risk components.
    
    Returns:
        df_lineage: DataFrame with detailed audit lineage
        summary: Lineage summary dictionary
    """
    logger.info("Constructing feature lineage and temporal leakage audit registry...")
    
    lineage_records = [
        # Family 1: Delay Evidence
        {
            "signal_family": "LIFECYCLE_DELAY",
            "source_phase": "Phase 3B",
            "source_feature": "delay_triage_priority",
            "source_file": "delay_work_analysis.csv",
            "lifecycle_availability": "SANCTION_TO_COMPLETION",
            "is_retrospective_signal": 0,
            "can_use_before_sanction": 1,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Composite delay priority based on recommendation-to-sanction delay and Kaplan-Meier peer stagnation."
        },
        {
            "signal_family": "LIFECYCLE_DELAY",
            "source_phase": "Phase 3B",
            "source_feature": "is_sanction_administrative_bottleneck",
            "source_file": "delay_work_analysis.csv",
            "lifecycle_availability": "SANCTION",
            "is_retrospective_signal": 0,
            "can_use_before_sanction": 0,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Flags proposals taking > 180 days to sanction and exceeding peer p95 duration."
        },
        {
            "signal_family": "LIFECYCLE_DELAY",
            "source_phase": "Phase 3B",
            "source_feature": "active_stagnation_tier",
            "source_file": "delay_work_analysis.csv",
            "lifecycle_availability": "EXECUTION",
            "is_retrospective_signal": 1,
            "can_use_before_sanction": 0,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Right-censored active duration benchmarked against completed peer duration percentiles."
        },
        {
            "signal_family": "LIFECYCLE_DELAY",
            "source_phase": "Phase 3B",
            "source_feature": "is_completion_duration_outlier",
            "source_file": "delay_work_analysis.csv",
            "lifecycle_availability": "COMPLETION",
            "is_retrospective_signal": 1,
            "can_use_before_sanction": 0,
            "can_use_during_execution": 0,
            "requires_completion_data": 1,
            "description": "Flags completed projects with sanction-to-completion duration exceeding peer p95."
        },
        # Family 2: Financial Evidence
        {
            "signal_family": "FINANCIAL_TRANSACTION",
            "source_phase": "Phase 3C",
            "source_feature": "work_financial_anomaly_score",
            "source_file": "financial_work_analysis.csv",
            "lifecycle_availability": "EXECUTION",
            "is_retrospective_signal": 1,
            "can_use_before_sanction": 0,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Validated financial score combining expenditure cadence, micro-transactions, and vendor concentration."
        },
        {
            "signal_family": "FINANCIAL_TRANSACTION",
            "source_phase": "Phase 3C",
            "source_feature": "expenditure_to_progress_mismatch_flag",
            "source_file": "financial_work_analysis.csv",
            "lifecycle_availability": "EXECUTION",
            "is_retrospective_signal": 1,
            "can_use_before_sanction": 0,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Flags works with > 90% expenditure disbursement while physical progress is stalled or not started."
        },
        {
            "signal_family": "FINANCIAL_TRANSACTION",
            "source_phase": "Phase 3C",
            "source_feature": "is_sanction_peer_outlier_p95",
            "source_file": "financial_work_analysis.csv",
            "lifecycle_availability": "SANCTION",
            "is_retrospective_signal": 0,
            "can_use_before_sanction": 0,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Flags sanction amounts exceeding the 95th percentile within District x Category peer groups."
        },
        {
            "signal_family": "FINANCIAL_TRANSACTION",
            "source_phase": "Phase 3C",
            "source_feature": "has_rapid_tranche",
            "source_file": "financial_work_analysis.csv",
            "lifecycle_availability": "EXECUTION",
            "is_retrospective_signal": 1,
            "can_use_before_sanction": 0,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Flags multiple expenditure vouchers disbursed within <= 3 calendar days."
        },
        # Family 3: Similar Work Evidence
        {
            "signal_family": "SIMILAR_WORK",
            "source_phase": "Phase 3D",
            "source_feature": "has_likely_same_physical",
            "source_file": "similar_work_pairs.csv",
            "lifecycle_availability": "PROPOSAL_AND_SANCTION",
            "is_retrospective_signal": 0,
            "can_use_before_sanction": 1,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Candidate classified as potentially sharing the same physical location, asset, and scope."
        },
        {
            "signal_family": "SIMILAR_WORK",
            "source_phase": "Phase 3D",
            "source_feature": "highest_similarity_tier",
            "source_file": "similar_work_pairs.csv",
            "lifecycle_availability": "PROPOSAL_AND_SANCTION",
            "is_retrospective_signal": 0,
            "can_use_before_sanction": 1,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Highest textual and contextual similarity tier (Critical, High, Medium, Low) across candidate pairs."
        },
        {
            "signal_family": "SIMILAR_WORK",
            "source_phase": "Phase 3D",
            "source_feature": "has_legitimate_repeated_type",
            "source_file": "similar_work_pairs.csv",
            "lifecycle_availability": "PROPOSAL_AND_SANCTION",
            "is_retrospective_signal": 0,
            "can_use_before_sanction": 1,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Distinguishes high textual similarity arising from standard repeated batch assets (e.g. solar lights)."
        },
        # Family 4: General Operational Evidence
        {
            "signal_family": "GENERAL_OPERATIONAL",
            "source_phase": "Phase 3E",
            "source_feature": "general_anomaly_score",
            "source_file": "general_anomalies_work.csv",
            "lifecycle_availability": "MULTIPLE_STAGES",
            "is_retrospective_signal": 0,
            "can_use_before_sanction": 1,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Multi-attribute additive anomaly score combining bursts, caps, dominance, and data quality."
        },
        {
            "signal_family": "GENERAL_OPERATIONAL",
            "source_phase": "Phase 3E",
            "source_feature": "is_same_day_sanc_burst",
            "source_file": "general_anomalies_work.csv",
            "lifecycle_availability": "SANCTION",
            "is_retrospective_signal": 0,
            "can_use_before_sanction": 0,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Implementing Authority issued >= 20 administrative sanctions on the same calendar date."
        },
        {
            "signal_family": "GENERAL_OPERATIONAL",
            "source_phase": "Phase 3E",
            "source_feature": "is_threshold_adjacent_sanction",
            "source_file": "general_anomalies_work.csv",
            "lifecycle_availability": "SANCTION",
            "is_retrospective_signal": 0,
            "can_use_before_sanction": 0,
            "can_use_during_execution": 1,
            "requires_completion_data": 0,
            "description": "Sanctioned amount falls within 5% below standard tender approval ceilings (₹10L, ₹25L, ₹50L)."
        },
        {
            "signal_family": "GENERAL_OPERATIONAL",
            "source_phase": "Phase 3E",
            "source_feature": "is_completed_without_date",
            "source_file": "general_anomalies_work.csv",
            "lifecycle_availability": "COMPLETION",
            "is_retrospective_signal": 1,
            "can_use_before_sanction": 0,
            "can_use_during_execution": 0,
            "requires_completion_data": 1,
            "description": "Completed status recorded in portal ledger but completion date field is null."
        }
    ]
    
    df_lineage = pd.DataFrame(lineage_records)
    summary = {
        "features_registered": len(df_lineage),
        "pre_sanction_available_count": int(df_lineage['can_use_before_sanction'].sum()),
        "execution_available_count": int(df_lineage['can_use_during_execution'].sum()),
        "retrospective_feature_count": int(df_lineage['is_retrospective_signal'].sum())
    }
    
    logger.info(f"Lineage audit registry created ({summary['features_registered']} features). "
                f"Pre-sanction viable: {summary['pre_sanction_available_count']}, "
                f"Retrospective: {summary['retrospective_feature_count']}")
    
    return df_lineage, summary
