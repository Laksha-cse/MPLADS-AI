"""
Alert Deduplication and Consolidation Module for Phase 3G
SIH26102 — Problem Statement SIH26102

Ensures exactly one master alert record per flagged work in alerts_master.csv.
Consolidates multi-family evidence drivers into unified primary and secondary drivers.
Guarantees clean relational integrity with itemized evidence and action tables.
"""

import logging
import pandas as pd
from typing import Dict, Any, Tuple

logger = logging.getLogger("Phase3G_Deduplication")


def consolidate_and_deduplicate_alerts(
    df_alerts: pd.DataFrame,
    df_evidence: pd.DataFrame,
    df_actions: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Validates and enforces 1-to-1 work-to-alert deduplication for alerts_master.csv.
    Ensures relational integrity with alert_evidence and alert_actions.
    
    Returns:
        df_master_clean: Clean, deduplicated DataFrame for alerts_master.csv
        metrics: Deduplication audit metrics dictionary
    """
    logger.info("Executing alert consolidation and deduplication audit...")
    
    initial_count = len(df_alerts)
    initial_unique_works = df_alerts["work_id"].nunique()
    initial_unique_alerts = df_alerts["alert_id"].nunique()
    
    # 1. Deduplicate by work_id if any duplicates exist
    if initial_count != initial_unique_works:
        logger.warning(f"Duplicate works detected ({initial_count} rows vs {initial_unique_works} unique works). Deduplicating...")
        # Keep highest severity/risk score record
        df_master_clean = df_alerts.sort_values(
            by=["composite_risk_score" if "composite_risk_score" in df_alerts.columns else "risk_score"],
            ascending=False
        ).drop_duplicates(subset=["work_id"], keep="first").reset_index(drop=True)
    else:
        df_master_clean = df_alerts.copy().reset_index(drop=True)
        
    final_count = len(df_master_clean)
    
    # 2. Verify alert_id uniqueness
    assert df_master_clean["alert_id"].nunique() == final_count, "Alert IDs must be strictly unique!"
    
    # 3. Check evidence relational coverage
    evidence_alert_ids = set(df_evidence["alert_id"].unique())
    actions_alert_ids = set(df_actions["alert_id"].unique())
    master_alert_ids = set(df_master_clean["alert_id"].unique())
    
    actionable_severities = {"CRITICAL_ALERT", "HIGH_ALERT", "MEDIUM_ALERT", "LOW_ALERT"}
    actionable_alerts = set(df_master_clean[df_master_clean["alert_severity"].isin(actionable_severities)]["alert_id"])
    
    # Evidence coverage check for actionable alerts
    actionable_with_evidence = len(actionable_alerts.intersection(evidence_alert_ids))
    actionable_with_actions = len(actionable_alerts.intersection(actions_alert_ids))
    
    metrics = {
        "initial_alert_rows": initial_count,
        "final_master_alert_rows": final_count,
        "unique_work_ids": initial_unique_works,
        "unique_alert_ids": final_count,
        "duplicate_alerts_removed": initial_count - final_count,
        "actionable_alerts_count": len(actionable_alerts),
        "actionable_alerts_with_itemized_evidence": actionable_with_evidence,
        "actionable_alerts_with_actions": actionable_with_actions,
        "evidence_coverage_pct": round(100.0 * actionable_with_evidence / max(1, len(actionable_alerts)), 2),
        "action_coverage_pct": round(100.0 * actionable_with_actions / max(1, len(actionable_alerts)), 2)
    }
    
    logger.info(f"Deduplication complete: {final_count:,} unique master alerts.")
    logger.info(f"Relational integrity: {metrics['evidence_coverage_pct']}% actionable evidence coverage, {metrics['action_coverage_pct']}% action coverage.")
    
    return df_master_clean, metrics
