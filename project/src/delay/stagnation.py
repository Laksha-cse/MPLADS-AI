"""
Active Project Stagnation & Bottleneck Analytics Module
Analyzes uncompleted and ongoing works using an explicit snapshot cut-off date (2026-08-27),
benchmarking active elapsed durations against empirical peer completion percentiles.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import (
    SNAPSHOT_REFERENCE_DATE,
    SEVERE_SANCTION_DELAY_DAYS,
    ANNUAL_DELAY_DAYS,
    EXTREME_STAGNATION_DAYS
)


def analyze_active_project_stagnation(
    df_master: pd.DataFrame,
    comp_peer_lookup: Dict[str, Dict[str, Any]]
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Evaluates ongoing, uncompleted, and stalled projects against empirical peer benchmarks.
    
    Returns:
        stagnation_feats: Project-level stagnation indicators and active duration metrics
        stagnation_summary: Aggregate census of ongoing stagnation profiles
    """
    df = df_master.copy()
    ref_dt = pd.to_datetime(SNAPSHOT_REFERENCE_DATE)
    
    sanc_dt = pd.to_datetime(df["sanction_date"], errors="coerce")
    rec_dt = pd.to_datetime(df["recommended_date"], errors="coerce")
    
    is_comp = (df["is_completed"] == True) | (df["current_work_status"] == "Work Completed")
    is_ongoing = ~is_comp
    
    # Active duration from sanction date (for sanctioned ongoing works)
    active_days_from_sanc = np.where(
        is_ongoing & sanc_dt.notna(),
        (ref_dt - sanc_dt).dt.days,
        np.nan
    )
    
    # Active duration from recommendation date (for unsanctioned proposals)
    active_days_from_rec = np.where(
        is_ongoing & sanc_dt.isna() & rec_dt.notna(),
        (ref_dt - rec_dt).dt.days,
        np.nan
    )
    
    # Effective active duration (prefer from sanction, fallback to recommendation)
    effective_active_days = pd.Series(active_days_from_sanc).combine_first(pd.Series(active_days_from_rec)).values
    
    feats = pd.DataFrame(index=df.index)
    feats["is_ongoing_work"] = is_ongoing.astype(int)
    feats["active_duration_days"] = effective_active_days
    feats["active_duration_origin"] = np.where(
        is_ongoing & sanc_dt.notna(),
        "SANCTION_DATE",
        np.where(is_ongoing & rec_dt.notna(), "RECOMMENDATION_DATE", "UNKNOWN")
    )
    
    p50_comp_list, p75_comp_list, p90_comp_list, p95_comp_list = [], [], [], []
    stagnation_tier_list = []
    prolonged_list = []
    extreme_prolonged_list = []
    stagnation_reason_list = []
    
    global_comp = comp_peer_lookup.get("GLOBAL_ALL")
    
    for idx, row in df.iterrows():
        ongoing = is_ongoing.loc[idx]
        d = effective_active_days[idx]
        status = str(row.get("current_work_status", "Unknown"))
        
        if not ongoing or pd.isna(d):
            p50_comp_list.append(np.nan)
            p75_comp_list.append(np.nan)
            p90_comp_list.append(np.nan)
            p95_comp_list.append(np.nan)
            stagnation_tier_list.append("NOT_APPLICABLE_COMPLETED" if not ongoing else "UNKNOWN_NO_DATES")
            prolonged_list.append(np.nan)
            extreme_prolonged_list.append(np.nan)
            stagnation_reason_list.append("COMPLETED_OR_HISTORICAL" if not ongoing else "NO_DATES_RECORDED")
            continue
            
        cat = str(row.get("work_category", "Normal/Others")) if pd.notna(row.get("work_category")) else "Normal/Others"
        st = str(row.get("state", "Unknown")) if pd.notna(row.get("state")) else "Unknown"
        pg = f"{cat} | {st}"
        
        default_bench = {"p50": 224.5, "p75": 390.0, "p90": 554.0, "p95": 706.0}
        bench = comp_peer_lookup.get(pg, comp_peer_lookup.get(f"{cat} | NATIONAL", global_comp))
        if bench is None:
            bench = default_bench
            
        p50 = bench.get("p50", 224.5)
        p75 = bench.get("p75", 390.0)
        p90 = bench.get("p90", 554.0)
        p95 = bench.get("p95", 706.0)
        
        p50_comp_list.append(p50)
        p75_comp_list.append(p75)
        p90_comp_list.append(p90)
        p95_comp_list.append(p95)
        
        # Benchmark active elapsed age against historical peer completion duration
        if d <= p75:
            tier = "ACTIVE_NORMAL"
            is_prol = 0
            is_ext = 0
        elif d <= p90:
            tier = "PROLONGED_ACTIVE"
            is_prol = 1
            is_ext = 0
        elif d <= p95:
            tier = "VERY_PROLONGED_ACTIVE"
            is_prol = 1
            is_ext = 1
        else:
            tier = "EXTREME_PROLONGED_ACTIVE"
            is_prol = 1
            is_ext = 1
            
        stagnation_tier_list.append(tier)
        prolonged_list.append(is_prol)
        extreme_prolonged_list.append(is_ext)
        
        # Reason diagnosis based on portal status
        if status == "Physical Inspection":
            reason = "STALLED_IN_PHYSICAL_INSPECTION"
        elif status == "Vendor Identification":
            reason = "STALLED_IN_VENDOR_PROCUREMENT"
        elif status == "Work partially Completed":
            reason = "STALLED_IN_PARTIAL_EXECUTION"
        elif status in ["Sanction", "Sanctioned"]:
            reason = "STALLED_POST_SANCTION_UNSTARTED"
        elif "Payment" in status:
            reason = "STALLED_IN_PAYMENT_SETTLEMENT"
        elif row.get("work_id_status") == "UNSANCTIONED_PROPOSAL":
            reason = "PROLONGED_UNSANCTIONED_PROPOSAL"
        else:
            reason = "PROLONGED_ONGOING_EXECUTION"
        stagnation_reason_list.append(reason)
        
    feats["peer_completion_p50_days"] = p50_comp_list
    feats["peer_completion_p75_days"] = p75_comp_list
    feats["peer_completion_p90_days"] = p90_comp_list
    feats["peer_completion_p95_days"] = p95_comp_list
    feats["active_stagnation_tier"] = stagnation_tier_list
    feats["is_prolonged_active"] = prolonged_list
    feats["is_extreme_prolonged_active"] = extreme_prolonged_list
    feats["stagnation_bottleneck_reason"] = stagnation_reason_list
    
    # Ongoing Summary Statistics
    valid_active_sanc = feats[feats["is_ongoing_work"] == 1]["active_duration_days"].dropna()
    summary = {
        "metric_name": "ongoing_works_active_stagnation_analysis",
        "snapshot_reference_date": SNAPSHOT_REFERENCE_DATE,
        "total_ongoing_works": int(is_ongoing.sum()),
        "ongoing_with_active_dates": int(len(valid_active_sanc)),
        "ongoing_mean_active_days": round(float(valid_active_sanc.mean()), 2),
        "ongoing_median_active_days": float(valid_active_sanc.median()),
        "ongoing_p75_active_days": float(np.percentile(valid_active_sanc, 75)),
        "ongoing_p90_active_days": float(np.percentile(valid_active_sanc, 90)),
        "ongoing_max_active_days": float(valid_active_sanc.max()),
        "count_prolonged_active": int((feats["is_prolonged_active"] == 1).sum()),
        "count_extreme_prolonged_active": int((feats["is_extreme_prolonged_active"] == 1).sum()),
        "count_active_exceeds_1_year": int((valid_active_sanc > ANNUAL_DELAY_DAYS).sum()),
        "count_active_exceeds_2_years": int((valid_active_sanc > EXTREME_STAGNATION_DAYS).sum())
    }
    
    return feats, summary
