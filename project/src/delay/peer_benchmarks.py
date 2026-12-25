"""
Peer-Group Benchmark Module
Computes robust empirical percentiles (p50, p75, p90, p95, mean, std) across
statistically defensible peer groups (work_category + state) with hierarchical fallback.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import MIN_PEER_GROUP_SIZE


def compute_group_percentiles(series: pd.Series) -> Dict[str, float]:
    """Computes standard duration percentile benchmarks for a clean numeric series."""
    vals = series.dropna().values
    n = len(vals)
    if n == 0:
        return {"p50": np.nan, "p75": np.nan, "p90": np.nan, "p95": np.nan, "mean": np.nan, "std": np.nan, "min": np.nan, "max": np.nan, "count": 0}
    return {
        "p50": float(np.percentile(vals, 50)),
        "p75": float(np.percentile(vals, 75)),
        "p90": float(np.percentile(vals, 90)),
        "p95": float(np.percentile(vals, 95)),
        "mean": round(float(np.mean(vals)), 2),
        "std": round(float(np.std(vals, ddof=1)), 2) if n > 1 else 0.0,
        "min": float(np.min(vals)),
        "max": float(np.max(vals)),
        "count": int(n)
    }


def build_peer_group_benchmarks(
    df: pd.DataFrame,
    duration_col: str,
    metric_prefix: str,
    min_size: int = MIN_PEER_GROUP_SIZE
) -> Tuple[pd.DataFrame, Dict[str, Dict[str, Any]]]:
    """
    Computes peer group benchmarks across work_category and state.
    Uses hierarchical fallback:
      1. Specific (work_category, state) if N >= min_size
      2. National work_category baseline if N < min_size
      3. Global dataset baseline if category has N < min_size
      
    Returns:
        benchmark_df: Consolidated table of peer group statistics
        benchmark_lookup: Fast dictionary mapping for row-level assignment
    """
    valid_df = df[df[duration_col].notna()].copy()
    valid_df["cat"] = valid_df["work_category"].fillna("Normal/Others").astype(str)
    valid_df["state"] = valid_df["state"].fillna("Unknown").astype(str)
    valid_df["peer_group"] = valid_df["cat"] + " | " + valid_df["state"]
    
    # 1. Global Baseline
    global_stats = compute_group_percentiles(valid_df[duration_col])
    global_stats["peer_group"] = "GLOBAL_ALL"
    global_stats["work_category"] = "ALL"
    global_stats["state"] = "ALL"
    global_stats["tier_level"] = "GLOBAL"
    
    # 2. National Category Baselines
    cat_stats = {}
    lookup = {"GLOBAL_ALL": global_stats}
    for cat_name, grp in valid_df.groupby("cat"):
        st = compute_group_percentiles(grp[duration_col])
        st["peer_group"] = f"{cat_name} | NATIONAL"
        st["work_category"] = cat_name
        st["state"] = "NATIONAL"
        st["tier_level"] = "NATIONAL_CATEGORY"
        cat_stats[cat_name] = st
        lookup[f"{cat_name} | NATIONAL"] = st
        
    # 3. Specific Peer Groups (work_category + state)
    peer_rows = []
    
    for (cat_name, state_name), grp in valid_df.groupby(["cat", "state"]):
        pg_key = f"{cat_name} | {state_name}"
        st = compute_group_percentiles(grp[duration_col])
        st["peer_group"] = pg_key
        st["work_category"] = cat_name
        st["state"] = state_name
        
        if st["count"] >= min_size:
            st["tier_level"] = "CATEGORY_STATE"
            st["fallback_used"] = False
            lookup[pg_key] = st
        else:
            # Fall back to national category baseline
            fallback_st = cat_stats.get(cat_name, global_stats).copy()
            st["tier_level"] = "FALLBACK_NATIONAL_CATEGORY"
            st["fallback_used"] = True
            st["effective_p50"] = fallback_st["p50"]
            st["effective_p75"] = fallback_st["p75"]
            st["effective_p90"] = fallback_st["p90"]
            st["effective_p95"] = fallback_st["p95"]
            # Store fallback in lookup
            lookup[pg_key] = fallback_st
            
        peer_rows.append(st)
        
    # Build complete DataFrame
    all_rows = [global_stats] + list(cat_stats.values()) + peer_rows
    b_df = pd.DataFrame(all_rows)
    
    # Rename columns with prefix
    b_df = b_df.rename(columns={
        "p50": f"{metric_prefix}_p50_days",
        "p75": f"{metric_prefix}_p75_days",
        "p90": f"{metric_prefix}_p90_days",
        "p95": f"{metric_prefix}_p95_days",
        "mean": f"{metric_prefix}_mean_days",
        "std": f"{metric_prefix}_std_days",
        "min": f"{metric_prefix}_min_days",
        "max": f"{metric_prefix}_max_days",
        "count": f"{metric_prefix}_sample_count"
    })
    
    return b_df, lookup
