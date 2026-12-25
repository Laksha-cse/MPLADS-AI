"""
Multi-Field Contextual Similarity Module
SIH26102 — Phase 3D Duplicate Detection Analytics Layer

Computes multi-dimensional administrative, geographic, financial, and temporal similarities:
- Geographic alignment (same state, same district, same constituency)
- Administrative alignment (same category, same IDA, same MP, same chamber)
- Financial proximity (amount difference, amount ratio, close amount flag)
- Temporal proximity (date difference in days, close date flag)
"""

import pandas as pd
import numpy as np
from typing import Dict, Any


def compute_pair_context(row1: pd.Series, row2: pd.Series) -> Dict[str, Any]:
    """
    Computes multi-field contextual similarity indicators for a candidate work pair.
    """
    # 1. Geographic Alignment
    st1 = str(row1.get("state", "")).strip().lower()
    st2 = str(row2.get("state", "")).strip().lower()
    same_state = int(bool(st1 and st2 and st1 == st2))
    
    dt1 = str(row1.get("district", "")).strip().lower()
    dt2 = str(row2.get("district", "")).strip().lower()
    same_district = int(bool(dt1 and dt2 and dt1 == dt2))
    
    cs1 = str(row1.get("constituency", "")).strip().lower()
    cs2 = str(row2.get("constituency", "")).strip().lower()
    same_constituency = int(bool(cs1 and cs2 and cs1 != "nan" and cs1 != "unknown" and cs1 == cs2))
    
    # 2. Administrative Alignment
    cat1 = str(row1.get("work_category", "")).strip().lower()
    cat2 = str(row2.get("work_category", "")).strip().lower()
    same_category = int(bool(cat1 and cat2 and cat1 == cat2))
    
    ida1 = str(row1.get("authority_designation", row1.get("raw_ida", ""))).strip().lower()
    ida2 = str(row2.get("authority_designation", row2.get("raw_ida", ""))).strip().lower()
    same_ida = int(bool(ida1 and ida2 and ida1 != "nan" and ida1 != "unknown" and ida1 == ida2))
    
    mp1 = str(row1.get("mp_name", "")).strip().lower()
    mp2 = str(row2.get("mp_name", "")).strip().lower()
    same_mp = int(bool(mp1 and mp2 and mp1 != "nan" and mp1 != "unknown" and mp1 == mp2))
    
    ch1 = str(row1.get("chamber", "")).strip().lower()
    ch2 = str(row2.get("chamber", "")).strip().lower()
    same_chamber = int(bool(ch1 and ch2 and ch1 == ch2))
    
    # 3. Financial Proximity
    # Prioritize sanction_amount; fallback to recommended_amount if both unsanctioned
    amt1 = row1.get("sanction_amount")
    amt2 = row2.get("sanction_amount")
    
    if pd.isna(amt1) or amt1 <= 0:
        amt1 = row1.get("recommended_amount")
    if pd.isna(amt2) or amt2 <= 0:
        amt2 = row2.get("recommended_amount")
        
    has_valid_amounts = bool(pd.notna(amt1) and pd.notna(amt2) and amt1 > 0 and amt2 > 0)
    
    if has_valid_amounts:
        amt_diff = round(abs(float(amt1) - float(amt2)), 2)
        max_amt = max(float(amt1), float(amt2))
        min_amt = min(float(amt1), float(amt2))
        amt_ratio = round(min_amt / max_amt, 4) if max_amt > 0 else 0.0
        is_close_amount = int(amt_ratio >= 0.95)
    else:
        amt_diff = np.nan
        amt_ratio = np.nan
        is_close_amount = 0
        
    # 4. Temporal Proximity
    # Compare sanction_date, fallback to recommended_date
    d1 = row1.get("sanction_date")
    d2 = row2.get("sanction_date")
    if pd.isna(d1):
        d1 = row1.get("recommended_date")
    if pd.isna(d2):
        d2 = row2.get("recommended_date")
        
    has_valid_dates = bool(pd.notna(d1) and pd.notna(d2) and str(d1).strip() and str(d2).strip())
    
    if has_valid_dates:
        try:
            dt_obj1 = pd.to_datetime(d1)
            dt_obj2 = pd.to_datetime(d2)
            days_diff = abs((dt_obj1 - dt_obj2).days)
            is_close_date = int(days_diff <= 90)
        except Exception:
            days_diff = np.nan
            is_close_date = 0
    else:
        days_diff = np.nan
        is_close_date = 0
        
    return {
        "same_state": same_state,
        "same_district": same_district,
        "same_constituency": same_constituency,
        "same_category": same_category,
        "same_ida": same_ida,
        "same_mp": same_mp,
        "same_chamber": same_chamber,
        "amount_difference": amt_diff,
        "amount_ratio": amt_ratio,
        "is_close_amount": is_close_amount,
        "date_difference_days": days_diff,
        "is_close_date": is_close_date
    }
