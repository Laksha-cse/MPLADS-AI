"""
Vendor Implementation Breadth Anomaly Module
SIH26102 — Phase 3E General Anomaly Detection Analytics Layer

Identifies vendor implementation breadth patterns (distinct from Phase 3C HHI):
- Cross-district vendor spread (vendors operating across >= 5 distinct districts)
- Multi-project vendor volume (vendors executing >= 20 distinct works)

GOVERNANCE NOTE:
High vendor breadth does NOT imply collusion or fraud. Statutory executing agencies
(e.g., NABARD, PWD, CPWD) legitimately serve multiple districts. Common contractor
names (e.g., 'Ashok Kumar') may also reflect distinct individuals in different states.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import (
    CROSS_DISTRICT_VENDOR_SPREAD,
    HIGH_MULTI_PROJECT_VENDOR_WORKS
)


def detect_vendor_anomalies(
    df_works: pd.DataFrame,
    df_vendor_summary: pd.DataFrame = None
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Maps vendor implementation breadth metrics to works based on primary vendor.
    
    Returns:
        df_vendor_anom: DataFrame containing vendor breadth anomaly features
        summary: Statistical summary dictionary of vendor breadth findings
    """
    df = df_works.copy()
    
    # Load or prepare vendor summary
    if df_vendor_summary is not None and not df_vendor_summary.empty:
        v_df = df_vendor_summary.copy()
    else:
        v_path = r"D:\MPLADS_SIH\project\data\features\features_vendor_summary.csv"
        try:
            v_df = pd.read_csv(v_path)
        except Exception:
            v_df = pd.DataFrame()
            
    v_dist_map = {}
    v_works_map = {}
    if not v_df.empty and "vendor_name" in v_df.columns:
        for idx, r in v_df.iterrows():
            vname = str(r["vendor_name"]).strip().upper()
            v_dist_map[vname] = int(r.get("unique_districts_served", 1))
            v_works_map[vname] = int(r.get("unique_works_funded", 1))
            
    v_dist_list = []
    v_works_list = []
    is_cross_dist = []
    is_high_multi = []
    
    for idx, row in df.iterrows():
        raw_v = row.get("primary_vendor")
        if pd.isna(raw_v) or not str(raw_v).strip() or str(raw_v).strip().lower() in ["nan", "unknown"]:
            v_dist_list.append(np.nan)
            v_works_list.append(np.nan)
            is_cross_dist.append(0)
            is_high_multi.append(0)
        else:
            vname = str(raw_v).strip().upper()
            n_dists = v_dist_map.get(vname, 1)
            n_works = v_works_map.get(vname, 1)
            
            v_dist_list.append(n_dists)
            v_works_list.append(n_works)
            is_cross_dist.append(int(n_dists >= CROSS_DISTRICT_VENDOR_SPREAD))
            is_high_multi.append(int(n_works >= HIGH_MULTI_PROJECT_VENDOR_WORKS))
            
    df_vendor_anom = pd.DataFrame({
        "vendor_districts_served": v_dist_list,
        "vendor_total_works_served": v_works_list,
        "is_cross_district_vendor": is_cross_dist,
        "is_high_multi_project_vendor": is_high_multi
    }, index=df.index)
    
    summary = {
        "works_with_primary_vendor": int(pd.notna(df_vendor_anom["vendor_districts_served"]).sum()),
        "works_with_cross_district_vendor": int(df_vendor_anom["is_cross_district_vendor"].sum()),
        "works_with_high_multi_project_vendor": int(df_vendor_anom["is_high_multi_project_vendor"].sum())
    }
    
    return df_vendor_anom, summary
