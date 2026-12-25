"""
Expenditure Transaction Feature Engineering Module
Generates transaction-level features, sequence positions, inter-payment intervals,
stale payment flags, and district-level vendor market share indicators.
"""

import pandas as pd
import numpy as np
from .constants import (
    SNAPSHOT_REFERENCE_DATE,
    STALE_PAYMENT_DAYS,
    MICRO_AMOUNT_THRESHOLD
)


def engineer_expenditure_features(df_exp: pd.DataFrame) -> pd.DataFrame:
    """
    Generates granular transaction-level features for all 15,000 disbursement records.
    
    Returns:
        DataFrame of engineered transaction features aligned with df_exp.
    """
    df = df_exp.copy()
    ref_dt = pd.to_datetime(SNAPSHOT_REFERENCE_DATE)
    
    # 1. Base Identifiers and Categoricals
    feats = pd.DataFrame(index=df.index)
    feats["expenditure_id"] = df["expenditure_id"]
    feats["work_id"] = df["work_id"]
    feats["chamber"] = df["chamber"]
    feats["is_lok_sabha"] = (df["chamber"] == "Lok Sabha").astype(int)
    feats["is_rajya_sabha"] = (df["chamber"] == "Rajya Sabha").astype(int)
    feats["state"] = df["state"]
    feats["district"] = df["district"]
    feats["authority_designation"] = df["authority_designation"]
    feats["mp_name"] = df["mp_name"]
    feats["vendor_name"] = df["vendor_name"]
    feats["payment_status"] = df["payment_status"]
    
    # 2. Financial Amount & Flags
    amt = pd.to_numeric(df["fund_disbursed_amount"], errors="coerce").fillna(0.0)
    feats["fund_disbursed_amount"] = amt
    feats["is_micro_payment_flag"] = (amt <= MICRO_AMOUNT_THRESHOLD).astype(int)
    
    # 3. Date & Temporal Features
    exp_dt = pd.to_datetime(df["expenditure_date"], errors="coerce")
    feats["expenditure_date"] = exp_dt.dt.strftime("%Y-%m-%d")
    feats["expenditure_year"] = exp_dt.dt.year
    feats["expenditure_month"] = exp_dt.dt.month
    feats["expenditure_year_month"] = exp_dt.dt.to_period("M").astype(str)
    feats["expenditure_quarter"] = exp_dt.dt.to_period("Q").astype(str)
    
    # 4. Payment Settlement & Staleness
    feats["payment_status_is_success"] = (df["payment_status"] == "Payment Success").astype(int)
    feats["payment_status_is_inprogress"] = (df["payment_status"] == "Payment In-Progress").astype(int)
    
    stale_days = np.where(
        feats["payment_status_is_inprogress"] == 1,
        (ref_dt - exp_dt).dt.days,
        0
    )
    feats["stale_inprogress_days"] = stale_days
    feats["is_stale_inprogress_payment"] = (
        (feats["payment_status_is_inprogress"] == 1) & (stale_days > STALE_PAYMENT_DAYS)
    ).astype(int)
    
    # 5. Multi-Installment Work Sequencing
    # Sort by work_id, expenditure_date, and expenditure_id to establish unambiguous sequence
    df_sorted = df.copy()
    df_sorted["exp_dt"] = exp_dt
    df_sorted["orig_idx"] = df.index
    df_sorted = df_sorted.sort_values(by=["work_id", "exp_dt", "expenditure_id"])
    
    # Compute transaction sequence number
    df_sorted["transaction_sequence_num"] = df_sorted.groupby("work_id").cumcount() + 1
    
    # Compute total transactions per work
    work_tx_counts = df_sorted.groupby("work_id")["expenditure_id"].transform("count")
    df_sorted["total_work_transactions"] = work_tx_counts
    df_sorted["is_final_installment_on_work"] = (
        df_sorted["transaction_sequence_num"] == df_sorted["total_work_transactions"]
    ).astype(int)
    
    # Compute time lag since first expenditure and previous expenditure on same work
    first_exp_dt = df_sorted.groupby("work_id")["exp_dt"].transform("min")
    df_sorted["days_since_first_work_expenditure"] = (df_sorted["exp_dt"] - first_exp_dt).dt.days
    
    # Previous expenditure date
    prev_exp_dt = df_sorted.groupby("work_id")["exp_dt"].shift(1)
    df_sorted["days_since_prev_expenditure"] = (df_sorted["exp_dt"] - prev_exp_dt).dt.days
    
    # Reindex back to original order
    df_sorted = df_sorted.sort_values(by="orig_idx")
    feats["transaction_sequence_num"] = df_sorted["transaction_sequence_num"].values
    feats["total_work_transactions"] = df_sorted["total_work_transactions"].values
    feats["is_final_installment_on_work"] = df_sorted["is_final_installment_on_work"].values
    feats["days_since_first_work_expenditure"] = df_sorted["days_since_first_work_expenditure"].values
    feats["days_since_prev_expenditure"] = df_sorted["days_since_prev_expenditure"].values
    
    # 6. Vendor Concentration within District
    district_totals = df.groupby(["state", "district"])["fund_disbursed_amount"].sum().rename("dist_total_amount")
    district_tx_counts = df.groupby(["state", "district"])["expenditure_id"].count().rename("dist_total_tx")
    
    vendor_dist = df.groupby(["state", "district", "vendor_name"])["fund_disbursed_amount"].sum().rename("vendor_dist_amount").reset_index()
    vendor_dist = vendor_dist.merge(district_totals, on=["state", "district"])
    vendor_dist = vendor_dist.merge(district_tx_counts, on=["state", "district"])
    
    vendor_dist["vendor_district_market_share"] = (
        vendor_dist["vendor_dist_amount"] / vendor_dist["dist_total_amount"]
    ).round(4)
    
    # Rank vendor in district (Rank 1 = Highest spending recipient)
    vendor_dist["vendor_district_rank"] = (
        vendor_dist.groupby(["state", "district"])["vendor_dist_amount"]
        .rank(ascending=False, method="dense")
        .astype(int)
    )
    
    # Merge vendor market metrics back to transactions
    merged_vendor = df[["state", "district", "vendor_name"]].merge(
        vendor_dist[["state", "district", "vendor_name", "vendor_district_market_share", "vendor_district_rank", "dist_total_tx"]],
        on=["state", "district", "vendor_name"],
        how="left"
    )
    
    feats["vendor_district_market_share"] = merged_vendor["vendor_district_market_share"].values
    feats["vendor_district_rank"] = merged_vendor["vendor_district_rank"].values
    
    # High vendor share flag: >= 30% of district spending where district has at least 10 transactions
    feats["is_high_vendor_district_share"] = (
        (merged_vendor["vendor_district_market_share"] >= 0.30) & 
        (merged_vendor["dist_total_tx"] >= 10)
    ).astype(int).values
    
    return feats
