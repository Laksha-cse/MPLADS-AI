"""
Data Quality & Structural Metadata Anomaly Module
SIH26102 — Phase 3E General Anomaly Detection Analytics Layer

Identifies structural data-quality and metadata irregularities:
- Truncated descriptions (< 10 characters, e.g., 'Drain', 'Road')
- Sanctioned works lacking formal sanction date entries (181 works)
- Missing sector work categories (3,047 works)
- Unsanctioned proposals with deterministic surrogate IDs (181 works)
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import MIN_DESCRIPTION_LENGTH_CHARS


def detect_data_quality_anomalies(
    df_works: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Computes data-quality and structural metadata anomaly flags.
    
    Returns:
        df_dq: DataFrame containing data-quality anomaly features
        summary: Statistical summary dictionary of data-quality findings
    """
    df = df_works.copy()
    
    # 1. Truncated Short Description (< 10 chars)
    desc_str = df.get("work_description", df.get("work_title", "")).fillna("").astype(str).str.strip()
    is_short_desc = ((desc_str.str.len() > 0) & (desc_str.str.len() < MIN_DESCRIPTION_LENGTH_CHARS)).astype(int)
    
    # 2. Sanctioned Status Without Sanction Date
    is_sanc_flag = pd.to_numeric(df.get("is_sanctioned", 0), errors="coerce").fillna(0).astype(int)
    sanc_d = pd.to_datetime(df["sanction_date"], errors="coerce")
    is_sanc_no_date = ((is_sanc_flag == 1) & sanc_d.isna()).astype(int)
    
    # 3. Missing or Unknown Work Category
    cat_str = df["work_category"].fillna("").astype(str).str.strip().str.lower()
    is_missing_cat = ((cat_str == "") | (cat_str == "unknown") | (cat_str == "nan")).astype(int)
    
    # 4. Surrogate Work ID Flag
    id_status = df.get("work_id_status", "").astype(str)
    is_surr = (id_status == "UNSANCTIONED_PROPOSAL").astype(int)
    
    df_dq = pd.DataFrame({
        "is_truncated_short_description": is_short_desc,
        "is_sanctioned_without_date": is_sanc_no_date,
        "is_missing_category": is_missing_cat,
        "is_surrogate_work_id": is_surr
    }, index=df.index)
    
    summary = {
        "works_with_truncated_description": int(is_short_desc.sum()),
        "works_sanctioned_without_date": int(is_sanc_no_date.sum()),
        "works_with_missing_category": int(is_missing_cat.sum()),
        "works_with_surrogate_id": int(is_surr.sum())
    }
    
    return df_dq, summary
