"""
Lifecycle and Delay Feature Engineering Module
Computes project durations, age, statutory delay benchmarks, and peer-group velocity percentiles.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple
from .constants import (
    SNAPSHOT_REFERENCE_DATE,
    MOSPI_SANCTION_GUIDELINE_DAYS,
    SEVERE_SANCTION_DELAY_DAYS,
    MIN_PEER_GROUP_SIZE
)


def compute_fiscal_year(date_series: pd.Series) -> pd.Series:
    """Computes Indian Financial Year (e.g. '2024-2025' for dates between Apr 1, 2024 and Mar 31, 2025)."""
    dt = pd.to_datetime(date_series, errors='coerce')
    year = dt.dt.year
    month = dt.dt.month
    
    # In Indian FY, months 1-3 belong to the previous calendar year's FY
    fy_start = np.where(month >= 4, year, year - 1)
    fy_end = fy_start + 1
    
    fy_strings = pd.Series(
        [f"{int(s)}-{int(e)}" if pd.notna(s) and pd.notna(e) else np.nan for s, e in zip(fy_start, fy_end)],
        index=date_series.index
    )
    return fy_strings


def compute_peer_group_statistics(
    df: pd.DataFrame,
    value_col: str,
    group_col: str = "peer_group",
    min_size: int = MIN_PEER_GROUP_SIZE
) -> Dict[str, Dict[str, float]]:
    """
    Computes median (p50), 90th percentile (p90), mean, and std for peer groups.
    """
    valid_df = df[df[value_col].notna() & df[group_col].notna()].copy()
    
    stats_dict = {}
    for group, grp_df in valid_df.groupby(group_col):
        vals = grp_df[value_col].dropna().values
        n = len(vals)
        if n >= min_size:
            p50 = float(np.median(vals))
            p90 = float(np.percentile(vals, 90))
            mean = float(np.mean(vals))
            std = float(np.std(vals, ddof=1)) if n > 1 else 0.0
        elif n > 0:
            p50 = float(np.median(vals))
            p90 = float(np.max(vals))
            mean = float(np.mean(vals))
            std = 0.0
        else:
            continue
            
        stats_dict[str(group)] = {
            "p50": p50,
            "p90": p90,
            "mean": mean,
            "std": std,
            "count": n
        }
    return stats_dict


def engineer_lifecycle_features(df_master: pd.DataFrame) -> pd.DataFrame:
    """
    Generates all work lifecycle, project age, delay benchmark, and peer duration features.
    
    Returns:
        DataFrame containing engineered lifecycle features aligned with df_master.
    """
    feats = pd.DataFrame(index=df_master.index)
    
    ref_dt = pd.to_datetime(SNAPSHOT_REFERENCE_DATE)
    rec_dt = pd.to_datetime(df_master["recommended_date"], errors="coerce")
    sanc_dt = pd.to_datetime(df_master["sanction_date"], errors="coerce")
    comp_dt = pd.to_datetime(df_master["completion_date"], errors="coerce")
    
    # 1. Project Durations (in integer / float days)
    feats["days_recommend_to_sanction"] = (sanc_dt - rec_dt).dt.days
    # Protect against any negative durations if anomaly exists
    feats["days_sanction_to_completion"] = (comp_dt - sanc_dt).dt.days
    feats["days_recommend_to_completion"] = (comp_dt - rec_dt).dt.days
    
    # 2. Project Age (relative to fixed snapshot reference date)
    feats["work_age_from_recommendation_days"] = np.where(
        rec_dt.notna(), (ref_dt - rec_dt).dt.days, np.nan
    )
    feats["work_age_from_sanction_days"] = np.where(
        sanc_dt.notna(), (ref_dt - sanc_dt).dt.days, np.nan
    )
    
    # 3. Fiscal Year and Quarter Extractions
    feats["fiscal_year_recommended"] = compute_fiscal_year(df_master["recommended_date"])
    feats["fiscal_year_sanctioned"] = compute_fiscal_year(df_master["sanction_date"])
    feats["fiscal_year_completed"] = compute_fiscal_year(df_master["completion_date"])
    
    feats["quarter_recommended"] = rec_dt.dt.to_period("Q").astype(str).replace("NaT", np.nan)
    feats["quarter_sanctioned"] = sanc_dt.dt.to_period("Q").astype(str).replace("NaT", np.nan)
    feats["quarter_completed"] = comp_dt.dt.to_period("Q").astype(str).replace("NaT", np.nan)
    
    # 4. Status Flags
    feats["is_physically_completed"] = (
        (df_master["is_completed"] == True) | 
        (df_master["current_work_status"] == "Work Completed")
    ).astype(int)
    
    feats["is_sanctioned_ongoing"] = (
        (df_master["is_sanctioned"] == True) & 
        (feats["is_physically_completed"] == 0)
    ).astype(int)
    
    # 5. Delay Benchmark Features (MoSPI 75-day rule and 180-day extreme delay)
    feats["sanction_delay_exceeds_75d"] = np.where(
        feats["days_recommend_to_sanction"].notna(),
        (feats["days_recommend_to_sanction"] > MOSPI_SANCTION_GUIDELINE_DAYS).astype(int),
        np.nan
    )
    feats["sanction_delay_exceeds_180d"] = np.where(
        feats["days_recommend_to_sanction"].notna(),
        (feats["days_recommend_to_sanction"] > SEVERE_SANCTION_DELAY_DAYS).astype(int),
        np.nan
    )
    feats["sanction_delay_ratio_75d"] = np.where(
        feats["days_recommend_to_sanction"].notna(),
        (feats["days_recommend_to_sanction"] / float(MOSPI_SANCTION_GUIDELINE_DAYS)).round(3),
        np.nan
    )
    
    # 6. Peer Group Velocity & Duration Percentiles (Category + State)
    peer_group_keys = (
        df_master["work_category"].fillna("Normal/Others").astype(str) + 
        " | " + 
        df_master["state"].fillna("Unknown").astype(str)
    )
    feats["peer_group"] = peer_group_keys
    
    # Compute Sanction Peer Stats
    temp_df = pd.DataFrame({
        "peer_group": peer_group_keys,
        "sanc_days": feats["days_recommend_to_sanction"],
        "comp_days": feats["days_sanction_to_completion"]
    })
    
    sanc_peer_stats = compute_peer_group_statistics(temp_df, "sanc_days", "peer_group")
    comp_peer_stats = compute_peer_group_statistics(temp_df, "comp_days", "peer_group")
    
    # Map peer statistics back to individual records
    p50_sanc_list, p90_sanc_list, z_sanc_list = [], [], []
    for idx, row in temp_df.iterrows():
        pg = row["peer_group"]
        v = row["sanc_days"]
        if pg in sanc_peer_stats and pd.notna(v):
            st = sanc_peer_stats[pg]
            p50_sanc_list.append(st["p50"])
            p90_sanc_list.append(st["p90"])
            if st["std"] > 0 and st["count"] >= MIN_PEER_GROUP_SIZE:
                z_sanc_list.append(round((v - st["mean"]) / st["std"], 3))
            else:
                z_sanc_list.append(0.0)
        else:
            p50_sanc_list.append(np.nan)
            p90_sanc_list.append(np.nan)
            z_sanc_list.append(np.nan)
            
    feats["peer_group_sanction_p50_days"] = p50_sanc_list
    feats["peer_group_sanction_p90_days"] = p90_sanc_list
    feats["sanction_lag_peer_zscore"] = z_sanc_list
    
    # Map Completion Peer Stats
    p50_comp_list, p90_comp_list, z_comp_list, exceeds_p90_list = [], [], [], []
    for idx, row in temp_df.iterrows():
        pg = row["peer_group"]
        v = row["comp_days"]
        if pg in comp_peer_stats and pd.notna(v):
            st = comp_peer_stats[pg]
            p50_comp_list.append(st["p50"])
            p90_comp_list.append(st["p90"])
            exceeds_p90_list.append(int(v > st["p90"]))
            if st["std"] > 0 and st["count"] >= MIN_PEER_GROUP_SIZE:
                z_comp_list.append(round((v - st["mean"]) / st["std"], 3))
            else:
                z_comp_list.append(0.0)
        else:
            p50_comp_list.append(np.nan)
            p90_comp_list.append(np.nan)
            z_comp_list.append(np.nan)
            exceeds_p90_list.append(np.nan)
            
    feats["peer_group_completion_p50_days"] = p50_comp_list
    feats["peer_group_completion_p90_days"] = p90_comp_list
    feats["completion_duration_peer_zscore"] = z_comp_list
    feats["completion_exceeds_peer_p90"] = exceeds_p90_list
    
    # 7. Ongoing Work Stagnation / Staleness
    # For ongoing sanctioned works, compute how long they have been pending
    feats["stalled_in_progress_days"] = np.where(
        (feats["is_sanctioned_ongoing"] == 1) & sanc_dt.notna(),
        (ref_dt - sanc_dt).dt.days,
        np.nan
    )
    
    # Stalled exceeds peer p90 duration
    is_stalled_exceeds_p90 = []
    for idx, row in feats.iterrows():
        stall_d = row["stalled_in_progress_days"]
        p90_c = row["peer_group_completion_p90_days"]
        if pd.notna(stall_d) and pd.notna(p90_c):
            is_stalled_exceeds_p90.append(int(stall_d > p90_c))
        else:
            is_stalled_exceeds_p90.append(np.nan)
    feats["is_stalled_exceeds_peer_p90"] = is_stalled_exceeds_p90
    
    return feats
