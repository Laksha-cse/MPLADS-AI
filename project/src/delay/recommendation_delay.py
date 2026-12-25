"""
Recommendation-to-Sanction Delay Analytics Module
Computes administrative duration distributions, statutory 75-day benchmark compliance,
and peer-stratified approval bottleneck indicators.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import (
    MOSPI_SANCTION_GUIDELINE_DAYS,
    SEVERE_SANCTION_DELAY_DAYS,
    ANNUAL_DELAY_DAYS
)
from .peer_benchmarks import build_peer_group_benchmarks


def analyze_recommendation_to_sanction(
    df_master: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any], pd.DataFrame]:
    """
    Executes comprehensive recommendation-to-sanction delay analysis.
    
    Returns:
        rec_sanc_feats: Project-level features for recommendation-to-sanction delay
        rec_sanc_summary: Master statistical distribution summary
        peer_benchmark_df: Benchmark table by peer group
    """
    df = df_master.copy()
    rec_dt = pd.to_datetime(df["recommended_date"], errors="coerce")
    sanc_dt = pd.to_datetime(df["sanction_date"], errors="coerce")
    
    # Calculate duration
    duration = (sanc_dt - rec_dt).dt.days
    
    # Build peer group benchmarks
    temp_df = pd.DataFrame({
        "work_category": df["work_category"],
        "state": df["state"],
        "days_recommend_to_sanction": duration
    })
    peer_benchmark_df, lookup = build_peer_group_benchmarks(
        temp_df, "days_recommend_to_sanction", "rec_sanc"
    )
    
    # Overall Distribution Summary
    valid_durations = duration.dropna()
    n_valid = len(valid_durations)
    
    summary = {
        "metric_name": "recommendation_to_sanction_duration_days",
        "total_projects": len(df),
        "valid_duration_records": int(n_valid),
        "missing_date_records": int(len(df) - n_valid),
        "mean_days": round(float(valid_durations.mean()), 2),
        "std_days": round(float(valid_durations.std()), 2),
        "median_days": float(valid_durations.median()),
        "p25_days": float(np.percentile(valid_durations, 25)),
        "p75_days": float(np.percentile(valid_durations, 75)),
        "p90_days": float(np.percentile(valid_durations, 90)),
        "p95_days": float(np.percentile(valid_durations, 95)),
        "min_days": float(valid_durations.min()),
        "max_days": float(valid_durations.max()),
        "count_exceeds_75d_mospi_benchmark": int((valid_durations > MOSPI_SANCTION_GUIDELINE_DAYS).sum()),
        "pct_exceeds_75d_mospi_benchmark": round(float((valid_durations > MOSPI_SANCTION_GUIDELINE_DAYS).mean() * 100.0), 2),
        "count_exceeds_180d_severe_delay": int((valid_durations > SEVERE_SANCTION_DELAY_DAYS).sum()),
        "pct_exceeds_180d_severe_delay": round(float((valid_durations > SEVERE_SANCTION_DELAY_DAYS).mean() * 100.0), 2),
        "count_exceeds_365d_extreme_delay": int((valid_durations > ANNUAL_DELAY_DAYS).sum()),
        "pct_exceeds_365d_extreme_delay": round(float((valid_durations > ANNUAL_DELAY_DAYS).mean() * 100.0), 2)
    }
    
    # Project-level features
    feats = pd.DataFrame(index=df.index)
    feats["days_recommend_to_sanction"] = duration
    feats["sanction_delay_ratio_75d"] = np.where(
        duration.notna(),
        (duration / float(MOSPI_SANCTION_GUIDELINE_DAYS)).round(3),
        np.nan
    )
    feats["sanction_exceeds_75d_flag"] = np.where(
        duration.notna(),
        (duration > MOSPI_SANCTION_GUIDELINE_DAYS).astype(int),
        np.nan
    )
    feats["sanction_exceeds_180d_flag"] = np.where(
        duration.notna(),
        (duration > SEVERE_SANCTION_DELAY_DAYS).astype(int),
        np.nan
    )
    
    # Assign peer benchmarks and tiers
    p50_list, p75_list, p90_list, p95_list = [], [], [], []
    tier_list = []
    bottleneck_list = []
    
    for idx, row in df.iterrows():
        d = duration.loc[idx]
        if pd.isna(d):
            p50_list.append(np.nan)
            p75_list.append(np.nan)
            p90_list.append(np.nan)
            p95_list.append(np.nan)
            tier_list.append("UNKNOWN_NO_DATES")
            bottleneck_list.append(np.nan)
            continue
            
        cat = str(row.get("work_category", "Normal/Others")) if pd.notna(row.get("work_category")) else "Normal/Others"
        st = str(row.get("state", "Unknown")) if pd.notna(row.get("state")) else "Unknown"
        pg = f"{cat} | {st}"
        
        default_rec = {"p50": 86.0, "p75": 149.0, "p90": 263.0, "p95": 354.0}
        bench = lookup.get(pg, lookup.get(f"{cat} | NATIONAL", lookup.get("GLOBAL_ALL", default_rec)))
        if bench is None:
            bench = default_rec
            
        p50 = bench.get("p50", 86.0)
        p75 = bench.get("p75", 149.0)
        p90 = bench.get("p90", 263.0)
        p95 = bench.get("p95", 354.0)
        
        p50_list.append(p50)
        p75_list.append(p75)
        p90_list.append(p90)
        p95_list.append(p95)
        
        # Categorize into delay tiers based on empirical peer thresholds & policy benchmarks
        if d <= MOSPI_SANCTION_GUIDELINE_DAYS and d <= p75:
            tier = "NORMAL"
        elif d <= SEVERE_SANCTION_DELAY_DAYS and d <= p90:
            tier = "LONG"
        elif d <= ANNUAL_DELAY_DAYS and d <= p95:
            tier = "VERY_LONG"
        else:
            tier = "EXTREME"
        tier_list.append(tier)
        
        # Bottleneck alert: exceeds 75 days AND exceeds peer group p90
        is_bottleneck = int(d > max(MOSPI_SANCTION_GUIDELINE_DAYS, p90))
        bottleneck_list.append(is_bottleneck)
        
    feats["rec_sanc_peer_p50_days"] = p50_list
    feats["rec_sanc_peer_p75_days"] = p75_list
    feats["rec_sanc_peer_p90_days"] = p90_list
    feats["rec_sanc_peer_p95_days"] = p95_list
    feats["rec_sanc_delay_tier"] = tier_list
    feats["is_sanction_administrative_bottleneck"] = bottleneck_list
    
    return feats, summary, peer_benchmark_df
