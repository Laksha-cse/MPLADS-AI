"""
Administrative & Governance Volume Concentration Module
SIH26102 — Phase 3E General Anomaly Detection Analytics Layer

Identifies administrative concentration outliers:
- Legislator volume concentration (MPs with total works >= 95th percentile)
- Implementing Authority volume concentration (IDAs with total projects >= 95th percentile)
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple


def detect_administrative_anomalies(
    df_works: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Computes MP and IDA administrative volume concentration indicators.
    
    Returns:
        df_admin: DataFrame containing administrative anomaly features
        summary: Statistical summary dictionary of administrative findings
    """
    df = df_works.copy()
    
    # 1. MP Volume Concentration
    valid_mp = df["mp_name"].notna() & (df["mp_name"] != "Unknown")
    mp_counts = df[valid_mp].groupby("mp_name")["work_id"].transform("count")
    df["mp_total_works"] = np.nan
    df.loc[valid_mp, "mp_total_works"] = mp_counts
    
    mp_sizes = df[valid_mp].groupby("mp_name").size()
    p95_mp = float(mp_sizes.quantile(0.95)) if len(mp_sizes) > 0 else np.nan
    is_high_mp = np.where(df["mp_total_works"] >= p95_mp, 1, 0)
    
    # 2. IDA Volume Concentration
    ida_col = df["authority_designation"].fillna(df.get("raw_ida", "Unknown")).astype(str)
    valid_ida = (ida_col != "Unknown") & (ida_col != "nan")
    ida_counts = df[valid_ida].groupby(ida_col)["work_id"].transform("count")
    df["ida_total_works"] = np.nan
    df.loc[valid_ida, "ida_total_works"] = ida_counts
    
    ida_sizes = df[valid_ida].groupby(ida_col).size()
    p95_ida = float(ida_sizes.quantile(0.95)) if len(ida_sizes) > 0 else np.nan
    is_extreme_ida = np.where(df["ida_total_works"] >= p95_ida, 1, 0)
    
    df_admin = pd.DataFrame({
        "mp_total_works": df["mp_total_works"].fillna(0).astype(int),
        "is_high_volume_mp": is_high_mp,
        "ida_total_works": df["ida_total_works"].fillna(0).astype(int),
        "is_extreme_volume_ida": is_extreme_ida
    }, index=df.index)
    
    summary = {
        "mps_analyzed": len(mp_sizes),
        "mp_volume_p95_threshold": p95_mp,
        "works_with_high_volume_mp": int(is_high_mp.sum()),
        "idas_analyzed": len(ida_sizes),
        "ida_volume_p95_threshold": p95_ida,
        "works_with_extreme_volume_ida": int(is_extreme_ida.sum())
    }
    
    return df_admin, summary
