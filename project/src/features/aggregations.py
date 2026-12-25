"""
Entity-Level Aggregation Feature Engineering Module
Computes multidimensional forensic profile summaries for District Authorities (IDA),
Members of Parliament (MP), and Commercial Vendors.
"""

import pandas as pd
import numpy as np
from typing import Dict


def engineer_district_ida_summary(
    df_master: pd.DataFrame,
    df_exp: pd.DataFrame,
    dim_ida: pd.DataFrame
) -> pd.DataFrame:
    """
    Computes district and implementing authority forensic aggregate features across all 775 IDAs.
    """
    base_cols = [c for c in ["ida_id", "state", "district", "authority_designation", "raw_ida"] if c in dim_ida.columns]
    ida_df = dim_ida[base_cols].copy()
    
    # Project counts and completion metrics per (raw_ida, state)
    master_agg = df_master.groupby(["raw_ida", "state"]).agg(
        total_projects=("surrogate_work_id", "count"),
        completed_projects=("is_completed", lambda x: (x == True).sum()),
        sanctioned_projects=("is_sanctioned", lambda x: (x == True).sum()),
        total_sanction_amount=("sanction_amount", "sum"),
        median_sanction_days=("days_to_sanction", "median"),
        median_completion_days=("days_to_completion", "median")
    ).reset_index()
    master_agg["completion_rate_pct"] = np.where(
        master_agg["total_projects"] > 0,
        ((master_agg["completed_projects"] / master_agg["total_projects"]) * 100.0).round(2),
        0.0
    )
    
    # Stalled ongoing projects count (sanctioned, not completed, age > 180 days)
    ref_dt = pd.to_datetime("2026-08-27")
    df_master_copy = df_master.copy()
    df_master_copy["sanc_dt"] = pd.to_datetime(df_master_copy["sanction_date"], errors="coerce")
    df_master_copy["is_stalled"] = (
        (df_master_copy["is_sanctioned"] == True) & 
        (df_master_copy["is_completed"] == False) & 
        ((ref_dt - df_master_copy["sanc_dt"]).dt.days > 180)
    ).astype(int)
    
    stalled_agg = df_master_copy.groupby(["raw_ida", "state"])["is_stalled"].sum().reset_index().rename(
        columns={"is_stalled": "stalled_projects_count"}
    )
    
    # Expenditure & Vendor Concentration (HHI) per (raw_ida, state)
    exp_agg = df_exp.groupby(["raw_ida", "state"]).agg(
        total_expenditure=("fund_disbursed_amount", "sum"),
        expenditure_transactions=("expenditure_id", "count"),
        unique_vendors=("vendor_name", "nunique"),
        pending_payments=("payment_status", lambda x: (x == "Payment In-Progress").sum())
    ).reset_index()
    
    # Calculate Herfindahl-Hirschman Index (HHI) per (raw_ida, state)
    ida_totals = df_exp.groupby(["raw_ida", "state"])["fund_disbursed_amount"].sum().rename("ida_total")
    vendor_ida = df_exp.groupby(["raw_ida", "state", "vendor_name"])["fund_disbursed_amount"].sum().reset_index()
    vendor_ida = vendor_ida.merge(ida_totals, on=["raw_ida", "state"])
    vendor_ida["share_pct"] = (vendor_ida["fund_disbursed_amount"] / vendor_ida["ida_total"]) * 100.0
    vendor_ida["share_sq"] = vendor_ida["share_pct"] ** 2
    hhi_df = vendor_ida.groupby(["raw_ida", "state"])["share_sq"].sum().round(1).reset_index().rename(
        columns={"share_sq": "vendor_herfindahl_index"}
    )
    
    # Merge all into dim_ida on (raw_ida, state)
    result = ida_df.merge(master_agg, on=["raw_ida", "state"], how="left")
    result = result.merge(stalled_agg, on=["raw_ida", "state"], how="left")
    result = result.merge(exp_agg, on=["raw_ida", "state"], how="left")
    result = result.merge(hhi_df, on=["raw_ida", "state"], how="left")
    
    # Fill defaults
    result["total_projects"] = result["total_projects"].fillna(0).astype(int)
    result["completed_projects"] = result["completed_projects"].fillna(0).astype(int)
    result["sanctioned_projects"] = result["sanctioned_projects"].fillna(0).astype(int)
    result["stalled_projects_count"] = result["stalled_projects_count"].fillna(0).astype(int)
    result["total_sanction_amount"] = result["total_sanction_amount"].fillna(0.0).round(2)
    result["total_expenditure"] = result["total_expenditure"].fillna(0.0).round(2)
    result["expenditure_transactions"] = result["expenditure_transactions"].fillna(0).astype(int)
    result["unique_vendors"] = result["unique_vendors"].fillna(0).astype(int)
    result["pending_payments"] = result["pending_payments"].fillna(0).astype(int)
    result["vendor_herfindahl_index"] = result["vendor_herfindahl_index"].fillna(0.0)
    
    return result


