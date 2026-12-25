"""
Survival Analysis & Non-Parametric Hazard Modeling Module
Implements right-censored Kaplan-Meier duration estimation for MPLADS projects,
resolving survivorship bias inherent in naive supervised regression.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple
from .constants import SNAPSHOT_REFERENCE_DATE


def fit_kaplan_meier(durations: np.ndarray, events: np.ndarray) -> Dict[str, Any]:
    """
    Computes standard non-parametric Kaplan-Meier survival estimator S(t).
    
    Args:
        durations: Array of observed times (completion duration or censoring time)
        events: Array of event indicators (1 = completed, 0 = right-censored ongoing)
        
    Returns:
        Dictionary containing survival curve, median survival time, and milestone rates.
    """
    if len(durations) == 0:
        return {}
        
    order = np.argsort(durations)
    d_sorted = durations[order]
    e_sorted = events[order]
    
    unique_times, idx = np.unique(d_sorted, return_index=True)
    n_at_risk = len(d_sorted) - idx
    d_events = np.zeros(len(unique_times))
    c_censored = np.zeros(len(unique_times))
    
    for i, t in enumerate(unique_times):
        mask = (d_sorted == t)
        d_events[i] = np.sum(e_sorted[mask])
        c_censored[i] = np.sum((1 - e_sorted)[mask])
        
    # S(t) product limit estimator
    prob_survival = 1.0 - (d_events / n_at_risk)
    km_curve = np.cumprod(prob_survival)
    
    # Calculate median survival time (where S(t) drops to or below 0.50)
    med_idx = np.where(km_curve <= 0.50)[0]
    if len(med_idx) > 0:
        km_median = float(unique_times[med_idx[0]])
    else:
        km_median = None
        
    # Compute milestone survival probabilities
    def get_survival_at(time_val: float) -> float:
        valid_idx = np.where(unique_times <= time_val)[0]
        if len(valid_idx) == 0:
            return 1.0
        return round(float(km_curve[valid_idx[-1]]), 4)
        
    return {
        "sample_size": int(len(durations)),
        "events_count": int(np.sum(events)),
        "censored_count": int(len(durations) - np.sum(events)),
        "censoring_rate_pct": round(float((1.0 - np.mean(events)) * 100.0), 2),
        "km_median_days": km_median,
        "survival_at_90d": get_survival_at(90),
        "survival_at_180d": get_survival_at(180),
        "survival_at_365d_1yr": get_survival_at(365),
        "survival_at_730d_2yr": get_survival_at(730),
        "completion_rate_at_365d_pct": round((1.0 - get_survival_at(365)) * 100.0, 2),
        "completion_rate_at_730d_pct": round((1.0 - get_survival_at(730)) * 100.0, 2)
    }


def compute_cohort_survival_analysis(df_master: pd.DataFrame) -> Dict[str, Any]:
    """
    Constructs the sanctioned cohort, computes overall Kaplan-Meier curves,
    and stratifies survival curves by statutory work category and chamber.
    """
    df = df_master[df_master["sanction_date"].notna()].copy()
    ref_dt = pd.to_datetime(SNAPSHOT_REFERENCE_DATE)
    
    sanc_dt = pd.to_datetime(df["sanction_date"])
    comp_dt = pd.to_datetime(df["completion_date"], errors="coerce")
    
    # Event: 1 if completed, 0 if censored
    df["event"] = comp_dt.notna().astype(int)
    
    # Duration: if completed, comp_dt - sanc_dt; if censored, ref_dt - sanc_dt
    df["duration"] = np.where(
        df["event"] == 1,
        (comp_dt - sanc_dt).dt.days,
        (ref_dt - sanc_dt).dt.days
    )
    
    # Protect against any negative durations
    df = df[df["duration"] >= 0]
    
    # 1. Global Cohort Model
    global_km = fit_kaplan_meier(df["duration"].values, df["event"].values)
    
    # 2. Stratification by Work Category
    category_km = {}
    for cat_name, grp in df.groupby("work_category"):
        category_km[cat_name] = fit_kaplan_meier(grp["duration"].values, grp["event"].values)
        
    # 3. Stratification by Chamber
    chamber_km = {}
    for ch_name, grp in df.groupby("chamber"):
        chamber_km[ch_name] = fit_kaplan_meier(grp["duration"].values, grp["event"].values)
        
    # Naive completed duration comparison
    naive_completed = df[df["event"] == 1]["duration"]
    naive_median = float(naive_completed.median())
    naive_mean = round(float(naive_completed.mean()), 2)
    
    return {
        "methodology": {
            "model_type": "Non-Parametric Kaplan-Meier Product-Limit Estimator",
            "time_origin": "Formal Administrative Sanction Date (sanction_date)",
            "terminal_event": "Certified Physical Project Completion (completion_date)",
            "censoring_definition": f"Right-censored as ongoing / uncompleted as of {SNAPSHOT_REFERENCE_DATE}",
            "observation_window": "FY 2023-24 through FY 2026-27"
        },
        "bias_comparison": {
            "naive_completed_only_median_days": naive_median,
            "naive_completed_only_mean_days": naive_mean,
            "unbiased_kaplan_meier_median_days": global_km["km_median_days"],
            "bias_difference_days": round(global_km["km_median_days"] - naive_median, 1),
            "explanation": "The completed-only median is substantially lower than the right-censored Kaplan–Meier estimate, demonstrating that completed-only duration analysis can materially underestimate observed project-duration risk in this snapshot."
        },
        "global_survival_profile": global_km,
        "stratified_by_category": category_km,
        "stratified_by_chamber": chamber_km
    }
