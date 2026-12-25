"""
Financial Peer-Group Benchmark Module
Computes robust empirical statistics (Median, MAD, IQR, p75, p90, p95, Mean, Std)
across defensible peer groups (work_category + state) with hierarchical fallback.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import MIN_PEER_GROUP_SIZE


def compute_robust_statistics(series: pd.Series) -> Dict[str, float]:
    """Computes robust statistical metrics: Median, MAD, IQR, percentiles."""
    vals = series.dropna().values
    n = len(vals)
    if n == 0:
        return {
            "median": np.nan, "mad": np.nan, "iqr": np.nan,
            "p25": np.nan, "p75": np.nan, "p90": np.nan, "p95": np.nan,
            "mean": np.nan, "std": np.nan, "min": np.nan, "max": np.nan,
            "count": 0
        }
        
    med = float(np.median(vals))
    mad = float(np.median(np.abs(vals - med)))
    p25 = float(np.percentile(vals, 25))
    p75 = float(np.percentile(vals, 75))
    p90 = float(np.percentile(vals, 90))
    p95 = float(np.percentile(vals, 95))
    iqr = float(p75 - p25)
    mean_val = round(float(np.mean(vals)), 2)
    std_val = round(float(np.std(vals, ddof=1)), 2) if n > 1 else 0.0
    
    return {
        "median": med,
        "mad": mad,
        "iqr": iqr,
        "p25": p25,
        "p75": p75,
        "p90": p90,
        "p95": p95,
        "mean": mean_val,
        "std": std_val,
        "min": float(np.min(vals)),
        "max": float(np.max(vals)),
        "count": int(n)
    }


def build_financial_peer_benchmarks(
    df: pd.DataFrame,
    value_col: str,
    metric_prefix: str,
    min_size: int = MIN_PEER_GROUP_SIZE
) -> Tuple[pd.DataFrame, Dict[str, Dict[str, Any]]]:
    """
    Computes financial peer-group benchmarks with robust metrics and hierarchical fallback.
    """
    valid_df = df[df[value_col].notna() & (df[value_col] > 0)].copy()
    valid_df["cat"] = valid_df["work_category"].fillna("Normal/Others").astype(str)
    valid_df["state"] = valid_df["state"].fillna("Unknown").astype(str)
    
    # 1. Global Baseline
    global_stats = compute_robust_statistics(valid_df[value_col])
    global_stats["peer_group"] = "GLOBAL_ALL"
    global_stats["work_category"] = "ALL"
    global_stats["state"] = "ALL"
    global_stats["tier_level"] = "GLOBAL"
    
    # 2. National Category Baselines
    cat_stats = {}
    lookup = {"GLOBAL_ALL": global_stats}
    
    for cat_name, grp in valid_df.groupby("cat"):
        st = compute_robust_statistics(grp[value_col])
        st["peer_group"] = f"{cat_name} | NATIONAL"
        st["work_category"] = cat_name
        st["state"] = "NATIONAL"
        st["tier_level"] = "NATIONAL_CATEGORY"
        cat_stats[cat_name] = st
        lookup[f"{cat_name} | NATIONAL"] = st
        
    # 3. Category + State Specific Peer Groups
    peer_rows = []
    for (cat_name, state_name), grp in valid_df.groupby(["cat", "state"]):
        pg_key = f"{cat_name} | {state_name}"
        st = compute_robust_statistics(grp[value_col])
        st["peer_group"] = pg_key
        st["work_category"] = cat_name
        st["state"] = state_name
        
        if st["count"] >= min_size:
            st["tier_level"] = "CATEGORY_STATE"
            st["fallback_used"] = False
            lookup[pg_key] = st
        else:
            fallback_st = cat_stats.get(cat_name, global_stats).copy()
            st["tier_level"] = "FALLBACK_NATIONAL_CATEGORY"
            st["fallback_used"] = True
            st["effective_median"] = fallback_st["median"]
            st["effective_mad"] = fallback_st["mad"]
            st["effective_iqr"] = fallback_st["iqr"]
            st["effective_p75"] = fallback_st["p75"]
            st["effective_p90"] = fallback_st["p90"]
            st["effective_p95"] = fallback_st["p95"]
            lookup[pg_key] = fallback_st
            
        peer_rows.append(st)
        
    all_rows = [global_stats] + list(cat_stats.values()) + peer_rows
    b_df = pd.DataFrame(all_rows)
    
    # Prefix columns
    rename_cols = {
        "median": f"{metric_prefix}_median",
        "mad": f"{metric_prefix}_mad",
        "iqr": f"{metric_prefix}_iqr",
        "p25": f"{metric_prefix}_p25",
        "p75": f"{metric_prefix}_p75",
        "p90": f"{metric_prefix}_p90",
        "p95": f"{metric_prefix}_p95",
        "mean": f"{metric_prefix}_mean",
        "std": f"{metric_prefix}_std",
        "min": f"{metric_prefix}_min",
        "max": f"{metric_prefix}_max",
        "count": f"{metric_prefix}_count"
    }
    b_df = b_df.rename(columns=rename_cols)
    return b_df, lookup
