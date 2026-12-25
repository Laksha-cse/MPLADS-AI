"""
Sensitivity Analysis Module for Phase 3F Composite Risk Scoring
SIH26102 — Problem Statement SIH26102

Evaluates robustness and rank stability of the Composite Risk Engine
across alternative weighting schemes without optimizing towards labels.
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

from .constants import (
    HIGH_SIGNAL_DELAY_THRESHOLD,
    HIGH_SIGNAL_FINANCIAL_THRESHOLD,
    HIGH_SIGNAL_DUPLICATE_THRESHOLD,
    HIGH_SIGNAL_GENERAL_THRESHOLD,
    ESCALATION_BONUS_2_FAMILIES,
    ESCALATION_BONUS_3_PLUS_FAMILIES
)

logger = logging.getLogger("Phase3F_Sensitivity")


def run_sensitivity_analysis(
    df_raw: pd.DataFrame,
    df_norm: pd.DataFrame,
    baseline_scores: pd.Series
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Simulates alternative weight regimes and measures rank correlation and top-k overlap.
    
    Returns:
        df_sensitivity: Table comparing weight scenarios
        summary: Summary dictionary
    """
    logger.info("Executing sensitivity analysis across 5 distinct weight regimes...")
    
    s_del = df_norm['normalized_delay_score'].fillna(0.0)
    s_fin = df_norm['normalized_financial_score'].fillna(0.0)
    s_dup = df_norm['normalized_duplicate_score'].fillna(0.0)
    s_gen = df_norm['normalized_general_score'].fillna(0.0)
    
    obs_del = df_raw['observable_delay_signal'].astype(bool)
    obs_fin = df_raw['observable_financial_signal'].astype(bool)
    obs_dup = df_raw['observable_duplicate_signal'].astype(bool)
    obs_gen = df_raw['observable_general_signal'].astype(bool)
    
    # Calculate high family count & escalation
    is_high_del = (obs_del & (s_del >= HIGH_SIGNAL_DELAY_THRESHOLD)).astype(int)
    is_high_fin = (obs_fin & (s_fin >= HIGH_SIGNAL_FINANCIAL_THRESHOLD)).astype(int)
    is_high_dup = (obs_dup & (s_dup >= HIGH_SIGNAL_DUPLICATE_THRESHOLD)).astype(int)
    is_high_gen = (obs_gen & (s_gen >= HIGH_SIGNAL_GENERAL_THRESHOLD)).astype(int)
    high_cnt = is_high_del + is_high_fin + is_high_dup + is_high_gen
    
    esc_bonus = np.where(high_cnt >= 3, ESCALATION_BONUS_3_PLUS_FAMILIES,
                np.where(high_cnt == 2, ESCALATION_BONUS_2_FAMILIES, 0.0))
                
    scenarios = [
        {
            "scenario_name": "BASELINE_WEIGHTS",
            "weights": {"DELAY": 0.25, "FINANCIAL": 0.30, "DUPLICATE": 0.20, "GENERAL": 0.25},
            "description": "Standard baseline: Balanced with slight financial emphasis"
        },
        {
            "scenario_name": "HIGH_FINANCIAL_WEIGHT",
            "weights": {"DELAY": 0.20, "FINANCIAL": 0.40, "DUPLICATE": 0.20, "GENERAL": 0.20},
            "description": "Elevated financial priority: Financial weight increased to 40%"
        },
        {
            "scenario_name": "HIGH_DELAY_WEIGHT",
            "weights": {"DELAY": 0.40, "FINANCIAL": 0.20, "DUPLICATE": 0.20, "GENERAL": 0.20},
            "description": "Stagnation focus: Delay weight increased to 40%"
        },
        {
            "scenario_name": "HIGH_DUPLICATE_GENERAL_WEIGHT",
            "weights": {"DELAY": 0.20, "FINANCIAL": 0.20, "DUPLICATE": 0.30, "GENERAL": 0.30},
            "description": "Integrity focus: Duplicate and General weights increased to 30% each"
        },
        {
            "scenario_name": "EQUAL_WEIGHTS",
            "weights": {"DELAY": 0.25, "FINANCIAL": 0.25, "DUPLICATE": 0.25, "GENERAL": 0.25},
            "description": "Equi-weighted: Exact 25% contribution from all 4 families"
        }
    ]
    
    # Baseline top 500 set
    baseline_top500 = set(baseline_scores.nlargest(500).index)
    
    results = []
    for sc in scenarios:
        w = sc["weights"]
        sum_w = (np.where(obs_del, w["DELAY"], 0.0) +
                 np.where(obs_fin, w["FINANCIAL"], 0.0) +
                 np.where(obs_dup, w["DUPLICATE"], 0.0) +
                 np.where(obs_gen, w["GENERAL"], 0.0))
                 
        weighted_score = (np.where(obs_del, w["DELAY"] * s_del, 0.0) +
                          np.where(obs_fin, w["FINANCIAL"] * s_fin, 0.0) +
                          np.where(obs_dup, w["DUPLICATE"] * s_dup, 0.0) +
                          np.where(obs_gen, w["GENERAL"] * s_gen, 0.0))
                          
        base_comp = np.where(sum_w > 0, weighted_score / sum_w, 0.0)
        sim_scores = pd.Series(np.minimum(100.0, np.round(base_comp + esc_bonus, 2)), index=baseline_scores.index)
        
        # Metrics
        corr = round(float(baseline_scores.corr(sim_scores, method='spearman')), 4)
        sim_top500 = set(sim_scores.nlargest(500).index)
        overlap = len(baseline_top500.intersection(sim_top500))
        overlap_pct = round((overlap / 500.0) * 100.0, 2)
        
        crit_n = int((sim_scores >= 70.0).sum())
        high_n = int(((sim_scores >= 50.0) & (sim_scores < 70.0)).sum())
        med_n = int(((sim_scores >= 25.0) & (sim_scores < 50.0)).sum())
        
        results.append({
            "scenario_name": sc["scenario_name"],
            "description": sc["description"],
            "weight_delay": w["DELAY"],
            "weight_financial": w["FINANCIAL"],
            "weight_duplicate": w["DUPLICATE"],
            "weight_general": w["GENERAL"],
            "spearman_rank_correlation": corr,
            "top500_queue_overlap_count": overlap,
            "top500_queue_overlap_pct": overlap_pct,
            "mean_composite_score": round(float(sim_scores.mean()), 2),
            "critical_review_candidates": crit_n,
            "high_review_candidates": high_n,
            "medium_review_candidates": med_n
        })
        
    df_sensitivity = pd.DataFrame(results)
    summary = {
        "scenarios_evaluated": len(results),
        "min_spearman_correlation": df_sensitivity['spearman_rank_correlation'].min(),
        "min_top500_overlap_pct": df_sensitivity['top500_queue_overlap_pct'].min()
    }
    
    logger.info(f"Sensitivity analysis complete. Min correlation: {summary['min_spearman_correlation']}, "
                f"Min top-500 overlap: {summary['min_top500_overlap_pct']}%")
    
    return df_sensitivity, summary
