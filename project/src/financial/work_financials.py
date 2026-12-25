"""
Work-Level Financial & Sanction Utilization Analysis Module
Computes budget utilization tiers, progress-mismatch indicators,
robust peer-relative cost metrics, and verifies cost-overrun ground truth.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import (
    VERY_LOW_UTILIZATION_THRESHOLD,
    MODERATE_UTILIZATION_THRESHOLD,
    HIGH_UTILIZATION_THRESHOLD,
    HIGH_MULTIPLICITY_COUNT,
    EXTREME_MULTIPLICITY_COUNT,
    MICRO_AMOUNT_THRESHOLD
)
from .peer_benchmarks import build_financial_peer_benchmarks


def analyze_work_financials(
    df_master: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any], pd.DataFrame]:
    """
    Executes project-level financial, utilization, and cost outlier analytics.
    
    Returns:
        feats: Work-level financial feature matrix (aligned with df_master)
        summary: Statistical distribution and census dictionary
        peer_benchmark_df: Benchmark table by peer group
    """
    df = df_master.copy()
    
    rec_amt = pd.to_numeric(df["recommended_amount"], errors="coerce")
    sanc_amt = pd.to_numeric(df["sanction_amount"], errors="coerce")
    comp_amt = pd.to_numeric(df["disbursed_at_completion"], errors="coerce")
    exp_amt = pd.to_numeric(df["total_expenditure_disbursed"], errors="coerce")
    tx_cnt = pd.to_numeric(df["expenditure_transaction_count"], errors="coerce").fillna(0).astype(int)
    
    feats = pd.DataFrame(index=df.index)
    
    # 1. Preserve Strict Semantic Separation of Financial Fields
    feats["recommended_amount"] = rec_amt
    feats["sanction_amount"] = sanc_amt
    feats["disbursed_at_completion"] = comp_amt
    feats["total_expenditure_disbursed"] = exp_amt.replace(0.0, np.nan) # Keep NaN where no expenditure exists
    feats["expenditure_transaction_count"] = tx_cnt
    
    # 2. Mathematical Ratios (strictly preserving NULL where denominator is missing or zero)
    # Cumulative Expenditure to Sanction Ratio (In-progress monitoring)
    has_valid_exp_sanc = (sanc_amt.notna()) & (sanc_amt > 0) & (exp_amt.notna()) & (exp_amt > 0)
    feats["expenditure_to_sanction_ratio"] = np.where(
        has_valid_exp_sanc,
        (exp_amt / sanc_amt).round(4),
        np.nan
    )
    
    # Remaining Sanction Budget from Cumulative Expenditure
    feats["remaining_sanction_amount"] = np.where(
        (sanc_amt.notna()) & (exp_amt.notna()) & (exp_amt > 0),
        (sanc_amt - exp_amt).round(2),
        np.nan
    )
    
    # Completion Disbursed to Sanction Ratio (Post-completion audit)
    has_valid_comp_sanc = (sanc_amt.notna()) & (sanc_amt > 0) & (comp_amt.notna()) & (comp_amt > 0)
    feats["completion_disbursed_to_sanction_ratio"] = np.where(
        has_valid_comp_sanc,
        (comp_amt / sanc_amt).round(4),
        np.nan
    )
    
    feats["completion_remaining_unspent_amount"] = np.where(
        (sanc_amt.notna()) & (comp_amt.notna()),
        (sanc_amt - comp_amt).round(2),
        np.nan
    )
    
    # 3. Sanction Utilization Category (Observed Cumulative Expenditure vs Sanction)
    util_categories = []
    for idx, r in feats["expenditure_to_sanction_ratio"].items():
        if pd.isna(r):
            util_categories.append("NO_EXPENDITURE_TRACKED")
        elif r < VERY_LOW_UTILIZATION_THRESHOLD:
            util_categories.append("VERY_LOW_UTILIZATION")
        elif r < MODERATE_UTILIZATION_THRESHOLD:
            util_categories.append("MODERATE_UTILIZATION")
        elif r < HIGH_UTILIZATION_THRESHOLD:
            util_categories.append("HIGH_UTILIZATION")
        else:
            util_categories.append("NEAR_FULL_UTILIZATION")
    feats["sanction_utilization_category"] = util_categories
    
    # 4. Cost-Overrun Ground Truth Check
    # Verify if observed expenditure or completion disbursement exceeds sanction amount
    overrun_exp = (has_valid_exp_sanc & (exp_amt > sanc_amt)).astype(int)
    overrun_comp = (has_valid_comp_sanc & (comp_amt > sanc_amt)).astype(int)
    feats["is_cost_overrun_flag"] = (overrun_exp | overrun_comp).astype(int)
    
    # 5. Multiplicity Metrics
    feats["is_high_multiplicity_work"] = (tx_cnt >= HIGH_MULTIPLICITY_COUNT).astype(int)
    feats["is_extreme_multiplicity_work"] = (tx_cnt >= EXTREME_MULTIPLICITY_COUNT).astype(int)
    
    # 6. Micro-Amount Flag on Work Level
    # Flags projects with baseline capital <= 100 (portal testing or nominal entries)
    is_micro_work = (
        ((sanc_amt.notna()) & (sanc_amt > 0) & (sanc_amt <= MICRO_AMOUNT_THRESHOLD)) |
        ((comp_amt.notna()) & (comp_amt > 0) & (comp_amt <= MICRO_AMOUNT_THRESHOLD)) |
        ((exp_amt.notna()) & (exp_amt > 0) & (exp_amt <= MICRO_AMOUNT_THRESHOLD)) |
        ((rec_amt.notna()) & (rec_amt > 0) & (rec_amt <= MICRO_AMOUNT_THRESHOLD))
    ).astype(int)
    feats["is_micro_amount_work"] = is_micro_work
    
    # 7. Progress Mismatch Indicator
    # Re-verify and preserve the 137 progress mismatch works
    non_completed_statuses = [
        "Physical Inspection",
        "Vendor Identification",
        "Sanction",
        "Sanctioned",
        "Work partially Completed",
        "Time Estimation"
    ]
    is_in_progress = df["current_work_status"].isin(non_completed_statuses)
    feats["expenditure_to_progress_mismatch_flag"] = np.where(
        is_in_progress & has_valid_exp_sanc & (feats["expenditure_to_sanction_ratio"] >= 0.80),
        1,
        0
    )
    
    # 8. Peer Benchmarks on Sanction Amounts
    temp_sanc = pd.DataFrame({
        "work_category": df["work_category"],
        "state": df["state"],
        "sanction_amount": sanc_amt
    })
    peer_benchmark_df, lookup = build_financial_peer_benchmarks(
        temp_sanc, "sanction_amount", "sanc"
    )
    
    # Map peer benchmarks and compute Modified Z-Scores
    med_list, mad_list, p90_list, p95_list, modz_list, out95_list = [], [], [], [], [], []
    global_sanc = lookup.get("GLOBAL_ALL")
    
    for idx, row in df.iterrows():
        amt = sanc_amt.loc[idx]
        if pd.isna(amt) or amt <= 0:
            med_list.append(np.nan)
            mad_list.append(np.nan)
            p90_list.append(np.nan)
            p95_list.append(np.nan)
            modz_list.append(np.nan)
            out95_list.append(np.nan)
            continue
            
        cat = str(row.get("work_category", "Normal/Others")) if pd.notna(row.get("work_category")) else "Normal/Others"
        st = str(row.get("state", "Unknown")) if pd.notna(row.get("state")) else "Unknown"
        pg = f"{cat} | {st}"
        
        bench = lookup.get(pg, lookup.get(f"{cat} | NATIONAL", global_sanc))
        med = bench["median"]
        mad = bench["mad"]
        p90 = bench["p90"]
        p95 = bench["p95"]
        
        med_list.append(med)
        mad_list.append(mad)
        p90_list.append(p90)
        p95_list.append(p95)
        
        # Robust Modified Z-Score: 0.6745 * (x - median) / MAD
        if mad > 0:
            mod_z = round(0.6745 * (amt - med) / mad, 3)
        else:
            mod_z = 0.0
        modz_list.append(mod_z)
        out95_list.append(int(amt > p95))
        
    feats["sanction_peer_median"] = med_list
    feats["sanction_peer_mad"] = mad_list
    feats["sanction_peer_p90"] = p90_list
    feats["sanction_peer_p95"] = p95_list
    feats["sanction_modified_zscore"] = modz_list
    feats["is_sanction_peer_outlier_p95"] = out95_list
    
    # Summary Dictionary
    summary = {
        "total_works": len(df),
        "works_with_sanction_amount": int(sanc_amt.notna().sum()),
        "works_with_observed_expenditure": int(has_valid_exp_sanc.sum()),
        "works_with_completion_disbursement": int(has_valid_comp_sanc.sum()),
        "cost_overrun_cases_found": int(feats["is_cost_overrun_flag"].sum()),
        "cost_overrun_statement": "No observed expenditure-over-sanction cases were found in the available snapshot." if feats["is_cost_overrun_flag"].sum() == 0 else f"{feats['is_cost_overrun_flag'].sum()} cases found.",
        "utilization_distribution": feats["sanction_utilization_category"].value_counts().to_dict(),
        "progress_mismatch_count": int((feats["expenditure_to_progress_mismatch_flag"] == 1).sum()),
        "high_multiplicity_works_count": int((feats["is_high_multiplicity_work"] == 1).sum()),
        "extreme_multiplicity_works_count": int((feats["is_extreme_multiplicity_work"] == 1).sum()),
        "micro_amount_works_count": int((feats["is_micro_amount_work"] == 1).sum()),
        "sanction_peer_outliers_p95_count": int((feats["is_sanction_peer_outlier_p95"] == 1).sum())
    }
    
    return feats, summary, peer_benchmark_df
