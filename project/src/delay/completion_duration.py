"""
Sanction-to-Completion Execution Duration Analytics Module
Computes physical execution durations for completed projects where both sanction
and completion milestones are recorded, establishing peer-group velocity percentiles.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .peer_benchmarks import build_peer_group_benchmarks


def analyze_sanction_to_completion(
    df_master: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any], pd.DataFrame]:
    """
    Executes execution duration analysis for completed works.
    
    Returns:
        comp_feats: Project-level features for completed duration
        comp_summary: Master statistical distribution summary
        peer_benchmark_df: Benchmark table by peer group
    """
    df = df_master.copy()
    sanc_dt = pd.to_datetime(df["sanction_date"], errors="coerce")
    comp_dt = pd.to_datetime(df["completion_date"], errors="coerce")
    
    # Duration calculated strictly where BOTH dates exist
    duration = (comp_dt - sanc_dt).dt.days
    
    # Filter strictly for completed works to compute benchmarks
    temp_df = pd.DataFrame({
        "work_category": df["work_category"],
        "state": df["state"],
        "days_sanction_to_completion": duration
    })
    peer_benchmark_df, lookup = build_peer_group_benchmarks(
        temp_df, "days_sanction_to_completion", "sanc_comp"
    )
    
    # Overall Completed Distribution Summary
    valid_durations = duration.dropna()
    n_valid = len(valid_durations)
    
    summary = {
        "metric_name": "sanction_to_completion_duration_days",
        "total_projects": len(df),
        "valid_completed_duration_records": int(n_valid),
        "uncompleted_or_missing_sanction_records": int(len(df) - n_valid),
        "mean_days": round(float(valid_durations.mean()), 2),
        "std_days": round(float(valid_durations.std()), 2),
        "median_days": float(valid_durations.median()),
        "p25_days": float(np.percentile(valid_durations, 25)),
        "p75_days": float(np.percentile(valid_durations, 75)),
        "p90_days": float(np.percentile(valid_durations, 90)),
        "p95_days": float(np.percentile(valid_durations, 95)),
        "min_days": float(valid_durations.min()),
        "max_days": float(valid_durations.max()),
        "count_exceeds_p90_national": int((valid_durations > np.percentile(valid_durations, 90)).sum()),
        "count_exceeds_365d": int((valid_durations > 365).sum()),
        "pct_exceeds_365d": round(float((valid_durations > 365).mean() * 100.0), 2)
    }
    
    # Project-level features
    feats = pd.DataFrame(index=df.index)
    feats["days_sanction_to_completion"] = duration
    
    p50_list, p75_list, p90_list, p95_list = [], [], [], []
    tier_list = []
    outlier_list = []
    
    for idx, row in df.iterrows():
        d = duration.loc[idx]
        is_comp = bool(row.get("is_completed", False)) or (row.get("current_work_status") == "Work Completed")
        
        if pd.isna(d) or not is_comp:
            p50_list.append(np.nan)
            p75_list.append(np.nan)
            p90_list.append(np.nan)
            p95_list.append(np.nan)
            tier_list.append("NOT_COMPLETED" if not is_comp else "UNKNOWN_NO_SANCTION_DATE")
            outlier_list.append(np.nan)
            continue
            
        cat = str(row.get("work_category", "Normal/Others")) if pd.notna(row.get("work_category")) else "Normal/Others"
        st = str(row.get("state", "Unknown")) if pd.notna(row.get("state")) else "Unknown"
        pg = f"{cat} | {st}"
        
        default_comp = {"p50": 224.5, "p75": 390.0, "p90": 554.0, "p95": 706.0}
        bench = lookup.get(pg, lookup.get(f"{cat} | NATIONAL", lookup.get("GLOBAL_ALL", default_comp)))
        if bench is None:
            bench = default_comp
            
        p50 = bench.get("p50", 224.5)
        p75 = bench.get("p75", 390.0)
        p90 = bench.get("p90", 554.0)
        p95 = bench.get("p95", 706.0)
        
        p50_list.append(p50)
        p75_list.append(p75)
        p90_list.append(p90)
        p95_list.append(p95)
        
        # Categorize into duration tiers based on empirical peer benchmarks
        if d <= p75:
            tier = "NORMAL"
        elif d <= p90:
            tier = "LONG"
        elif d <= p95:
            tier = "VERY_LONG"
        else:
            tier = "EXTREME"
        tier_list.append(tier)
        
        # Duration outlier flag (exceeds peer group 90th percentile)
        outlier_list.append(int(d > p90))
        
    feats["sanc_comp_peer_p50_days"] = p50_list
    feats["sanc_comp_peer_p75_days"] = p75_list
    feats["sanc_comp_peer_p90_days"] = p90_list
    feats["sanc_comp_peer_p95_days"] = p95_list
    feats["sanc_comp_duration_tier"] = tier_list
    feats["is_completion_duration_outlier"] = outlier_list
    
    return feats, summary, peer_benchmark_df
