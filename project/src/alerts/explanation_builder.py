"""
Explanation Builder Module for Phase 3G
SIH26102 — Problem Statement SIH26102

Generates transparent, evidence-based human-readable explanations for all alerts.
Adheres strictly to neutral, non-defamatory governance language.
"""

import logging
import pandas as pd
from typing import Dict, Any, Tuple

logger = logging.getLogger("Phase3G_ExplanationBuilder")


def build_alert_narratives(df_master_alert: pd.DataFrame) -> pd.DataFrame:
    """
    Constructs why_flagged, alert_summary, and evidence_explanation strings.
    
    Returns:
        df_narratives: DataFrame with alert_summary, why_flagged, and evidence_explanation
    """
    logger.info("Generating objective narrative explanations for all alerts...")
    
    summaries = []
    why_flagged_list = []
    evidence_explanations = []
    
    for idx, row in df_master_alert.iterrows():
        sev = str(row.get("alert_severity", "LOW_ALERT"))
        a_type = str(row.get("alert_type", "GENERAL_ANOMALY_ALERT"))
        prim = str(row.get("primary_driver", row.get("primary_risk_driver", "NONE")))
        sec = str(row.get("secondary_drivers", row.get("secondary_risk_driver", "NONE")))
        score = float(row.get("risk_score", row.get("composite_risk_score", 0.0)))
        h_cnt = int(row.get("independent_high_signal_family_count", 0))
        temp_stat = str(row.get("temporal_status", "Concurrent monitoring evidence"))
        
        # 1. Alert Summary
        if a_type == "MULTI_SIGNAL_ALERT":
            summary_txt = f"{sev.replace('_', ' ').title()}: Compound multi-signal pattern spanning {h_cnt} independent evidence families ({prim} + {sec})."
        elif a_type == "DELAY_ALERT":
            summary_txt = f"{sev.replace('_', ' ').title()}: Prolonged administrative or execution duration exceeding peer benchmarks."
        elif a_type == "FINANCIAL_ALERT":
            summary_txt = f"{sev.replace('_', ' ').title()}: Financial disbursement anomaly requiring payment ledger and progress verification."
        elif a_type == "SIMILAR_WORK_ALERT":
            summary_txt = f"{sev.replace('_', ' ').title()}: High-similarity work candidate requiring on-site asset and physical location verification."
        elif a_type == "GENERAL_ANOMALY_ALERT":
            summary_txt = f"{sev.replace('_', ' ').title()}: Procedural allocation or administrative concentration pattern warranting review."
        else:
            summary_txt = "Informational monitoring record: Normal operational baseline across observable milestones."
            
        # 2. Why Flagged (Factual & Evidence-Based)
        reasons = []
        if prim == "DELAY":
            reasons.append("recommendation-to-sanction or sanction-to-completion duration significantly exceeds historical peer percentiles")
        elif prim == "FINANCIAL":
            reasons.append("expenditure disbursement pace diverges from reported physical progress or exhibits unusual transaction cadence")
        elif prim == "DUPLICATE":
            reasons.append("work description and contextual metadata exhibit high semantic similarity to another project in the same district")
        elif prim == "GENERAL":
            reasons.append("administrative approvals cluster in bulk batches or amounts sit immediately adjacent to administrative ceilings")
            
        if sec != "NONE" and sec != prim:
            if sec == "DELAY":
                reasons.append("compounded by project milestone stagnation")
            elif sec == "FINANCIAL":
                reasons.append("compounded by unusual financial expenditure patterns")
            elif sec == "DUPLICATE":
                reasons.append("compounded by similar-work candidate matching")
            elif sec == "GENERAL":
                reasons.append("compounded by administrative tranche concentration")
                
        if reasons:
            why_txt = f"Work flagged because {' and '.join(reasons)}."
        else:
            why_txt = row.get("risk_explanation", "Routine administrative pattern.")
            
        # 3. Evidence Explanation
        trig = str(row.get("evidence_families_triggered", "NONE"))
        ev_txt = f"Evidence basis: Composite risk score of {score:.2f} ({sev}) based on {trig} evidence families. {temp_stat}."
        
        summaries.append(summary_txt)
        why_flagged_list.append(why_txt)
        evidence_explanations.append(ev_txt)
        
    df_narratives = pd.DataFrame({
        "alert_summary": summaries,
        "why_flagged": why_flagged_list,
        "evidence_explanation": evidence_explanations
    }, index=df_master_alert.index)
    
    return df_narratives
