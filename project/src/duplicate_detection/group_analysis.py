"""
Same-Description Group Analysis Module
SIH26102 — Phase 3D Duplicate Detection Analytics Layer

Identifies and analyzes all clusters of works sharing identical normalized descriptions (N >= 2):
- Computes group size, geographic dispersion (states, districts), category count
- Evaluates financial amount spread (min, max, range)
- Evaluates temporal span (first date, last date)
- Assigns group review indicators distinguishing generic templates from concentrated candidates
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple


def analyze_duplicate_groups(
    df_norm: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Groups works by normalized description and computes cluster-level statistics.
    
    Returns:
        df_groups: DataFrame of duplicate groups (one row per identical description with N >= 2)
        summary: Group analysis census dictionary
    """
    valid_mask = df_norm["normalized_description"].str.len() >= 4
    groups = []
    
    for desc, grp in df_norm[valid_mask].groupby("normalized_description"):
        n = len(grp)
        if n < 2:
            continue
            
        n_states = grp["state"].nunique()
        n_districts = grp["district"].nunique()
        n_categories = grp["work_category"].nunique()
        is_detailed = int(grp["has_detailed_description"].max())
        
        # Financial amounts
        amts = grp["sanction_amount"].dropna()
        if len(amts) == 0:
            amts = grp["recommended_amount"].dropna()
            
        amt_min = round(float(amts.min()), 2) if len(amts) > 0 else np.nan
        amt_max = round(float(amts.max()), 2) if len(amts) > 0 else np.nan
        amt_range = round(amt_max - amt_min, 2) if (pd.notna(amt_min) and pd.notna(amt_max)) else np.nan
        
        # Temporal dates
        dates = grp["sanction_date"].dropna()
        if len(dates) == 0:
            dates = grp["recommended_date"].dropna()
            
        first_d = str(dates.min()) if len(dates) > 0 else "UNKNOWN"
        last_d = str(dates.max()) if len(dates) > 0 else "UNKNOWN"
        
        # Group Review Indicator Assignment
        if is_detailed == 0:
            review_ind = "TITLE_ONLY_GENERIC_BUDGET_HEAD"
        elif n <= 5 and n_districts == 1:
            review_ind = "CONCENTRATED_LOCAL_CANDIDATE"
        elif n <= 20 and n_districts <= 2:
            review_ind = "DISTRICT_REPEATED_TEMPLATE"
        elif n > 20 and n_districts == 1:
            review_ind = "MASSIVE_INTRA_DISTRICT_EQUIPMENT_BATCH"
        else:
            review_ind = "CROSS_DISTRICT_STANDARD_EQUIPMENT"
            
        groups.append({
            "normalized_description": desc,
            "group_size": n,
            "states_count": n_states,
            "districts_count": n_districts,
            "categories_count": n_categories,
            "amount_min": amt_min,
            "amount_max": amt_max,
            "amount_range": amt_range,
            "first_date": first_d,
            "last_date": last_d,
            "has_detailed_description": is_detailed,
            "group_review_indicator": review_ind
        })
        
    df_groups = pd.DataFrame(groups).sort_values("group_size", ascending=False).reset_index(drop=True)
    
    summary = {
        "total_duplicate_groups": len(df_groups),
        "detailed_description_groups": int((df_groups["has_detailed_description"] == 1).sum()),
        "title_only_groups": int((df_groups["has_detailed_description"] == 0).sum()),
        "concentrated_local_candidate_groups": int((df_groups["group_review_indicator"] == "CONCENTRATED_LOCAL_CANDIDATE").sum()),
        "district_repeated_template_groups": int((df_groups["group_review_indicator"] == "DISTRICT_REPEATED_TEMPLATE").sum()),
        "massive_intra_district_batch_groups": int((df_groups["group_review_indicator"] == "MASSIVE_INTRA_DISTRICT_EQUIPMENT_BATCH").sum()),
        "cross_district_standard_equipment_groups": int((df_groups["group_review_indicator"] == "CROSS_DISTRICT_STANDARD_EQUIPMENT").sum()),
        "largest_group_size": int(df_groups["group_size"].max()) if len(df_groups) > 0 else 0
    }
    
    return df_groups, summary
