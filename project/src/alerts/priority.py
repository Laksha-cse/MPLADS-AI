"""
Priority Ranking Module for Phase 3G
SIH26102 — Problem Statement SIH26102

Deterministic review priority assignment following Step 12 hierarchy.
Preserves Phase 3F composite risk score as the sole authoritative score.
Extracts top 500 operational alerts for priority_alert_queue.csv.
"""

import logging
import pandas as pd
import numpy as np
from typing import Tuple

logger = logging.getLogger("Phase3G_Priority")


def assign_review_priority(df_alerts: pd.DataFrame) -> pd.DataFrame:
    """
    Assigns deterministic review priority and priority ranking following:
    1. Critical multi-signal cases
    2. High-risk multi-signal cases
    3. High-risk single-family cases
    4. Medium-risk cases
    5. Low-risk cases
    6. Informational cases
    
    Orders works strictly by:
    (priority_tier_rank ASC, composite_risk_score DESC, evidence_coverage_score DESC)
    
    Returns:
        df_sorted: DataFrame with 'review_priority' and 'priority_rank' columns added,
                   sorted strictly by operational urgency.
    """
    logger.info("Computing deterministic review priority hierarchy...")
    
    df = df_alerts.copy()
    
    priority_labels = []
    priority_order = []
    
    for idx, row in df.iterrows():
        sev = str(row.get("alert_severity", "LOW_ALERT"))
        a_type = str(row.get("alert_type", "GENERAL_ANOMALY_ALERT"))
        
        if sev == "CRITICAL_ALERT":
            if a_type == "MULTI_SIGNAL_ALERT":
                priority_labels.append("P1_CRITICAL_MULTI_SIGNAL")
                priority_order.append(1)
            else:
                priority_labels.append("P1_CRITICAL_SINGLE_SIGNAL")
                priority_order.append(1)
        elif sev == "HIGH_ALERT":
            if a_type == "MULTI_SIGNAL_ALERT":
                priority_labels.append("P2_HIGH_MULTI_SIGNAL")
                priority_order.append(2)
            else:
                priority_labels.append("P3_HIGH_SINGLE_SIGNAL")
                priority_order.append(3)
        elif sev == "MEDIUM_ALERT":
            priority_labels.append("P4_MEDIUM_REVIEW")
            priority_order.append(4)
        elif sev == "LOW_ALERT":
            priority_labels.append("P5_LOW_REVIEW")
            priority_order.append(5)
        elif sev == "INFORMATIONAL":
            priority_labels.append("P6_INFORMATIONAL")
            priority_order.append(6)
        else:
            priority_labels.append("P7_INSUFFICIENT_EVIDENCE")
            priority_order.append(7)
            
    df["review_priority"] = priority_labels
    df["_priority_order"] = priority_order
    
    # Sort deterministically
    score_col = "risk_score" if "risk_score" in df.columns else "composite_risk_score"
    cov_col = "evidence_coverage" if "evidence_coverage" in df.columns else "evidence_coverage_score"
    
    df = df.sort_values(
        by=["_priority_order", score_col, cov_col, "work_id"],
        ascending=[True, False, False, True]
    ).reset_index(drop=True)
    
    df["priority_rank"] = np.arange(1, len(df) + 1)
    df.drop(columns=["_priority_order"], inplace=True)
    
    logger.info("Review priority assignment complete:")
    counts = df["review_priority"].value_counts().to_dict()
    for k, v in counts.items():
        logger.info(f"  {k}: {v:,} alerts")
        
    return df


def extract_priority_alert_queue(df_prioritized: pd.DataFrame, top_n: int = 500) -> pd.DataFrame:
    """
    Extracts top N actionable alerts for priority_alert_queue.csv.
    Filters out INFORMATIONAL and INSUFFICIENT_EVIDENCE.
    
    Returns:
        df_queue: Top N prioritized actionable alerts
    """
    logger.info(f"Extracting top {top_n} operational review alerts for priority_alert_queue.csv...")
    
    # Filter for actionable alerts only
    actionable_df = df_prioritized[
        df_prioritized["alert_severity"].isin(["CRITICAL_ALERT", "HIGH_ALERT", "MEDIUM_ALERT", "LOW_ALERT"])
    ].copy()
    
    df_queue = actionable_df.head(top_n).copy()
    df_queue["queue_rank"] = np.arange(1, len(df_queue) + 1)
    
    logger.info(f"Priority queue extracted: {len(df_queue)} records (rank 1 to {len(df_queue)}).")
    return df_queue