def engineer_mp_summary(
    df_master: pd.DataFrame,
    dim_mp: pd.DataFrame
) -> pd.DataFrame:
    """
    Computes Member of Parliament forensic aggregate features and statutory category sums.
    """
    base_cols = [c for c in ["mp_id", "chamber", "mp_name", "state", "constituency", "membership_type", "tenure_bracket"] if c in dim_mp.columns]
    mp_df = dim_mp[base_cols].drop_duplicates(subset=["mp_name", "chamber"]).copy()
    
    # Aggregate from df_master by mp_name and chamber
    master_agg = df_master.groupby(["mp_name", "chamber"]).agg(
        total_recommended_works=("is_recommended", lambda x: (x == True).sum()),
        total_sanctioned_works=("is_sanctioned", lambda x: (x == True).sum()),
        total_completed_works=("is_completed", lambda x: (x == True).sum()),
        total_recommended_amount=("recommended_amount", "sum"),
        total_sanctioned_amount=("sanction_amount", "sum"),
        total_expenditure_disbursed=("total_expenditure_disbursed", "sum"),
        median_sanction_lag_days=("days_to_sanction", "median"),
        trust_society_works_count=("work_category", lambda x: (x == "Trust and Society").sum()),
        repair_renovation_works_count=("work_category", lambda x: (x == "Repair and Renovation").sum())
    ).reset_index()
    
    # Trust & Society total amount
    ts_amt = df_master[df_master["work_category"] == "Trust and Society"].groupby(["mp_name", "chamber"])["sanction_amount"].sum().reset_index().rename(
        columns={"sanction_amount": "trust_society_total_amount"}
    )
    master_agg = master_agg.merge(ts_amt, on=["mp_name", "chamber"], how="left")
    master_agg["trust_society_total_amount"] = master_agg["trust_society_total_amount"].fillna(0.0)
    
    master_agg["sanction_rate_pct"] = np.where(
        master_agg["total_recommended_works"] > 0,
        ((master_agg["total_sanctioned_works"] / master_agg["total_recommended_works"]) * 100.0).round(2),
        0.0
    )
    master_agg["completion_rate_pct"] = np.where(
        master_agg["total_sanctioned_works"] > 0,
        ((master_agg["total_completed_works"] / master_agg["total_sanctioned_works"]) * 100.0).round(2),
        0.0
    )
    
    result = mp_df.merge(master_agg, on=["mp_name", "chamber"], how="left")
    
    # Fill defaults
    num_cols = [
        "total_recommended_works", "total_sanctioned_works", "total_completed_works",
        "trust_society_works_count", "repair_renovation_works_count"
    ]
    for c in num_cols:
        result[c] = result[c].fillna(0).astype(int)
        
    amt_cols = [
        "total_recommended_amount", "total_sanctioned_amount",
        "total_expenditure_disbursed", "trust_society_total_amount"
    ]
    for c in amt_cols:
        result[c] = result[c].fillna(0.0).round(2)
        
    return result


def engineer_vendor_summary(
    df_exp: pd.DataFrame,
    dim_vendor: pd.DataFrame
) -> pd.DataFrame:
    """
    Computes commercial vendor and contractor forensic aggregate features.
    """
    base_cols = [c for c in ["vendor_id", "vendor_name", "primary_state", "primary_district"] if c in dim_vendor.columns]
    ven_df = dim_vendor[base_cols].drop_duplicates(subset=["vendor_name"]).copy()
    
    exp_agg = df_exp.groupby("vendor_name").agg(
        total_disbursed_amount=("fund_disbursed_amount", "sum"),
        total_transactions=("expenditure_id", "count"),
        unique_works_funded=("work_id", "nunique"),
        unique_districts_served=("district", "nunique"),
        unique_mps_associated=("mp_name", "nunique"),
        avg_disbursement_amount=("fund_disbursed_amount", "mean"),
        max_single_disbursement=("fund_disbursed_amount", "max"),
        pending_payments_count=("payment_status", lambda x: (x == "Payment In-Progress").sum()),
        success_payments_count=("payment_status", lambda x: (x == "Payment Success").sum())
    ).reset_index()
    
    exp_agg["payment_success_rate_pct"] = np.where(
        exp_agg["total_transactions"] > 0,
        ((exp_agg["success_payments_count"] / exp_agg["total_transactions"]) * 100.0).round(2),
        0.0
    )
    
    result = ven_df.merge(exp_agg, on="vendor_name", how="left")
    
    result["total_disbursed_amount"] = result["total_disbursed_amount"].fillna(0.0).round(2)
    result["avg_disbursement_amount"] = result["avg_disbursement_amount"].fillna(0.0).round(2)
    result["max_single_disbursement"] = result["max_single_disbursement"].fillna(0.0).round(2)
    
    int_cols = [
        "total_transactions", "unique_works_funded", "unique_districts_served",
        "unique_mps_associated", "pending_payments_count", "success_payments_count"
    ]
    for c in int_cols:
        result[c] = result[c].fillna(0).astype(int)
        
    return result
