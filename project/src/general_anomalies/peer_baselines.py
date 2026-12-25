"""
Hierarchical Peer-Group Baseline Module
SIH26102 — Phase 3E General Anomaly Detection Analytics Layer

Computes robust empirical statistics (Median, MAD, IQR, percentiles)
with strict hierarchical fallback:
District x Category -> State x Category -> National Category -> Global Baseline.
Minimum sample size rule (N >= 10) is rigorously enforced.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import MIN_PEER_GROUP_SIZE


def compute_robust_peer_stats(series: pd.Series) -> Dict[str, float]:
    """Computes robust statistical metrics on non-null numeric values."""
    vals = series.dropna().values
    n = len(vals)
    if n == 0:
        return {
            "count": 0, "median": np.nan, "mad": np.nan, "iqr": np.nan,
            "p25": np.nan, "p75": np.nan, "p90": np.nan, "p95": np.nan,
            "mean": np.nan, "std": np.nan, "min": np.nan, "max": np.nan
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
        "count": int(n),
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
        "max": float(np.max(vals))
    }


def build_hierarchical_peer_benchmarks(
    df_works: pd.DataFrame,
    value_col: str = "sanction_amount",
    min_size: int = MIN_PEER_GROUP_SIZE
) -> Tuple[pd.DataFrame, Dict[str, Any], pd.DataFrame]:
    """
    Builds hierarchical peer-group benchmarks and maps outlier indicators back to works.
    
    Returns:
        df_work_features: DataFrame of mapped peer features for each work
        peer_lookup: Dictionary of benchmark statistics by peer group key
        df_peer_stats: Summary table of all peer groups evaluated
    """
    df = df_works.copy()
    valid_mask = df[value_col].notna() & (df[value_col] > 0)
    valid_df = df[valid_mask].copy()
    
    valid_df["cat"] = valid_df["work_category"].fillna("Normal/Others").astype(str)
    valid_df["state_name"] = valid_df["state"].fillna("Unknown").astype(str)
    valid_df["dist_name"] = valid_df["district"].fillna("Unknown").astype(str)
    
    peer_rows = []
    lookup = {}
    
    # 1. Global Baseline
    glob_stats = compute_robust_peer_stats(valid_df[value_col])
    glob_stats["peer_group"] = "GLOBAL_ALL"
    glob_stats["level"] = "GLOBAL"
    glob_stats["work_category"] = "ALL"
    glob_stats["state"] = "ALL"
    glob_stats["district"] = "ALL"
    glob_stats["anomaly_threshold_p95"] = glob_stats["p95"]
    glob_stats["anomaly_threshold_modz"] = round(glob_stats["median"] + 3.5 * (glob_stats["mad"] / 0.6745), 2) if glob_stats["mad"] > 0 else np.nan
    lookup["GLOBAL"] = glob_stats
    peer_rows.append(glob_stats)
    
    # 2. National Category Baselines
    for cat_name, grp in valid_df.groupby("cat"):
        st = compute_robust_peer_stats(grp[value_col])
        st["peer_group"] = f"CAT_{cat_name}"
        st["level"] = "NATIONAL_CATEGORY"
        st["work_category"] = cat_name
        st["state"] = "ALL"
        st["district"] = "ALL"
        st["anomaly_threshold_p95"] = st["p95"]
        st["anomaly_threshold_modz"] = round(st["median"] + 3.5 * (st["mad"] / 0.6745), 2) if st["mad"] > 0 else np.nan
        if st["count"] >= min_size:
            lookup[f"CAT_{cat_name}"] = st
            peer_rows.append(st)
        
    # 3. State x Category Baselines
    for (st_name, cat_name), grp in valid_df.groupby(["state_name", "cat"]):
        st = compute_robust_peer_stats(grp[value_col])
        st["peer_group"] = f"STATE_CAT_{st_name}_{cat_name}"
        st["level"] = "STATE_CATEGORY"
        st["work_category"] = cat_name
        st["state"] = st_name
        st["district"] = "ALL"
        st["anomaly_threshold_p95"] = st["p95"]
        st["anomaly_threshold_modz"] = round(st["median"] + 3.5 * (st["mad"] / 0.6745), 2) if st["mad"] > 0 else np.nan
        if st["count"] >= min_size:
            lookup[f"STATE_CAT_{st_name}_{cat_name}"] = st
            peer_rows.append(st)
        
    # 4. District x Category Baselines
    for (dt_name, cat_name), grp in valid_df.groupby(["dist_name", "cat"]):
        st = compute_robust_peer_stats(grp[value_col])
        st["peer_group"] = f"DIST_CAT_{dt_name}_{cat_name}"
        st["level"] = "DISTRICT_CATEGORY"
        st["work_category"] = cat_name
        st["state"] = grp["state_name"].iloc[0]
        st["district"] = dt_name
        st["anomaly_threshold_p95"] = st["p95"]
        st["anomaly_threshold_modz"] = round(st["median"] + 3.5 * (st["mad"] / 0.6745), 2) if st["mad"] > 0 else np.nan
        if st["count"] >= min_size:
            lookup[f"DIST_CAT_{dt_name}_{cat_name}"] = st
            peer_rows.append(st)
        
    df_peer_stats = pd.DataFrame(peer_rows)
    
    # Map back to works with hierarchical fallback
    peer_group_used = []
    peer_group_size = []
    peer_fallback_level = []
    peer_median = []
    peer_mad = []
    peer_p95 = []
    amount_modz = []
    is_outlier_p95 = []
    is_outlier_modz = []
    
    for idx, row in df.iterrows():
        amt = row.get(value_col)
        if pd.isna(amt) or amt <= 0:
            peer_group_used.append("NONE_UNSANCTIONED")
            peer_group_size.append(0)
            peer_fallback_level.append("NOT_APPLICABLE")
            peer_median.append(np.nan)
            peer_mad.append(np.nan)
            peer_p95.append(np.nan)
            amount_modz.append(np.nan)
            is_outlier_p95.append(0)
            is_outlier_modz.append(0)
            continue
            
        cat = str(row.get("work_category", "Normal/Others")) if pd.notna(row.get("work_category")) else "Normal/Others"
        st_name = str(row.get("state", "Unknown")) if pd.notna(row.get("state")) else "Unknown"
        dt_name = str(row.get("district", "Unknown")) if pd.notna(row.get("district")) else "Unknown"
        
        # Hierarchy check
        dist_key = f"DIST_CAT_{dt_name}_{cat}"
        state_key = f"STATE_CAT_{st_name}_{cat}"
        cat_key = f"CAT_{cat}"
        
        if dist_key in lookup:
            bench = lookup[dist_key]
            level = "DISTRICT_CATEGORY"
            pg_name = dist_key
        elif state_key in lookup:
            bench = lookup[state_key]
            level = "STATE_CATEGORY"
            pg_name = state_key
        elif cat_key in lookup:
            bench = lookup[cat_key]
            level = "NATIONAL_CATEGORY"
            pg_name = cat_key
        else:
            bench = lookup["GLOBAL"]
            level = "GLOBAL"
            pg_name = "GLOBAL"
            
        med = bench["median"]
        mad = bench["mad"]
        p95 = bench["p95"]
        cnt = bench["count"]
        
        # Modified Z-score: 0.6745 * (x - median) / MAD
        if mad > 0:
            mod_z = round(0.6745 * (float(amt) - med) / mad, 3)
        else:
            mod_z = 0.0
            
        out_p95 = int(float(amt) > p95)
        out_modz = int(abs(mod_z) > 3.5)
        
        peer_group_used.append(pg_name)
        peer_group_size.append(cnt)
        peer_fallback_level.append(level)
        peer_median.append(med)
        peer_mad.append(mad)
        peer_p95.append(p95)
        amount_modz.append(mod_z)
        is_outlier_p95.append(out_p95)
        is_outlier_modz.append(out_modz)
        
    df_work_features = pd.DataFrame({
        "peer_group_used": peer_group_used,
        "peer_group_size": peer_group_size,
        "peer_fallback_level": peer_fallback_level,
        "peer_median": peer_median,
        "peer_mad": peer_mad,
        "peer_p95": peer_p95,
        "amount_modified_zscore": amount_modz,
        "is_peer_amount_outlier_p95": is_outlier_p95,
        "is_peer_amount_modz_outlier": is_outlier_modz
    }, index=df.index)
    
    return df_work_features, lookup, df_peer_stats
