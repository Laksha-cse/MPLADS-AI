"""
Amount Allocation & Threshold-Adjacent Anomaly Module
SIH26102 — Phase 3E General Anomaly Detection Analytics Layer

Identifies unusual financial allocation behaviors:
- Round lump-sum allocations (exact multiples of ₹5 Lakhs)
- Threshold-adjacent clustering (just below ₹10L, ₹25L, or ₹50L administrative caps)
- Benford's Law first-digit distribution patterns
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from collections import Counter
from .constants import (
    ROUND_AMOUNT_5LAKH,
    THRESHOLD_10L_LOWER, THRESHOLD_10L_UPPER,
    THRESHOLD_25L_LOWER, THRESHOLD_25L_UPPER,
    THRESHOLD_50L_LOWER, THRESHOLD_50L_UPPER
)


def detect_amount_anomalies(
    df_works: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Computes amount behavior indicators and threshold clustering flags.
    
    Returns:
        df_amount: DataFrame containing amount anomaly features
        summary: Statistical summary dictionary of amount findings
    """
    df = df_works.copy()
    amt = pd.to_numeric(df["sanction_amount"], errors="coerce")
    valid_amt = amt.notna() & (amt > 0)
    
    # 1. Round Lump-Sum Sanctions
    is_round_5l = (valid_amt & (amt >= ROUND_AMOUNT_5LAKH) & ((amt % ROUND_AMOUNT_5LAKH) == 0.0)).astype(int)
    
    # 2. Threshold-Adjacent Clustering (Just Below Major Administrative Ceilings)
    is_below_10l = (valid_amt & (amt >= THRESHOLD_10L_LOWER) & (amt < THRESHOLD_10L_UPPER))
    is_below_25l = (valid_amt & (amt >= THRESHOLD_25L_LOWER) & (amt < THRESHOLD_25L_UPPER))
    is_below_50l = (valid_amt & (amt >= THRESHOLD_50L_LOWER) & (amt < THRESHOLD_50L_UPPER))
    
    is_threshold_adjacent = (is_below_10l | is_below_25l | is_below_50l).astype(int)
    
    threshold_band = []
    for idx, val in amt.items():
        if pd.isna(val) or val <= 0:
            threshold_band.append("NOT_APPLICABLE")
        elif THRESHOLD_10L_LOWER <= val < THRESHOLD_10L_UPPER:
            threshold_band.append("NEAR_10_LAKH_CAP")
        elif THRESHOLD_25L_LOWER <= val < THRESHOLD_25L_UPPER:
            threshold_band.append("NEAR_25_LAKH_CAP")
        elif THRESHOLD_50L_LOWER <= val < THRESHOLD_50L_UPPER:
            threshold_band.append("NEAR_50_LAKH_CAP")
        else:
            threshold_band.append("NORMAL_BAND")
            
    # 3. Benford First-Digit Extraction
    first_digits = []
    for idx, val in amt.items():
        if pd.isna(val) or val <= 0:
            first_digits.append(np.nan)
        else:
            s_val = str(int(val)).lstrip("0")
            first_digits.append(int(s_val[0]) if s_val else np.nan)
            
    df_amount = pd.DataFrame({
        "is_round_lump_sum_sanction": is_round_5l,
        "is_threshold_adjacent_sanction": is_threshold_adjacent,
        "threshold_adjacent_band": threshold_band,
        "amount_first_digit": first_digits
    }, index=df.index)
    
    # Summary Census
    fd_counts = Counter([d for d in first_digits if pd.notna(d)])
    tot_fd = sum(fd_counts.values())
    benford_dist = {}
    for d in range(1, 10):
        obs = round(fd_counts.get(d, 0) / tot_fd * 100.0, 2) if tot_fd > 0 else 0.0
        exp = round(np.log10(1 + 1/d) * 100.0, 2)
        benford_dist[str(d)] = {"observed_pct": obs, "benford_expected_pct": exp}
        
    summary = {
        "works_with_round_lump_sum_5l": int(is_round_5l.sum()),
        "works_with_threshold_adjacent_sanction": int(is_threshold_adjacent.sum()),
        "threshold_breakdown": {
            "near_10_lakh_cap": int(is_below_10l.sum()),
            "near_25_lakh_cap": int(is_below_25l.sum()),
            "near_50_lakh_cap": int(is_below_50l.sum())
        },
        "benford_first_digit_analysis": benford_dist
    }
    
    return df_amount, summary
