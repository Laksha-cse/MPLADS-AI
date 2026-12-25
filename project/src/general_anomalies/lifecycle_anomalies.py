"""
Lifecycle Consistency and Cohort Anomaly Module
SIH26102 — Phase 3E General Anomaly Detection Analytics Layer

Identifies logical lifecycle inconsistencies and tracks cohort boundaries:
- Completed status records missing completion dates (799 works)
- Unlinked isolated proposals and cohort gaps
- Chronological sequence validation guardrails
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple


def detect_lifecycle_anomalies(
    df_works: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Computes lifecycle consistency indicators and isolated cohort flags.
    
    Returns:
        df_lifecycle: DataFrame containing lifecycle anomaly indicators
        summary: Statistical summary dictionary of lifecycle findings
    """
    df = df_works.copy()
    
    comp_d = pd.to_datetime(df["completion_date"], errors="coerce")
    sanc_d = pd.to_datetime(df["sanction_date"], errors="coerce")
    rec_d = pd.to_datetime(df["recommended_date"], errors="coerce")
    
    status_str = df["current_work_status"].fillna("").astype(str).str.lower()
    is_comp_flag = pd.to_numeric(df.get("is_completed", 0), errors="coerce").fillna(0).astype(int)
    has_comp_status = (status_str.str.contains("complete") | (is_comp_flag == 1))
    
    # 1. Completed Status Without Completion Date
    is_comp_no_date = (has_comp_status & comp_d.isna()).astype(int)
    
    # 2. Chronological Sequence Violations (Guardrail Check)
    sanc_before_rec = (sanc_d.notna() & rec_d.notna() & (sanc_d < rec_d)).astype(int)
    comp_before_sanc = (comp_d.notna() & sanc_d.notna() & (comp_d < sanc_d)).astype(int)
    is_illogical_dates = (sanc_before_rec | comp_before_sanc).astype(int)
    
    # 3. Unlinked Cohort Classifications (Cohort Boundaries, not Fraud)
    # Proposals that never advanced to sanction
    is_isolated_proposal = (
        (df["is_recommended"] == 1) &
        (df["is_sanctioned"] == 0) &
        (df["is_completed"] == 0)
    ).astype(int)
    
    # Completed works with no sanction record in current snapshot
    is_isolated_completion = (
        (df["is_completed"] == 1) &
        (df["is_sanctioned"] == 0)
    ).astype(int)
    
    df_lifecycle = pd.DataFrame({
        "is_completed_without_date": is_comp_no_date,
        "is_illogical_date_sequence": is_illogical_dates,
        "is_unlinked_isolated_proposal": is_isolated_proposal,
        "is_unlinked_isolated_completion": is_isolated_completion
    }, index=df.index)
    
    summary = {
        "works_completed_without_date": int(is_comp_no_date.sum()),
        "illogical_date_sequence_count": int(is_illogical_dates.sum()),
        "isolated_proposals_count": int(is_isolated_proposal.sum()),
        "isolated_completions_count": int(is_isolated_completion.sum())
    }
    
    return df_lifecycle, summary
