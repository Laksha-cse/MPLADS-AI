"""
Evidence Builder Module for Phase 3G
SIH26102 — Problem Statement SIH26102

Constructs granular, auditable evidence records supporting each alert.
Outputs detailed rows for alert_evidence.csv mapping exact observed values,
thresholds, family scores, and source phase provenance.
"""

import logging
import pandas as pd
import numpy as np
from typing import List, Dict, Any, Tuple

logger = logging.getLogger("Phase3G_EvidenceBuilder")


def safe_int(val: Any, default: int = 0) -> int:
    """Safely converts a value or NaN to an integer."""
    if val is None or pd.isna(val):
        return default
    try:
        return int(float(val))
    except (ValueError, TypeError):
        return default


def safe_float(val: Any, default: float = 0.0) -> float:
    """Safely converts a value or NaN to a float."""
    if val is None or pd.isna(val):
        return default
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def build_alert_evidence_records(
    df_alerts: pd.DataFrame,
    df_unified: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Constructs granular evidence rows for every alert.
    
    Returns:
        df_evidence: DataFrame of granular evidence records (one row per evidence item)
        summary: Evidence construction metadata dictionary
    """
    logger.info("Constructing itemized evidence ledger for all generated alerts...")
    
    evidence_rows = []
    
    # Pre-index df_unified by surrogate_work_id for guaranteed unique O(1) lookup
    if "surrogate_work_id" in df_unified.columns:
        unified_dict = df_unified.set_index("surrogate_work_id").to_dict(orient="index")
    elif "work_id" in df_unified.columns:
        unified_dict = df_unified.drop_duplicates(subset=["work_id"]).set_index("work_id").to_dict(orient="index")
    else:
        unified_dict = {}
    
    for idx, alert_row in df_alerts.iterrows():
        alert_id = alert_row["alert_id"]
        work_id = alert_row["work_id"]
        surr_id = alert_row.get("surrogate_work_id", work_id)
        start_ev_count = len(evidence_rows)
        
        # Fast lookup in unified dict
        u_row = unified_dict.get(surr_id, alert_row.to_dict())
        
        s_del = safe_float(alert_row.get("normalized_delay_score", 0.0))
        s_fin = safe_float(alert_row.get("normalized_financial_score", 0.0))
        s_dup = safe_float(alert_row.get("normalized_duplicate_score", 0.0))
        s_gen = safe_float(alert_row.get("normalized_general_score", 0.0))
        
        # --- 1. Delay Evidence Items ---
        if safe_int(alert_row.get("observable_delay_signal", 0)) == 1 and s_del >= 20.0:
            stag_tier = str(u_row.get("active_stagnation_tier", "NORMAL"))
            is_bottleneck = safe_int(u_row.get("is_sanction_administrative_bottleneck", 0))
            is_comp_outlier = safe_int(u_row.get("is_completion_duration_outlier", 0))
            days_rec_sanc = u_row.get("days_recommend_to_sanction", np.nan)
            active_days = u_row.get("active_duration_days", np.nan)
            
            if is_bottleneck == 1:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "LIFECYCLE_DELAY",
                    "signal_name": "SANCTION_ADMINISTRATIVE_BOTTLENECK",
                    "observed_value": f"{safe_int(days_rec_sanc)} days to sanction" if pd.notna(days_rec_sanc) else "Prolonged sanction delay",
                    "threshold_benchmark": "> 180 days and > peer p95 duration",
                    "family_normalized_score": s_del,
                    "is_high_strength_signal": int(s_del >= 60.0),
                    "is_retrospective": 0,
                    "source_phase": "Phase 3B",
                    "evidence_context": "Recommendation-to-sanction duration substantially exceeded normative statutory timeline."
                })
            elif stag_tier in ["EXTREME_PROLONGED_ACTIVE", "PROLONGED_ACTIVE"]:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "LIFECYCLE_DELAY",
                    "signal_name": "ACTIVE_PROJECT_STAGNATION",
                    "observed_value": f"{safe_int(active_days)} active days ({stag_tier})" if pd.notna(active_days) else stag_tier,
                    "threshold_benchmark": "Kaplan-Meier right-censored duration > peer p90",
                    "family_normalized_score": s_del,
                    "is_high_strength_signal": int(s_del >= 60.0),
                    "is_retrospective": 1,
                    "source_phase": "Phase 3B",
                    "evidence_context": "Active uncompleted work duration exceeds peer historical completion benchmarks."
                })
            elif is_comp_outlier == 1:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "LIFECYCLE_DELAY",
                    "signal_name": "COMPLETION_DURATION_OUTLIER",
                    "observed_value": "Completed project duration > peer p95",
                    "threshold_benchmark": "> 95th percentile peer duration",
                    "family_normalized_score": s_del,
                    "is_high_strength_signal": int(s_del >= 60.0),
                    "is_retrospective": 1,
                    "source_phase": "Phase 3B",
                    "evidence_context": "Sanction-to-completion elapsed time is significantly higher than completed peer projects."
                })
            else:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "LIFECYCLE_DELAY",
                    "signal_name": "MODERATE_LIFECYCLE_DELAY",
                    "observed_value": f"Score {s_del:.1f}",
                    "threshold_benchmark": "Normalized delay score >= 20.0",
                    "family_normalized_score": s_del,
                    "is_high_strength_signal": 0,
                    "is_retrospective": 0,
                    "source_phase": "Phase 3B",
                    "evidence_context": "Project exhibited moderate recommendation or execution delay relative to peer norms."
                })
                
        # --- 2. Financial Evidence Items ---
        if safe_int(alert_row.get("observable_financial_signal", 0)) == 1 and s_fin >= 15.0:
            mismatch = safe_int(u_row.get("expenditure_to_progress_mismatch_flag", 0))
            peer_outlier = safe_int(u_row.get("is_sanction_peer_outlier_p95", 0))
            rapid_tx = safe_int(u_row.get("has_rapid_tranche", 0))
            
            if mismatch == 1:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "FINANCIAL_TRANSACTION",
                    "signal_name": "EXPENDITURE_PROGRESS_MISMATCH",
                    "observed_value": "> 90% cumulative expenditure with minimal physical progress",
                    "threshold_benchmark": "Disbursement ratio >= 0.90 with stalled physical stage",
                    "family_normalized_score": s_fin,
                    "is_high_strength_signal": 1,
                    "is_retrospective": 1,
                    "source_phase": "Phase 3C",
                    "evidence_context": "Substantial fund disbursement recorded while recorded physical progress remains incomplete."
                })
            if peer_outlier == 1:
                amt = u_row.get("sanction_amount", np.nan)
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "FINANCIAL_TRANSACTION",
                    "signal_name": "SANCTION_PEER_AMOUNT_OUTLIER",
                    "observed_value": f"₹{safe_float(amt):,.2f}" if pd.notna(amt) else "Outlier Amount",
                    "threshold_benchmark": "> 95th percentile within District x Category peer group",
                    "family_normalized_score": s_fin,
                    "is_high_strength_signal": int(s_fin >= 40.0),
                    "is_retrospective": 0,
                    "source_phase": "Phase 3C",
                    "evidence_context": "Sanctioned amount is substantially higher than comparable peer works in the same district and sector."
                })
            if rapid_tx == 1:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "FINANCIAL_TRANSACTION",
                    "signal_name": "RAPID_TRANCHE_DISBURSEMENT",
                    "observed_value": "Multiple payment vouchers disbursed within <= 3 days",
                    "threshold_benchmark": "Voucher cadence <= 3 calendar days",
                    "family_normalized_score": s_fin,
                    "is_high_strength_signal": 0,
                    "is_retrospective": 1,
                    "source_phase": "Phase 3C",
                    "evidence_context": "Unusual payment cadence involving back-to-back disbursement tranches."
                })
            if mismatch == 0 and peer_outlier == 0 and rapid_tx == 0:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "FINANCIAL_TRANSACTION",
                    "signal_name": "FINANCIAL_ANOMALY_EVIDENCE",
                    "observed_value": f"Score {s_fin:.1f}",
                    "threshold_benchmark": "Normalized financial score >= 15.0",
                    "family_normalized_score": s_fin,
                    "is_high_strength_signal": int(s_fin >= 40.0),
                    "is_retrospective": 1,
                    "source_phase": "Phase 3C",
                    "evidence_context": "Financial transaction anomaly or vendor concentration pattern observed."
                })
                
        # --- 3. Similar Work Evidence Items ---
        if safe_int(alert_row.get("observable_duplicate_signal", 0)) == 1 and s_dup >= 15.0:
            is_likely_same = safe_int(u_row.get("has_likely_same_physical", 0))
            sim_tier = str(u_row.get("highest_similarity_tier", "MEDIUM_SIMILARITY"))
            
            if is_likely_same == 1:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "SIMILAR_WORK",
                    "signal_name": "LIKELY_SAME_PHYSICAL_WORK_CANDIDATE",
                    "observed_value": f"High lexical & semantic similarity ({sim_tier}) in same district",
                    "threshold_benchmark": "Matching location, category, and closely matching amount/dates",
                    "family_normalized_score": s_dup,
                    "is_high_strength_signal": 1,
                    "is_retrospective": 0,
                    "source_phase": "Phase 3D",
                    "evidence_context": "Work candidate exhibits potential spatial and scope overlap with another project requiring on-site asset verification."
                })
            else:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "SIMILAR_WORK",
                    "signal_name": "REPEATED_OR_SIMILAR_WORK_DESCRIPTION",
                    "observed_value": f"Similarity Tier: {sim_tier}",
                    "threshold_benchmark": "High textual cosine overlap (> 0.85)",
                    "family_normalized_score": s_dup,
                    "is_high_strength_signal": 0,
                    "is_retrospective": 0,
                    "source_phase": "Phase 3D",
                    "evidence_context": "Work description closely matches standard repeated phrasing across projects."
                })
                
        # --- 4. General Operational Evidence Items ---
        if s_gen >= 20.0:
            is_rec_burst = safe_int(u_row.get("is_same_day_rec_burst", 0))
            is_sanc_burst = safe_int(u_row.get("is_same_day_sanc_burst", 0))
            is_comp_no_date = safe_int(u_row.get("is_completed_without_date", 0))
            is_thresh = safe_int(u_row.get("is_threshold_adjacent_sanction", 0))
            band = str(u_row.get("threshold_adjacent_band", "CAP"))
            is_dominant = safe_int(u_row.get("is_dominant_category_district", 0))
            
            if is_rec_burst == 1 or is_sanc_burst == 1:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "GENERAL_OPERATIONAL",
                    "signal_name": "TEMPORAL_BURST_BATCH_PROCESSING",
                    "observed_value": "Bulk same-day proposals or administrative sanctions",
                    "threshold_benchmark": ">= 20 works approved/recommended on single calendar date",
                    "family_normalized_score": s_gen,
                    "is_high_strength_signal": int(s_gen >= 50.0),
                    "is_retrospective": 0,
                    "source_phase": "Phase 3E",
                    "evidence_context": "Large omnibus tranche processed simultaneously on a single calendar date."
                })
            if is_thresh == 1:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "GENERAL_OPERATIONAL",
                    "signal_name": "THRESHOLD_ADJACENT_AMOUNT_CLUSTERING",
                    "observed_value": f"Sanction in sub-ceiling band: {band}",
                    "threshold_benchmark": "Within 5% below standard tender/sanction ceiling (₹10L, ₹25L, or ₹50L)",
                    "family_normalized_score": s_gen,
                    "is_high_strength_signal": 0,
                    "is_retrospective": 0,
                    "source_phase": "Phase 3E",
                    "evidence_context": "Sanctioned amount clusters immediately beneath administrative approval ceilings."
                })
            if is_comp_no_date == 1:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "GENERAL_OPERATIONAL",
                    "signal_name": "COMPLETED_STATUS_WITHOUT_COMPLETION_DATE",
                    "observed_value": "Status indicates completion but date ledger entry is NULL",
                    "threshold_benchmark": "Lifecycle metadata completeness requirement",
                    "family_normalized_score": s_gen,
                    "is_high_strength_signal": 0,
                    "is_retrospective": 1,
                    "source_phase": "Phase 3E",
                    "evidence_context": "Work has completed status but a missing completion date; this is a data-quality inconsistency requiring administrative verification."
                })
            if is_dominant == 1:
                evidence_rows.append({
                    "alert_id": alert_id,
                    "work_id": work_id,
                    "evidence_family": "GENERAL_OPERATIONAL",
                    "signal_name": "DISTRICT_SECTOR_CATEGORY_DOMINANCE",
                    "observed_value": "Sector accounts for >= 80% of district portfolio",
                    "threshold_benchmark": "Single category >= 80% share in districts with >= 20 works",
                    "family_normalized_score": s_gen,
                    "is_high_strength_signal": 0,
                    "is_retrospective": 0,
                    "source_phase": "Phase 3E",
                    "evidence_context": "Heavily skewed sectoral concentration in district MPLADS allocation."
                })
                
        # Fallback if no specific sub-item was added for an alert
        if len(evidence_rows) == start_ev_count:
            prim = alert_row.get("primary_risk_driver", "GENERAL")
            evidence_rows.append({
                "alert_id": alert_id,
                "work_id": work_id,
                "evidence_family": f"{prim}_FAMILY",
                "signal_name": f"{prim}_PRIMARY_DRIVER",
                "observed_value": f"Composite score: {safe_float(alert_row.get('composite_risk_score', 0)):.2f}",
                "threshold_benchmark": f"Review tier threshold ({alert_row.get('risk_tier', 'LOW_REVIEW')})",
                "family_normalized_score": safe_float(alert_row.get(f"normalized_{prim.lower()}_score", 0.0)),
                "is_high_strength_signal": int(safe_int(alert_row.get("independent_high_signal_family_count", 0)) >= 1),
                "is_retrospective": safe_int(alert_row.get("retrospective_flag", 0)),
                "source_phase": "Phase 3F",
                "evidence_context": str(alert_row.get("risk_explanation", "General operational review candidate."))
            })
            
    df_evidence = pd.DataFrame(evidence_rows)
    summary = {
        "total_evidence_records": len(df_evidence),
        "unique_alerts_with_evidence": df_evidence["alert_id"].nunique(),
        "families_represented": df_evidence["evidence_family"].value_counts().to_dict(),
        "retrospective_evidence_count": int(df_evidence["is_retrospective"].sum())
    }
    
    logger.info(f"Evidence builder complete: {len(df_evidence):,} evidence records constructed across {summary['unique_alerts_with_evidence']:,} alerts.")
    
    return df_evidence, summary
