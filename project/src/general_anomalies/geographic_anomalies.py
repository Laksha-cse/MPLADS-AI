"""
Geographic & Sector Category Anomaly Module
SIH26102 — Phase 3E General Anomaly Detection Analytics Layer

Identifies geographic concentration and sector composition anomalies:
- Extreme sector category dominance in district (>= 80% share with >= 20 works)
- High-density district work volume outliers (>= 95th percentile)
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import (
    CATEGORY_DOMINANCE_THRESHOLD,
    MIN_DISTRICT_WORKS_FOR_DOMINANCE
)


def detect_geographic_anomalies(
    df_works: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Computes geographic category composition and volume concentration features.
    
    Returns:
        df_geo: DataFrame containing geographic anomaly features
        summary: Statistical summary dictionary of geographic findings
    """
    df = df_works.copy()
    
    # 1. District Category Composition Dominance
    # Calculate share of each category in each (state, district)
    dist_cat_counts = df.groupby(["state", "district", "work_category"])["work_id"].transform("count")
    dist_tot_counts = df.groupby(["state", "district"])["work_id"].transform("count")
    
    cat_share = np.where(dist_tot_counts > 0, dist_cat_counts / dist_tot_counts, 0.0)
    df["_cat_share_in_district"] = cat_share
    df["district_total_works"] = dist_tot_counts
    
    # Flag work if it belongs to a dominant category (>= 80%) in a district with >= 20 works
    is_dominant_cat = (
        (df["district_total_works"] >= MIN_DISTRICT_WORKS_FOR_DOMINANCE) &
        (df["_cat_share_in_district"] >= CATEGORY_DOMINANCE_THRESHOLD)
    ).astype(int)
    
    # 2. High-Density District Volume Outliers (>= p95 across districts)
    dist_sizes = df.groupby(["state", "district"]).size()
    p95_dist_size = float(dist_sizes.quantile(0.95))
    is_extreme_volume_dist = (df["district_total_works"] >= p95_dist_size).astype(int)
    
    df_geo = pd.DataFrame({
        "district_total_works": df["district_total_works"].astype(int),
        "district_category_share": np.round(df["_cat_share_in_district"], 4),
        "is_dominant_category_district": is_dominant_cat,
        "is_extreme_volume_district": is_extreme_volume_dist
    }, index=df.index)
    
    summary = {
        "districts_analyzed": len(dist_sizes),
        "district_volume_p95_threshold": p95_dist_size,
        "works_in_dominant_category_districts": int(is_dominant_cat.sum()),
        "works_in_extreme_volume_districts": int(is_extreme_volume_dist.sum())
    }
    
    return df_geo, summary
