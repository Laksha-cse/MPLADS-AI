"""
Traceability, Linkage Integrity, and Data Quality Feature Engineering Module
Generates metadata flags, lifecycle linkage classifications, and data completeness metrics.
"""

import pandas as pd
import numpy as np


def determine_linkage_status(row: pd.Series) -> str:
    """
    Classifies the exact multi-table lifecycle linkage profile of each project.
    """
    is_rec = bool(row.get("is_recommended", False))
    is_sanc = bool(row.get("is_sanctioned", False))
    is_comp = bool(row.get("is_completed", False))
    has_exp = bool(row.get("has_expenditure", False))
    is_surr = (row.get("work_id_status") == "UNSANCTIONED_PROPOSAL") or pd.isna(row.get("work_id"))
    
    if is_surr:
        return "REC_ONLY_UNSANCTIONED"
    
    if is_rec and is_sanc and is_comp and has_exp:
        return "FULL_LIFECYCLE_WITH_EXPENDITURE"
    elif is_rec and is_sanc and is_comp:
        return "FULL_LIFECYCLE_COMPLETED"
    elif is_rec and is_sanc and has_exp:
        return "REC_SANC_FUNDED_ONGOING"
    elif is_rec and is_sanc:
        return "REC_SANC_ONGOING"
    elif is_sanc and is_comp and has_exp:
        return "SANC_COMP_FUNDED"
    elif is_sanc and is_comp:
        return "SANC_COMP_NO_REC"
    elif is_sanc and has_exp:
        return "SANC_FUNDED_NO_REC"
    elif is_sanc:
        return "SANC_ONLY_NO_REC"
    elif is_comp and has_exp:
        return "COMP_FUNDED_HISTORICAL"
    elif is_comp:
        return "COMP_ONLY_HISTORICAL"
    elif is_rec:
        return "REC_ONLY_PENDING"
    elif has_exp:
        return "EXP_ONLY_CROSS_COHORT"
    else:
        return "UNKNOWN_LINKAGE"


def engineer_traceability_features(df_master: pd.DataFrame) -> pd.DataFrame:
    """
    Generates data quality, completeness, and audit traceability features.
    
    Returns:
        DataFrame of traceability features aligned with df_master.
    """
    feats = pd.DataFrame(index=df_master.index)
    
    # 1. Identifier Typology Flags
    is_surr = (df_master["work_id_status"] == "UNSANCTIONED_PROPOSAL") | df_master["work_id"].isna()
    feats["is_formal_work_id"] = (~is_surr).astype(int)
    feats["is_surrogate_work_id"] = is_surr.astype(int)
    feats["work_id_status"] = np.where(is_surr, "UNSANCTIONED_PROPOSAL", "VALID_FORMAL_ID")
    
    # 2. Lifecycle Linkage Typology
    feats["linkage_status"] = df_master.apply(determine_linkage_status, axis=1)
    
    # 3. Source Provenance Tracking
    source_ds_str = df_master["source_datasets"].fillna("").astype(str)
    feats["source_datasets"] = source_ds_str
    feats["source_datasets_count"] = source_ds_str.apply(lambda x: len(x.split(";")) if x else 0)
    
    # 4. Data Quality & Completeness Flags
    feats["missing_work_category_flag"] = df_master["work_category"].isna().astype(int)
    feats["missing_work_description_flag"] = df_master["work_description"].isna().astype(int)
    
    # Count of missing lifecycle dates (out of recommended, sanction, completion)
    dates_null_count = (
        df_master["recommended_date"].isna().astype(int) +
        df_master["sanction_date"].isna().astype(int) +
        df_master["completion_date"].isna().astype(int)
    )
    feats["missing_dates_count"] = dates_null_count
    
    # Count of missing financial amounts (out of recommended, sanction, completion disbursed, expenditure)
    fin_null_count = (
        df_master["recommended_amount"].isna().astype(int) +
        df_master["sanction_amount"].isna().astype(int) +
        df_master["disbursed_at_completion"].isna().astype(int) +
        (df_master["total_expenditure_disbursed"] == 0.0).astype(int)
    )
    feats["missing_financials_count"] = fin_null_count
    
    return feats
