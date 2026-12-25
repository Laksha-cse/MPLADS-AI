"""
Payment Transaction Analysis Module
SIH26102 — Phase 3C Financial Anomaly Analytics Layer

Analyzes transaction vouchers (N = 15,000) for:
- Micro-amount payments (<= ₹100)
- Large & extreme voucher amounts (p95, p99)
- Round-number lump-sum distributions
- Multi-installment multiplicity and same-day payment bursts
- Inter-payment durations (rapid bursts <= 7d vs prolonged gaps >= 180d)
- Stale pending disbursements
- Work-level transaction aggregations
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import (
    MICRO_AMOUNT_THRESHOLD,
    LARGE_TRANSACTION_P95,
    EXTREME_TRANSACTION_P99,
    HIGH_MULTIPLICITY_COUNT,
    EXTREME_MULTIPLICITY_COUNT,
    RAPID_INTERVAL_DAYS,
    PROLONGED_INTERVAL_DAYS
)


def analyze_transactions(
    df_exp: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Executes transaction-level voucher analysis and aggregates back to work level.
    
    Args:
        df_exp: DataFrame of features_expenditures.csv (15,000 rows)
        
    Returns:
        df_tx: Enriched transaction-level DataFrame (15,000 rows)
        df_work_agg: Work-level aggregated transaction metrics (10,145 rows)
        summary: Statistical summary dictionary of findings
    """
    tx = df_exp.copy()
    
    # 1. Financial Amounts & Log Transforms
    amt = pd.to_numeric(tx["fund_disbursed_amount"], errors="coerce").fillna(0.0)
    tx["fund_disbursed_amount"] = amt
    # Non-negative log10 transform for statistical modeling (clamped at 1.0 for <= 1 micro payments)
    tx["log10_disbursed_amount"] = np.log10(np.maximum(amt, 1.0)).round(4)
    
    # 2. Micro-Payment & Voucher Magnitude Flags
    tx["is_micro_payment_flag"] = (amt <= MICRO_AMOUNT_THRESHOLD).astype(int)
    tx["is_large_transaction_p95"] = (amt >= LARGE_TRANSACTION_P95).astype(int)
    tx["is_extreme_transaction_p99"] = (amt >= EXTREME_TRANSACTION_P99).astype(int)
    
    # 3. Round Number Administrative Lump-Sum Flag
    # Identifies vouchers with exact multiple of ₹50,000 (indicative of uniform allocation vs measured bills)
    tx["is_round_lump_sum"] = (
        (amt >= 50000.0) & ((amt % 50000.0) == 0.0)
    ).astype(int)
    
    # 4. Same-Day Multi-Tranche Cluster Detection
    same_day_counts = tx.groupby(["work_id", "expenditure_date"])["expenditure_id"].transform("count")
    same_day_sums = tx.groupby(["work_id", "expenditure_date"])["fund_disbursed_amount"].transform("sum")
    tx["same_day_tranche_count"] = same_day_counts.astype(int)
    tx["same_day_tranche_total_amount"] = same_day_sums.round(2)
    tx["is_same_day_tranche"] = (same_day_counts > 1).astype(int)
    
    # 5. Payment Interval Analytics
    # Interval between consecutive payments on the same project
    days_prev = pd.to_numeric(tx["days_since_prev_expenditure"], errors="coerce")
    tx["days_since_prev_expenditure"] = days_prev
    tx["is_rapid_interval"] = (days_prev.notna() & (days_prev <= RAPID_INTERVAL_DAYS)).astype(int)
    tx["is_prolonged_interval"] = (days_prev.notna() & (days_prev >= PROLONGED_INTERVAL_DAYS)).astype(int)
    
    # 6. Work-Level Multiplicity Metrics on Transactions
    tx_cnt = pd.to_numeric(tx["total_work_transactions"], errors="coerce").fillna(1).astype(int)
    tx["total_work_transactions"] = tx_cnt
    tx["is_high_multiplicity_tx"] = (tx_cnt >= HIGH_MULTIPLICITY_COUNT).astype(int)
    tx["is_extreme_multiplicity_tx"] = (tx_cnt >= EXTREME_MULTIPLICITY_COUNT).astype(int)
    
    # 7. Tranche Share of Total Project Expenditure
    work_tot_exp = tx.groupby("work_id")["fund_disbursed_amount"].transform("sum")
    tx["work_total_expenditure"] = work_tot_exp.round(2)
    tx["tranche_share_of_work_expenditure"] = np.where(
        work_tot_exp > 0,
        (amt / work_tot_exp).round(4),
        np.nan
    )
    # A single installment consuming >= 80% of project funds when multiple vouchers exist
    tx["is_dominant_tranche"] = (
        (tx_cnt > 1) & (tx["tranche_share_of_work_expenditure"] >= 0.80)
    ).astype(int)
    
    # 8. Stale Pending Payments Preservation
    stale_inprog = pd.to_numeric(tx.get("is_stale_inprogress_payment", 0), errors="coerce").fillna(0).astype(int)
    tx["is_stale_inprogress_payment"] = stale_inprog
    
    # 9. Work-Level Aggregation
    # Computes project-level aggregates to enrich work master table
    agg_funcs = {
        "fund_disbursed_amount": ["mean", "median", "max", "min"],
        "is_same_day_tranche": "max",
        "is_rapid_interval": "max",
        "is_prolonged_interval": "max",
        "is_micro_payment_flag": "max",
        "is_extreme_transaction_p99": "max",
        "is_stale_inprogress_payment": "max"
    }
    work_grp = tx.groupby("work_id").agg(agg_funcs)
    work_grp.columns = [
        "tx_mean_amount",
        "tx_median_amount",
        "tx_max_amount",
        "tx_min_amount",
        "has_same_day_tranche",
        "has_rapid_tranche",
        "has_prolonged_interval",
        "has_micro_transaction",
        "has_extreme_transaction",
        "has_stale_payment"
    ]
    work_grp = work_grp.reset_index()
    
    # Identify primary vendor per work (vendor with largest total payment amount on that work)
    vendor_work_sums = tx.groupby(["work_id", "vendor_name"])["fund_disbursed_amount"].sum().reset_index()
    vendor_work_sorted = vendor_work_sums.sort_values(["work_id", "fund_disbursed_amount"], ascending=[True, False])
    primary_vendor_df = vendor_work_sorted.drop_duplicates(subset=["work_id"], keep="first")[
        ["work_id", "vendor_name", "fund_disbursed_amount"]
    ].rename(columns={
        "vendor_name": "primary_vendor_name",
        "fund_disbursed_amount": "primary_vendor_work_expenditure"
    })
    
    # Vendor diversity per work
    vendor_counts = tx.groupby("work_id")["vendor_name"].nunique().reset_index().rename(
        columns={"vendor_name": "work_distinct_vendor_count"}
    )
    
    df_work_agg = work_grp.merge(primary_vendor_df, on="work_id", how="left")
    df_work_agg = df_work_agg.merge(vendor_counts, on="work_id", how="left")
    
    # 10. Summary Census
    summary = {
        "total_transactions": len(tx),
        "unique_works_with_transactions": int(tx["work_id"].nunique()),
        "micro_transactions_count": int(tx["is_micro_payment_flag"].sum()),
        "large_transactions_p95_count": int(tx["is_large_transaction_p95"].sum()),
        "extreme_transactions_p99_count": int(tx["is_extreme_transaction_p99"].sum()),
        "round_lump_sum_count": int(tx["is_round_lump_sum"].sum()),
        "same_day_tranche_transactions_count": int(tx["is_same_day_tranche"].sum()),
        "rapid_interval_transactions_count": int(tx["is_rapid_interval"].sum()),
        "prolonged_interval_transactions_count": int(tx["is_prolonged_interval"].sum()),
        "dominant_tranche_count": int(tx["is_dominant_tranche"].sum()),
        "stale_inprogress_payments_count": int(tx["is_stale_inprogress_payment"].sum()),
        "max_work_multiplicity": int(tx["total_work_transactions"].max()),
        "works_with_same_day_tranches": int((df_work_agg["has_same_day_tranche"] == 1).sum()),
        "works_with_rapid_tranches": int((df_work_agg["has_rapid_tranche"] == 1).sum()),
        "works_with_prolonged_intervals": int((df_work_agg["has_prolonged_interval"] == 1).sum())
    }
    
    return tx, df_work_agg, summary
