"""
Alert Rules and Classification Module for Phase 3G
SIH26102 — Problem Statement SIH26102

Deterministic rules mapping Phase 3F risk outputs to alert types and severities.
Enforces safeguards against false positives and prevents single-attribute inflation.
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

from .constants import (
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
    SEVERITY_INFORMATIONAL,
    TIER_TO_SEVERITY_MAP
)

logger = logging.getLogger("Phase3G_AlertRules")


def classify_alert(row: pd.Series) -> Tuple[str, str, str]:
    """
    Classifies a work into an alert type, severity, and temporal status.
    
    Returns:
        alert_type: Controlled alert category string
        alert_severity: Controlled severity string
        temporal_status: Description of whether evidence is concurrent or retrospective
    """
    tier = str(row.get("risk_tier", "STANDARD_REVIEW"))
    primary_driver = str(row.get("primary_risk_driver", "NONE"))
    cross_flag = int(row.get("cross_signal_escalation_flag", 0))
    high_fams = int(row.get("independent_high_signal_family_count", 0))
    retro_flag = int(row.get("retrospective_flag", 0))
    
    # 1. Map Severity
    severity = TIER_TO_SEVERITY_MAP.get(tier, SEVERITY_INFORMATIONAL)
    
    # 2. Map Alert Type
    if cross_flag == 1 or high_fams >= 2:
        alert_type = ALERT_TYPE_MULTI_SIGNAL
    elif primary_driver == "DELAY":
        alert_type = ALERT_TYPE_DELAY
    elif primary_driver == "FINANCIAL":
        alert_type = ALERT_TYPE_FINANCIAL
    elif primary_driver == "DUPLICATE":
        alert_type = ALERT_TYPE_SIMILAR_WORK
    elif primary_driver == "GENERAL":
        alert_type = ALERT_TYPE_GENERAL_ANOMALY
    else:
        alert_type = ALERT_TYPE_INFORMATIONAL
        
    # 3. Determine Temporal Status
    if retro_flag == 1 or row.get("requires_completion_data", 0) == 1:
        temp_status = "Retrospective evidence — includes post-completion data"
    else:
        temp_status = "Concurrent monitoring evidence — observable during project execution"
        
    return alert_type, severity, temp_status


def apply_alert_classification(df_scored: pd.DataFrame) -> pd.DataFrame:
    """
    Applies alert classification rules across all scored works.
    
    Returns:
        df_classified: DataFrame with alert_type, alert_severity, and temporal_status
    """
    logger.info("Applying alert classification rules across master records...")
    
    alert_types = []
    severities = []
    temp_statuses = []
    
    for idx, row in df_scored.iterrows():
        a_type, a_sev, t_stat = classify_alert(row)
        alert_types.append(a_type)
        severities.append(a_sev)
        temp_statuses.append(t_stat)
        
    df_classified = pd.DataFrame({
        "alert_type": alert_types,
        "alert_severity": severities,
        "temporal_status": temp_statuses
    }, index=df_scored.index)
    
    logger.info(f"Classification complete. Severity distribution: {df_classified['alert_severity'].value_counts().to_dict()}")
    logger.info(f"Alert type distribution: {df_classified['alert_type'].value_counts().to_dict()}")
    
    return df_classified
