"""
Financial and Budget Utilization Feature Engineering Module
Computes financial ratios, savings, expenditure frequencies, and progress-mismatch indicators.
"""

import pandas as pd
import numpy as np
from .constants import (
    MICRO_AMOUNT_THRESHOLD,
    PROGRESS_MISMATCH_DISBURSEMENT_RATIO
)


def engineer_financial_features(df_master: pd.DataFrame, df_exp: pd.DataFrame = None) -> pd.DataFrame:
    """
    Generates financial, utilization, remaining funds, and expenditure-to-progress features.
    
    Returns:
        DataFrame of engineered financial features aligned with df_master.
    """
    feats = pd.DataFrame(index=df_master.index)
    
    rec_amt = pd.to_numeric(df_master["recommended_amount"], errors="coerce")
    sanc_amt = pd.to_numeric(df_master["sanction_amount"], errors="coerce")
    comp_amt = pd.to_numeric(df_master["disbursed_at_completion"], errors="coerce")
    exp_amt = pd.to_numeric(df_master["total_expenditure_disbursed"], errors="coerce").fillna(0.0)
    tx_count = pd.to_numeric(df_master["expenditure_transaction_count"], errors="coerce").fillna(0).astype(int)
    
    # 1. Base Financial Amounts
    feats["recommended_amount"] = rec_amt
    feats["sanction_amount"] = sanc_amt
    feats["disbursed_at_completion"] = comp_amt
    feats["total_expenditure_disbursed"] = exp_amt
    feats["expenditure_transaction_count"] = tx_count
    
    # Effective work cost: Highest hierarchical cost available for the project
    # Priority: Sanction Amount -> Disbursed at Completion -> Recommended Amount -> Total Expenditure Disbursed (>0)
    exp_nonzero = exp_amt.replace(0.0, np.nan)
    feats["effective_work_cost"] = sanc_amt.combine_first(comp_amt).combine_first(rec_amt).combine_first(exp_nonzero)
    
    # 2. Financial Ratios & Deviations
    # Sanction to Recommendation Ratio
    feats["sanction_to_recommended_ratio"] = np.where(
        (rec_amt.notna()) & (sanc_amt.notna()) & (rec_amt > 0),
        (sanc_amt / rec_amt).round(4),
        np.nan
    )
    
    # Cost Deviation (Sanction vs Recommended)
    feats["cost_deviation_amount"] = np.where(
        (rec_amt.notna()) & (sanc_amt.notna()),
        (sanc_amt - rec_amt).round(2),
        np.nan
    )
    
    # Completion Disbursed to Sanction Ratio (Budget Utilization at Completion)
    feats["completion_disbursed_to_sanction_ratio"] = np.where(
        (sanc_amt.notna()) & (comp_amt.notna()) & (sanc_amt > 0),
        (comp_amt / sanc_amt).round(4),
        np.nan
    )
    
    # Remaining Unspent Budget at Completion
    feats["completion_remaining_unspent_amount"] = np.where(
        (sanc_amt.notna()) & (comp_amt.notna()),
        (sanc_amt - comp_amt).round(2),
        np.nan
    )
    
    # Completion Savings Percentage
    feats["completion_savings_pct"] = np.where(
        (sanc_amt.notna()) & (comp_amt.notna()) & (sanc_amt > 0),
        (((sanc_amt - comp_amt) / sanc_amt) * 100.0).round(2),
        np.nan
    )
    
    # Cumulative Expenditure to Sanction Ratio (for works linked to expenditure ledger)
    feats["expenditure_to_sanction_ratio"] = np.where(
        (sanc_amt.notna()) & (exp_amt > 0) & (sanc_amt > 0),
        (exp_amt / sanc_amt).round(4),
        np.nan
    )
    
    # 3. Transaction-Level Metrics per Work
    feats["expenditure_avg_transaction_amount"] = np.where(
        tx_count > 0,
        (exp_amt / tx_count).round(2),
        np.nan
    )
    
    # Calculate payment interval frequency from df_exp if provided
    if df_exp is not None and not df_exp.empty:
        exp_dates = df_exp[df_exp["work_id"].notna()].copy()
        exp_dates["exp_dt"] = pd.to_datetime(exp_dates["expenditure_date"], errors="coerce")
        
        # Group by work_id to compute date span and frequency
        span_df = exp_dates.groupby("work_id").agg(
            min_date=("exp_dt", "min"),
            max_date=("exp_dt", "max"),
            cnt=("exp_dt", "count")
        )
        span_df["span_days"] = (span_df["max_date"] - span_df["min_date"]).dt.days
        span_df["payment_frequency_days"] = np.where(
            span_df["cnt"] > 1,
            (span_df["span_days"] / (span_df["cnt"] - 1)).round(1),
            np.nan
        )
        
        # Merge back on work_id
        freq_map = span_df["payment_frequency_days"].to_dict()
        feats["expenditure_payment_frequency_days"] = df_master["work_id"].map(freq_map)
    else:
        feats["expenditure_payment_frequency_days"] = np.nan
        
    # 4. Expenditure-to-Progress Mismatch Indicator
    # Flags projects where cumulative disbursements >= 80% of sanction, but status remains non-completed
    non_completed_statuses = [
        "Physical Inspection",
        "Vendor Identification",
        "Sanction",
        "Sanctioned",
        "Work partially Completed",
        "Time Estimation"
    ]
    is_in_progress_status = df_master["current_work_status"].isin(non_completed_statuses)
    
    feats["expenditure_to_progress_mismatch_flag"] = np.where(
        is_in_progress_status & (feats["expenditure_to_sanction_ratio"] >= PROGRESS_MISMATCH_DISBURSEMENT_RATIO),
        1,
        0
    )
    
    # 5. Micro-Amount Entry Flag
    # Flags positive entries <= ₹100.00 representing portal testing or nominal bookkeeping records
    feats["is_micro_amount_entry"] = np.where(
        (feats["effective_work_cost"].notna()) & 
        (feats["effective_work_cost"] > 0) & 
        (feats["effective_work_cost"] <= MICRO_AMOUNT_THRESHOLD),
        1,
        0
    )
    
    return feats
