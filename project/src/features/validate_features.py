"""
Validation and Quality Assurance Module for Feature Engineering Layer
Validates schema conformances, boundary conditions, zero label fabrication,
and integrity across all generated feature matrices.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any


def validate_feature_datasets(
    feats_master: pd.DataFrame,
    feats_exp: pd.DataFrame,
    feats_ida: pd.DataFrame,
    feats_mp: pd.DataFrame,
    feats_vendor: pd.DataFrame
) -> Dict[str, Any]:
    """
    Executes automated validation checks across all engineered feature datasets.
    """
    val_report = {
        "dataset_census": {
            "features_works_master": {
                "rows": len(feats_master),
                "columns": len(feats_master.columns),
                "column_names": list(feats_master.columns)
            },
            "features_expenditures": {
                "rows": len(feats_exp),
                "columns": len(feats_exp.columns),
                "column_names": list(feats_exp.columns)
            },
            "features_district_ida_summary": {
                "rows": len(feats_ida),
                "columns": len(feats_ida.columns),
                "column_names": list(feats_ida.columns)
            },
            "features_mp_summary": {
                "rows": len(feats_mp),
                "columns": len(feats_mp.columns),
                "column_names": list(feats_mp.columns)
            },
            "features_vendor_summary": {
                "rows": len(feats_vendor),
                "columns": len(feats_vendor.columns),
                "column_names": list(feats_vendor.columns)
            }
        },
        "integrity_checks": {},
        "boundary_checks": {},
        "governance_guardrails": {}
    }
    
    # 1. Integrity Checks
    val_report["integrity_checks"]["master_surrogate_key_unique"] = bool(
        feats_master["surrogate_work_id"].nunique() == len(feats_master)
    )
    val_report["integrity_checks"]["expenditure_id_unique"] = bool(
        feats_exp["expenditure_id"].nunique() == len(feats_exp)
    )
    val_report["integrity_checks"]["ida_id_unique"] = bool(
        feats_ida["ida_id"].nunique() == len(feats_ida)
    )
    val_report["integrity_checks"]["mp_id_unique"] = bool(
        feats_mp["mp_id"].nunique() == len(feats_mp)
    )
    val_report["integrity_checks"]["vendor_id_unique"] = bool(
        feats_vendor["vendor_id"].nunique() == len(feats_vendor)
    )
    
    # 2. Boundary and Domain Value Checks
    val_report["boundary_checks"]["negative_sanction_amounts_count"] = int(
        (feats_master["sanction_amount"].dropna() < 0).sum()
    )
    val_report["boundary_checks"]["negative_expenditure_amounts_count"] = int(
        (feats_exp["fund_disbursed_amount"].dropna() < 0).sum()
    )
    val_report["boundary_checks"]["negative_sanction_duration_count"] = int(
        (feats_master["days_recommend_to_sanction"].dropna() < 0).sum()
    )
    val_report["boundary_checks"]["negative_completion_duration_count"] = int(
        (feats_master["days_sanction_to_completion"].dropna() < 0).sum()
    )
    val_report["boundary_checks"]["sanction_delay_exceeds_75d_count"] = int(
        (feats_master["sanction_delay_exceeds_75d"] == 1).sum()
    )
    val_report["boundary_checks"]["sanction_delay_exceeds_180d_count"] = int(
        (feats_master["sanction_delay_exceeds_180d"] == 1).sum()
    )
    val_report["boundary_checks"]["completion_exceeds_p90_count"] = int(
        (feats_master["completion_exceeds_peer_p90"] == 1).sum()
    )
    val_report["boundary_checks"]["stale_in_progress_payments_count"] = int(
        (feats_exp["is_stale_inprogress_payment"] == 1).sum()
    )
    val_report["boundary_checks"]["expenditure_to_progress_mismatch_count"] = int(
        (feats_master["expenditure_to_progress_mismatch_flag"] == 1).sum()
    )
    val_report["boundary_checks"]["micro_amounts_count_master"] = int(
        (feats_master["is_micro_amount_entry"] == 1).sum()
    )
    val_report["boundary_checks"]["micro_amounts_count_exp"] = int(
        (feats_exp["is_micro_payment_flag"] == 1).sum()
    )
    
    # 3. Governance Guardrail Verifications
    # Verify NO fraud labels were fabricated
    fraud_keywords = ["fraud", "corrupt", "illegal", "guilty", "fake"]
    all_master_cols = [c.lower() for c in feats_master.columns]
    fabricated_cols = [c for c in all_master_cols if any(k in c for k in fraud_keywords)]
    val_report["governance_guardrails"]["fabricated_fraud_columns_found"] = fabricated_cols
    val_report["governance_guardrails"]["guardrail_passed"] = (len(fabricated_cols) == 0)
    
    # 4. Key Metric Distributions
    val_report["key_distributions"] = {
        "days_recommend_to_sanction": {
            "count": int(feats_master["days_recommend_to_sanction"].notna().sum()),
            "mean": round(float(feats_master["days_recommend_to_sanction"].mean()), 2),
            "median": float(feats_master["days_recommend_to_sanction"].median()),
            "min": float(feats_master["days_recommend_to_sanction"].min()),
            "max": float(feats_master["days_recommend_to_sanction"].max())
        },
        "days_sanction_to_completion": {
            "count": int(feats_master["days_sanction_to_completion"].notna().sum()),
            "mean": round(float(feats_master["days_sanction_to_completion"].mean()), 2),
            "median": float(feats_master["days_sanction_to_completion"].median()),
            "min": float(feats_master["days_sanction_to_completion"].min()),
            "max": float(feats_master["days_sanction_to_completion"].max())
        },
        "effective_work_cost_rupees": {
            "count": int(feats_master["effective_work_cost"].notna().sum()),
            "mean": round(float(feats_master["effective_work_cost"].mean()), 2),
            "median": float(feats_master["effective_work_cost"].median()),
            "total_sum": round(float(feats_master["effective_work_cost"].sum()), 2)
        }
    }
    
    return val_report
