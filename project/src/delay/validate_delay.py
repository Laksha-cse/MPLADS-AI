"""
Validation and Quality Assurance Module for Delay Analytics Layer
Executes comprehensive boundary checks, date validity verifications,
and governance guardrail checks, ensuring zero fraud label injection.
"""

import os
import pandas as pd
import numpy as np
from typing import Dict, Any
from .constants import SNAPSHOT_REFERENCE_DATE


def validate_delay_outputs(
    df_delay: pd.DataFrame,
    peer_df: pd.DataFrame,
    summary_dict: Dict[str, Any],
    raw_csv_dir: str = r"D:\MPLADS_SIH\datasets"
) -> Dict[str, Any]:
    """
    Validates analytical correctness and governance compliance of the delay layer.
    """
    ref_dt = pd.to_datetime(SNAPSHOT_REFERENCE_DATE)
    
    val_report = {
        "dataset_integrity": {},
        "boundary_and_date_checks": {},
        "lifecycle_consistency_checks": {},
        "governance_guardrails": {},
        "raw_csv_integrity": {}
    }
    
    # 1. Dataset Integrity
    n_rows = len(df_delay)
    val_report["dataset_integrity"]["total_master_records"] = n_rows
    val_report["dataset_integrity"]["surrogate_work_id_unique"] = bool(df_delay["surrogate_work_id"].nunique() == n_rows)
    val_report["dataset_integrity"]["formal_work_ids_count"] = int((df_delay["is_formal_work_id"] == 1).sum())
    val_report["dataset_integrity"]["unsanctioned_surrogates_count"] = int((df_delay["is_surrogate_work_id"] == 1).sum())
    
    # 2. Boundary and Date Checks
    rec_sanc_days = df_delay["days_recommend_to_sanction"].dropna()
    sanc_comp_days = df_delay["days_sanction_to_completion"].dropna()
    active_days = df_delay["active_duration_days"].dropna()
    
    val_report["boundary_and_date_checks"]["negative_rec_to_sanc_count"] = int((rec_sanc_days < 0).sum())
    val_report["boundary_and_date_checks"]["negative_sanc_to_comp_count"] = int((sanc_comp_days < 0).sum())
    val_report["boundary_and_date_checks"]["negative_active_days_count"] = int((active_days < 0).sum())
    
    comp_dt = pd.to_datetime(df_delay["completion_date"].dropna())
    val_report["boundary_and_date_checks"]["future_completion_dates_count"] = int((comp_dt > ref_dt).sum())
    
    # 3. Lifecycle Consistency Checks
    completed_rows = df_delay[df_delay["is_physically_completed"] == 1]
    ongoing_rows = df_delay[df_delay["is_physically_completed"] == 0]
    
    val_report["lifecycle_consistency_checks"]["completed_works_count"] = len(completed_rows)
    val_report["lifecycle_consistency_checks"]["ongoing_works_count"] = len(ongoing_rows)
    val_report["lifecycle_consistency_checks"]["ongoing_with_completed_date_count"] = int(ongoing_rows["completion_date"].notna().sum())
    val_report["lifecycle_consistency_checks"]["completed_with_both_dates_count"] = int(completed_rows["days_sanction_to_completion"].notna().sum())
    
    # 4. Governance Guardrails
    fraud_keywords = ["fraud", "corrupt", "illegal", "guilty", "fake"]
    flagged_cols = [c for c in df_delay.columns if any(k in c.lower() for k in fraud_keywords)]
    val_report["governance_guardrails"]["fabricated_fraud_columns"] = flagged_cols
    val_report["governance_guardrails"]["guardrail_passed"] = (len(flagged_cols) == 0)
    
    # 5. Financial Semantic Separation Check
    fin_cols = ["recommended_amount", "sanction_amount", "disbursed_at_completion", "total_expenditure_disbursed"]
    present_fin_cols = [c for c in fin_cols if c in df_delay.columns]
    val_report["lifecycle_consistency_checks"]["semantic_financial_fields_preserved"] = present_fin_cols
    val_report["lifecycle_consistency_checks"]["progress_mismatch_count"] = int((df_delay["expenditure_to_progress_mismatch_flag"] == 1).sum())
    
    # 6. Raw CSV Read-Only Verification
    raw_files = [
        "Expenditure on Completed and On-going Works as on Date (Lok Sabha).csv",
        "Expenditure on Completed and On-going Works as on Date (Rajya Sabha).csv",
        "Works Completed (Lok Sabha).csv",
        "Works Completed (Rajya Sabha).csv",
        "Works Recommended (Lok Sabha).csv",
        "Works Recommended (Rajya Sabha).csv",
        "Works Sanctioned (Lok Sabha).csv",
        "Works Sanctioned (Rajya Sabha).csv"
    ]
    raw_intact = True
    for f in raw_files:
        p = os.path.join(raw_csv_dir, f)
        if not os.path.exists(p) or os.path.getsize(p) == 0:
            raw_intact = False
            break
    val_report["raw_csv_integrity"]["raw_datasets_exist_and_intact"] = raw_intact
    
    # 7. Triage Tier Distribution
    val_report["triage_tier_distribution"] = df_delay["delay_triage_priority"].value_counts().to_dict()
    
    return val_report
