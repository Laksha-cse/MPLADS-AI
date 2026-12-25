"""
Delay Outlier & Administrative Triage Tier Assignment Module
Categorizes project delay profiles into clearly defined operational review tiers
without fabricating fraud allegations or legal guilt.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any


def assign_composite_delay_tiers(
    df_combined: pd.DataFrame
) -> pd.Series:
    """
    Computes unified administrative delay review priority tier for each project.
    
    Triage Tiers:
      - CRITICAL_DELAY_REVIEW : Multi-year stagnation (>2yr), sanction lag >1yr, or severe progress mismatch
      - HIGH_DELAY_REVIEW     : Extreme peer duration outlier (>p95), sanction lag >180d, or active age >p90
      - MEDIUM_DELAY_REVIEW   : Exceeds 75d statutory benchmark or active age >p75
      - STANDARD_PROGRESS     : Normal progression within statistical peer distribution
    """
    triage_priorities = []
    
    for idx, row in df_combined.iterrows():
        rec_sanc_tier = row.get("rec_sanc_delay_tier", "NORMAL")
        sanc_comp_tier = row.get("sanc_comp_duration_tier", "NORMAL")
        active_tier = row.get("active_stagnation_tier", "ACTIVE_NORMAL")
        mismatch_flag = row.get("expenditure_to_progress_mismatch_flag", 0)
        
        # Critical priority condition
        if (
            rec_sanc_tier == "EXTREME" or 
            active_tier == "EXTREME_PROLONGED_ACTIVE" or 
            sanc_comp_tier == "EXTREME" or 
            mismatch_flag == 1
        ):
            priority = "CRITICAL_DELAY_REVIEW"
        # High priority condition
        elif (
            rec_sanc_tier == "VERY_LONG" or 
            active_tier == "VERY_PROLONGED_ACTIVE" or 
            sanc_comp_tier == "VERY_LONG" or
            row.get("sanction_exceeds_180d_flag") == 1
        ):
            priority = "HIGH_DELAY_REVIEW"
        # Medium priority condition
        elif (
            rec_sanc_tier == "LONG" or 
            active_tier == "PROLONGED_ACTIVE" or 
            sanc_comp_tier == "LONG" or
            row.get("sanction_exceeds_75d_flag") == 1
        ):
            priority = "MEDIUM_DELAY_REVIEW"
        else:
            priority = "STANDARD_PROGRESS"
            
        triage_priorities.append(priority)
        
    return pd.Series(triage_priorities, index=df_combined.index, name="delay_triage_priority")
