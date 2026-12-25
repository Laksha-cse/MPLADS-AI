"""
Temporal Burst and Fiscal Year-End Anomaly Module
SIH26102 — Phase 3E General Anomaly Detection Analytics Layer

Identifies unusual temporal concentration patterns:
- Same-day recommendation bursts by legislators (>= 20 works)
- Same-day sanction bursts by implementing authorities (>= 20 works)
- Same-day completion batch sign-offs in districts (>= 20 works)
- Fiscal year-end 'March Rush' sanctioning surges (March 16-31)
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import (
    SAME_DAY_BURST_THRESHOLD,
    EXTREME_SAME_DAY_BURST_THRESHOLD,
    MARCH_RUSH_START_DAY,
    MARCH_RUSH_MONTH
)


def detect_temporal_anomalies(
    df_works: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Computes temporal burst metrics and fiscal year-end clustering flags.
    
    Returns:
        df_temporal: DataFrame containing temporal anomaly columns
        summary: Statistical summary dictionary of temporal findings
    """
    df = df_works.copy()
    
    # 1. Recommendation Same-Day Bursts by MP
    rec_d = pd.to_datetime(df["recommended_date"], errors="coerce")
    df["_rec_date_str"] = rec_d.dt.strftime("%Y-%m-%d")
    valid_rec = df["_rec_date_str"].notna() & df["mp_name"].notna() & (df["mp_name"] != "Unknown")
    
    rec_counts = df[valid_rec].groupby(["mp_name", "_rec_date_str"])["work_id"].transform("count")
    df["same_day_rec_count"] = np.nan
    df.loc[valid_rec, "same_day_rec_count"] = rec_counts
    
    df["is_same_day_rec_burst"] = np.where(
        df["same_day_rec_count"] >= SAME_DAY_BURST_THRESHOLD, 1, 0
    )
    df["is_extreme_rec_burst"] = np.where(
        df["same_day_rec_count"] >= EXTREME_SAME_DAY_BURST_THRESHOLD, 1, 0
    )
    
    # 2. Sanction Same-Day Bursts by IDA / District
    sanc_d = pd.to_datetime(df["sanction_date"], errors="coerce")
    df["_sanc_date_str"] = sanc_d.dt.strftime("%Y-%m-%d")
    ida_col = df["authority_designation"].fillna(df.get("raw_ida", "Unknown")).astype(str)
    valid_sanc = df["_sanc_date_str"].notna() & (ida_col != "Unknown")
    
    sanc_counts = df[valid_sanc].groupby([ida_col, "_sanc_date_str"])["work_id"].transform("count")
    df["same_day_sanc_count"] = np.nan
    df.loc[valid_sanc, "same_day_sanc_count"] = sanc_counts
    
    df["is_same_day_sanc_burst"] = np.where(
        df["same_day_sanc_count"] >= SAME_DAY_BURST_THRESHOLD, 1, 0
    )
    df["is_extreme_sanc_burst"] = np.where(
        df["same_day_sanc_count"] >= EXTREME_SAME_DAY_BURST_THRESHOLD, 1, 0
    )
    
    # 3. Completion Same-Day Bursts in District
    comp_d = pd.to_datetime(df["completion_date"], errors="coerce")
    df["_comp_date_str"] = comp_d.dt.strftime("%Y-%m-%d")
    valid_comp = df["_comp_date_str"].notna() & df["district"].notna() & (df["district"] != "Unknown")
    
    comp_counts = df[valid_comp].groupby(["district", "_comp_date_str"])["work_id"].transform("count")
    df["same_day_comp_count"] = np.nan
    df.loc[valid_comp, "same_day_comp_count"] = comp_counts
    
    df["is_same_day_comp_burst"] = np.where(
        df["same_day_comp_count"] >= SAME_DAY_BURST_THRESHOLD, 1, 0
    )
    
    # 4. Fiscal Year-End March Rush
    # Late March window: March 16 through March 31
    is_march = (sanc_d.dt.month == MARCH_RUSH_MONTH)
    is_late_march = (sanc_d.dt.day >= MARCH_RUSH_START_DAY)
    df["is_fiscal_march_rush"] = np.where(is_march & is_late_march, 1, 0)
    
    # Clean up temporary columns
    out_cols = [
        "same_day_rec_count",
        "is_same_day_rec_burst",
        "is_extreme_rec_burst",
        "same_day_sanc_count",
        "is_same_day_sanc_burst",
        "is_extreme_sanc_burst",
        "same_day_comp_count",
        "is_same_day_comp_burst",
        "is_fiscal_march_rush"
    ]
    df_temporal = df[out_cols].copy()
    
    summary = {
        "works_with_same_day_rec_burst": int(df_temporal["is_same_day_rec_burst"].sum()),
        "works_with_extreme_rec_burst": int(df_temporal["is_extreme_rec_burst"].sum()),
        "works_with_same_day_sanc_burst": int(df_temporal["is_same_day_sanc_burst"].sum()),
        "works_with_extreme_sanc_burst": int(df_temporal["is_extreme_sanc_burst"].sum()),
        "works_with_same_day_comp_burst": int(df_temporal["is_same_day_comp_burst"].sum()),
        "works_with_fiscal_march_rush": int(df_temporal["is_fiscal_march_rush"].sum())
    }
    
    return df_temporal, summary
