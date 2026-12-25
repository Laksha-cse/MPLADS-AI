"""
General Anomaly Scoring & Explainable Triage Module
SIH26102 — Phase 3E General Anomaly Detection Analytics Layer

Computes transparent, defensible general anomaly scores [0 to 100] combining
independent operational, administrative, temporal, amount, and lifecycle signals.
Assigns mutually exclusive triage tiers and human-readable driver attribution.

GOVERNANCE NOTE:
The general anomaly score is a decision-support prioritization metric for human audit.
It is NOT a fraud score, and never represents probability of fraud or misconduct.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import (
    CRITICAL_ANOMALY_THRESHOLD,
    HIGH_ANOMALY_THRESHOLD,
    MEDIUM_ANOMALY_THRESHOLD,
    LOW_ANOMALY_THRESHOLD
)


def score_general_anomalies(
    df_combined: pd.DataFrame
) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series, pd.Series, pd.Series, pd.Series, Dict[str, Any]]:
    """
    Computes transparent general anomaly score, triage tiers, count, drivers, and leakage tags.
    
    Returns:
        scores: Series of scores [0.0 to 100.0]
        tiers: Series of triage tiers
        counts: Series of total anomaly flags triggered
        drivers: Series of pipe-delimited human-readable explanation strings
        stages: Series of lifecycle availability stages
        leakage_tiers: Series of leakage tier labels
        retrospective_flags: Series indicating retrospective vs early-stage flags
        summary: Statistical summary dictionary
    """
    scores = []
    tiers = []
    anomaly_counts = []
    drivers_list = []
    stages_list = []
    leakage_list = []
    retro_list = []
    
    for idx, row in df_combined.iterrows():
        pts = 0.0
        flags_active = 0
        reasons = []
        has_execution = False
        has_completion = False
        
        # 1. Peer Amount Outliers
        if row.get("is_peer_amount_outlier_p95", 0) == 1:
            pts += 15.0
            flags_active += 1
            reasons.append("PEER_AMOUNT_EXCEEDS_P95")
        if row.get("is_peer_amount_modz_outlier", 0) == 1:
            pts += 10.0
            flags_active += 1
            reasons.append("PEER_AMOUNT_MODIFIED_ZSCORE_GTE_3_5")
            
        # 2. Temporal Bursts & Fiscal Rush
        if row.get("is_extreme_rec_burst", 0) == 1:
            pts += 15.0
            flags_active += 1
            reasons.append("EXTREME_SAME_DAY_RECOMMENDATION_BURST_GTE_50")
        elif row.get("is_same_day_rec_burst", 0) == 1:
            pts += 10.0
            flags_active += 1
            reasons.append("SAME_DAY_RECOMMENDATION_BURST_GTE_20")
            
        if row.get("is_extreme_sanc_burst", 0) == 1:
            pts += 15.0
            flags_active += 1
            reasons.append("EXTREME_SAME_DAY_SANCTION_BURST_GTE_50")
        elif row.get("is_same_day_sanc_burst", 0) == 1:
            pts += 10.0
            flags_active += 1
            reasons.append("SAME_DAY_SANCTION_BURST_GTE_20")
            
        if row.get("is_same_day_comp_burst", 0) == 1:
            pts += 10.0
            flags_active += 1
            has_completion = True
            reasons.append("SAME_DAY_COMPLETION_BATCH_GTE_20")
            
        if row.get("is_fiscal_march_rush", 0) == 1:
            pts += 5.0
            flags_active += 1
            reasons.append("FISCAL_YEAR_END_MARCH_RUSH_SANCTION")
            
        # 3. Threshold-Adjacent Clustering
        if row.get("is_threshold_adjacent_sanction", 0) == 1:
            pts += 15.0
            flags_active += 1
            band = row.get("threshold_adjacent_band", "CAP")
            reasons.append(f"THRESHOLD_ADJACENT_SANCTION_{band}")
            
        # 4. Lifecycle Inconsistencies
        if row.get("is_completed_without_date", 0) == 1:
            pts += 15.0
            flags_active += 1
            has_completion = True
            reasons.append("COMPLETED_STATUS_WITHOUT_COMPLETION_DATE")
            
        if row.get("is_sanctioned_without_date", 0) == 1:
            pts += 5.0
            flags_active += 1
            reasons.append("SANCTIONED_STATUS_WITHOUT_SANCTION_DATE")
            
        # 5. Geographic Category Dominance
        if row.get("is_dominant_category_district", 0) == 1:
            pts += 10.0
            flags_active += 1
            reasons.append("DISTRICT_SECTOR_CATEGORY_DOMINANCE_GTE_80PCT")
            
        # 6. Administrative Concentration
        if row.get("is_high_volume_mp", 0) == 1:
            pts += 5.0
            flags_active += 1
            reasons.append("HIGH_VOLUME_LEGISLATOR_GTE_P95")
            
        if row.get("is_extreme_volume_ida", 0) == 1:
            pts += 5.0
            flags_active += 1
            reasons.append("EXTREME_VOLUME_IMPLEMENTING_AUTHORITY_GTE_P95")
            
        # 7. Vendor Implementation Breadth
        if row.get("is_cross_district_vendor", 0) == 1:
            pts += 5.0
            flags_active += 1
            has_execution = True
            reasons.append("PRIMARY_VENDOR_SERVES_GTE_5_DISTRICTS")
            
        if row.get("is_high_multi_project_vendor", 0) == 1:
            pts += 5.0
            flags_active += 1
            has_execution = True
            reasons.append("PRIMARY_VENDOR_SERVES_GTE_20_PROJECTS")
            
        # 8. Data Quality
        if row.get("is_truncated_short_description", 0) == 1:
            pts += 10.0
            flags_active += 1
            reasons.append("SEVERELY_TRUNCATED_DESCRIPTION_LT_10CHARS")
            
        final_score = round(min(100.0, pts), 2)
        
        # Mutually Exclusive Tier Assignment
        if final_score >= CRITICAL_ANOMALY_THRESHOLD:
            tier = "CRITICAL_ANOMALY_REVIEW"
        elif final_score >= HIGH_ANOMALY_THRESHOLD:
            tier = "HIGH_ANOMALY_REVIEW"
        elif final_score >= MEDIUM_ANOMALY_THRESHOLD:
            tier = "MEDIUM_ANOMALY_REVIEW"
        elif final_score >= LOW_ANOMALY_THRESHOLD:
            tier = "LOW_ANOMALY_REVIEW"
        else:
            tier = "STANDARD_PATTERN"
            
        reason_str = "|".join(reasons) if reasons else "STANDARD_PATTERN"
        
        # Determine Lifecycle Stage and Leakage Tier
        if has_completion:
            stg = "COMPLETION"
            l_tier = "TIER_4_COMPLETION"
            retro = 1
        elif has_execution:
            stg = "EXECUTION"
            l_tier = "TIER_3_EXECUTION"
            retro = 1
        elif pd.notna(row.get("sanction_amount")) or pd.notna(row.get("sanction_date")):
            stg = "SANCTION"
            l_tier = "TIER_2_SANCTION"
            retro = 0
        else:
            stg = "PROPOSAL"
            l_tier = "TIER_1_PROPOSAL"
            retro = 0
            
        scores.append(final_score)
        tiers.append(tier)
        anomaly_counts.append(flags_active)
        drivers_list.append(reason_str)
        stages_list.append(stg)
        leakage_list.append(l_tier)
        retro_list.append(retro)
        
    s_scores = pd.Series(scores, index=df_combined.index, name="general_anomaly_score")
    s_tiers = pd.Series(tiers, index=df_combined.index, name="general_anomaly_tier")
    s_counts = pd.Series(anomaly_counts, index=df_combined.index, name="anomaly_count")
    s_drivers = pd.Series(drivers_list, index=df_combined.index, name="major_anomaly_drivers")
    s_stages = pd.Series(stages_list, index=df_combined.index, name="lifecycle_availability_stage")
    s_leakage = pd.Series(leakage_list, index=df_combined.index, name="leakage_tier")
    s_retro = pd.Series(retro_list, index=df_combined.index, name="is_retrospective_signal")
    
    summary = {
        "tier_distribution": s_tiers.value_counts().to_dict(),
        "score_mean": round(float(s_scores.mean()), 2),
        "score_max": float(s_scores.max()),
        "works_with_at_least_one_anomaly": int((s_counts > 0).sum()),
        "stage_distribution": s_stages.value_counts().to_dict()
    }
    
    return s_scores, s_tiers, s_counts, s_drivers, s_stages, s_leakage, s_retro, summary
