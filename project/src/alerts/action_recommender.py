"""
Action Recommender Module for Phase 3G
SIH26102 — Problem Statement SIH26102

Generates evidence-driven administrative action directives from the controlled vocabulary.
Produces granular action directives for alert_actions.csv and synthesized recommendations.
"""

import logging
import pandas as pd
from typing import List, Dict, Any, Tuple

from .constants import ACTION_METADATA

logger = logging.getLogger("Phase3G_ActionRecommender")


def determine_actions_for_alert(alert_row: pd.Series) -> List[Dict[str, Any]]:
    """
    Determines specific administrative actions based on active evidence families and severity.
    
    Returns:
        actions: List of action dictionaries
    """
    alert_id = alert_row["alert_id"]
    work_id = alert_row["work_id"]
    sev = alert_row.get("alert_severity", "LOW_ALERT")
    a_type = alert_row.get("alert_type", "GENERAL_ANOMALY_ALERT")
    prim = alert_row.get("primary_driver", alert_row.get("primary_risk_driver", "NONE"))
    sec = alert_row.get("secondary_drivers", alert_row.get("secondary_risk_driver", "NONE"))
    h_cnt = int(alert_row.get("independent_high_signal_family_count", 0))
    
    actions = []
    
    # Critical Multi-Signal Cases -> Field inspection + Comprehensive documentary audit
    if sev == "CRITICAL_ALERT":
        actions.append({
            "alert_id": alert_id,
            "work_id": work_id,
            "action_code": "PRIORITIZE_FIELD_INSPECTION",
            "action_description": ACTION_METADATA["PRIORITIZE_FIELD_INSPECTION"]["description"],
            "action_priority": "IMMEDIATE",
            "target_authority": ACTION_METADATA["PRIORITIZE_FIELD_INSPECTION"]["target_authority"],
            "evidence_basis": f"Compound multi-signal risk across {h_cnt} independent families"
        })
        actions.append({
            "alert_id": alert_id,
            "work_id": work_id,
            "action_code": "VERIFY_PHYSICAL_PROGRESS",
            "action_description": ACTION_METADATA["VERIFY_PHYSICAL_PROGRESS"]["description"],
            "action_priority": "IMMEDIATE",
            "target_authority": ACTION_METADATA["VERIFY_PHYSICAL_PROGRESS"]["target_authority"],
            "evidence_basis": "Validation of actual asset existence and physical milestone status"
        })
        
    # Delay-driven actions
    if prim == "DELAY" or sec == "DELAY":
        prio = "HIGH" if sev in ["CRITICAL_ALERT", "HIGH_ALERT"] else "ROUTINE"
        actions.append({
            "alert_id": alert_id,
            "work_id": work_id,
            "action_code": "REVIEW_PROJECT_TIMELINE",
            "action_description": ACTION_METADATA["REVIEW_PROJECT_TIMELINE"]["description"],
            "action_priority": prio,
            "target_authority": ACTION_METADATA["REVIEW_PROJECT_TIMELINE"]["target_authority"],
            "evidence_basis": "Prolonged recommendation-to-sanction or active stagnation"
        })
        actions.append({
            "alert_id": alert_id,
            "work_id": work_id,
            "action_code": "REVIEW_SANCTION_RECORDS",
            "action_description": ACTION_METADATA["REVIEW_SANCTION_RECORDS"]["description"],
            "action_priority": prio,
            "target_authority": ACTION_METADATA["REVIEW_SANCTION_RECORDS"]["target_authority"],
            "evidence_basis": "Administrative timeline verification"
        })
        
    # Financial-driven actions
    if prim == "FINANCIAL" or sec == "FINANCIAL":
        prio = "HIGH" if sev in ["CRITICAL_ALERT", "HIGH_ALERT"] else "ROUTINE"
        actions.append({
            "alert_id": alert_id,
            "work_id": work_id,
            "action_code": "REVIEW_EXPENDITURE_DOCUMENTS",
            "action_description": ACTION_METADATA["REVIEW_EXPENDITURE_DOCUMENTS"]["description"],
            "action_priority": prio,
            "target_authority": ACTION_METADATA["REVIEW_EXPENDITURE_DOCUMENTS"]["target_authority"],
            "evidence_basis": "Expenditure disbursement cadence or progress mismatch"
        })
        actions.append({
            "alert_id": alert_id,
            "work_id": work_id,
            "action_code": "VERIFY_PAYMENT_RECORDS",
            "action_description": ACTION_METADATA["VERIFY_PAYMENT_RECORDS"]["description"],
            "action_priority": prio,
            "target_authority": ACTION_METADATA["VERIFY_PAYMENT_RECORDS"]["target_authority"],
            "evidence_basis": "Bank and treasury voucher verification"
        })
        
    # Similar-work driven actions
    if prim == "DUPLICATE" or sec == "DUPLICATE":
        prio = "HIGH" if sev in ["CRITICAL_ALERT", "HIGH_ALERT"] else "ROUTINE"
        actions.append({
            "alert_id": alert_id,
            "work_id": work_id,
            "action_code": "VERIFY_WORK_LOCATION",
            "action_description": ACTION_METADATA["VERIFY_WORK_LOCATION"]["description"],
            "action_priority": prio,
            "target_authority": ACTION_METADATA["VERIFY_WORK_LOCATION"]["target_authority"],
            "evidence_basis": "High textual/contextual candidate match in same district"
        })
        actions.append({
            "alert_id": alert_id,
            "work_id": work_id,
            "action_code": "VERIFY_ASSET_IDENTITY",
            "action_description": ACTION_METADATA["VERIFY_ASSET_IDENTITY"]["description"],
            "action_priority": prio,
            "target_authority": ACTION_METADATA["VERIFY_ASSET_IDENTITY"]["target_authority"],
            "evidence_basis": "Physical distinctness of asset confirmation"
        })
        
    # General operational driven actions
    if prim == "GENERAL" or sec == "GENERAL":
        prio = "HIGH" if sev in ["CRITICAL_ALERT", "HIGH_ALERT"] else "ROUTINE"
        actions.append({
            "alert_id": alert_id,
            "work_id": work_id,
            "action_code": "REVIEW_ADMINISTRATIVE_DATA",
            "action_description": ACTION_METADATA["REVIEW_ADMINISTRATIVE_DATA"]["description"],
            "action_priority": prio,
            "target_authority": ACTION_METADATA["REVIEW_ADMINISTRATIVE_DATA"]["target_authority"],
            "evidence_basis": "Batch approval, sub-ceiling clustering, or data-quality omission"
        })
        
    # Informational or fallback routine monitoring
    if not actions:
        actions.append({
            "alert_id": alert_id,
            "work_id": work_id,
            "action_code": "ROUTINE_MONITORING",
            "action_description": ACTION_METADATA["ROUTINE_MONITORING"]["description"],
            "action_priority": "INFORMATIONAL",
            "target_authority": ACTION_METADATA["ROUTINE_MONITORING"]["target_authority"],
            "evidence_basis": "Project parameters within standard operational baselines"
        })
        
    return actions


def generate_all_actions(df_alerts: pd.DataFrame) -> Tuple[pd.DataFrame, pd.Series]:
    """
    Generates the action ledger (alert_actions.csv) and primary action string for alerts_master.csv.
    
    Returns:
        df_actions: Granular action rows (one row per assigned action)
        s_action_strings: Series of concise primary action directives
    """
    logger.info("Generating granular administrative review actions...")
    
    all_action_records = []
    primary_action_strings = []
    
    for idx, row in df_alerts.iterrows():
        act_list = determine_actions_for_alert(row)
        all_action_records.extend(act_list)
        
        # Build concise primary string from top action
        top_act = act_list[0]
        action_summary = f"{top_act['action_code']}: {top_act['action_description']}"
        primary_action_strings.append(action_summary)
        
    df_actions = pd.DataFrame(all_action_records)
    s_action_strings = pd.Series(primary_action_strings, index=df_alerts.index, name="recommended_action")
    
    logger.info(f"Action generation complete: {len(df_actions):,} total actions mapped across {len(df_alerts):,} alerts.")
    
    return df_actions, s_action_strings
