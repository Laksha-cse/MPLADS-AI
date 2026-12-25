"""
Signal Normalization Module for Phase 3F Composite Risk Engine
SIH26102 — Problem Statement SIH26102

Normalizes heterogeneous analytical signals from Phases 3B, 3C, 3D, and 3E
onto a standardized, comparable [0.0, 100.0] scale.
Preserves missing-data semantics (unobservable signals remain NaN).
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

logger = logging.getLogger("Phase3F_Normalization")


def normalize_all_signals(
    df: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Computes normalized 0-100 scores for the 4 independent signal families.
    
    Returns:
        df_norm: DataFrame with normalized score columns
        summary: Normalization statistics dictionary
    """
    logger.info("Normalizing independent evidence families onto common [0, 100] scale...")
    
    # 1. Normalization: Delay / Stagnation Evidence (Phase 3B)
    obs_del = df['observable_delay_signal'].astype(bool)
    norm_delay = pd.Series(np.nan, index=df.index, name="normalized_delay_score")
    
    delay_tier_base = {
        'CRITICAL_DELAY_REVIEW': 75.0,
        'HIGH_DELAY_REVIEW': 55.0,
        'MEDIUM_DELAY_REVIEW': 30.0,
        'STANDARD_PROGRESS': 0.0
    }
    raw_del_tier = df.get('delay_triage_priority', pd.Series('STANDARD_PROGRESS', index=df.index)).fillna('STANDARD_PROGRESS')
    del_base = raw_del_tier.map(delay_tier_base).fillna(0.0)
    
    bottleneck = (df.get('is_sanction_administrative_bottleneck', 0).fillna(0) == 1.0)
    comp_outlier = (df.get('is_completion_duration_outlier', 0).fillna(0) == 1.0)
    
    del_score = del_base + np.where(bottleneck, 15.0, 0.0) + np.where(comp_outlier, 10.0, 0.0)
    norm_delay[obs_del] = np.minimum(100.0, np.round(del_score[obs_del], 2))
    
    # 2. Normalization: Financial / Transaction Evidence (Phase 3C)
    obs_fin = df['observable_financial_signal'].astype(bool)
    norm_financial = pd.Series(np.nan, index=df.index, name="normalized_financial_score")
    
    raw_fin_score = pd.to_numeric(df.get('work_financial_anomaly_score', 0), errors='coerce').fillna(0.0)
    # Scale from Phase 3C max 70.0 to 100.0
    fin_scaled = raw_fin_score * (100.0 / 70.0)
    
    mismatch = (df.get('expenditure_to_progress_mismatch_flag', 0).fillna(0) == 1.0)
    peer_amt_outlier = (df.get('is_sanction_peer_outlier_p95', 0).fillna(0) == 1.0)
    rapid_tx = (df.get('has_rapid_tranche', 0).fillna(0) == 1.0)
    
    fin_score = fin_scaled + np.where(mismatch, 20.0, 0.0) + np.where(peer_amt_outlier, 10.0, 0.0) + np.where(rapid_tx, 5.0, 0.0)
    norm_financial[obs_fin] = np.minimum(100.0, np.round(fin_score[obs_fin], 2))
    
    # 3. Normalization: Duplicate / Similar Work Evidence (Phase 3D)
    obs_dup = df['observable_duplicate_signal'].astype(bool)
    norm_duplicate = pd.Series(np.nan, index=df.index, name="normalized_duplicate_score")
    
    sim_tier_w = df.get('max_tier_weight', pd.Series(0, index=df.index)).fillna(0).astype(int)
    is_likely_same = (df.get('has_likely_same_physical', 0).fillna(0) == 1)
    is_legit_repeat = (df.get('has_legitimate_repeated_type', 0).fillna(0) == 1)
    
    # Tiered logic respecting governance:
    # High score reserved strictly for LIKELY_SAME_PHYSICAL_WORK_CANDIDATE
    dup_score = np.where(is_likely_same & (sim_tier_w == 4), 85.0,
                np.where(is_likely_same & (sim_tier_w == 3), 60.0,
                np.where(is_likely_same, 40.0,
                np.where(sim_tier_w == 4, 30.0,
                np.where(sim_tier_w == 3, 20.0,
                np.where(sim_tier_w == 2, np.where(is_legit_repeat, 5.0, 10.0), 0.0))))))
                
    norm_duplicate[obs_dup] = np.minimum(100.0, np.round(pd.Series(dup_score, index=df.index)[obs_dup], 2))
    
    # 4. Normalization: General Operational Evidence (Phase 3E)
    obs_gen = df['observable_general_signal'].astype(bool)
    norm_general = pd.Series(np.nan, index=df.index, name="normalized_general_score")
    
    raw_gen_score = pd.to_numeric(df.get('general_anomaly_score', 0), errors='coerce').fillna(0.0)
    norm_general[obs_gen] = np.minimum(100.0, np.round(raw_gen_score[obs_gen], 2))
    
    df_norm = pd.DataFrame({
        "normalized_delay_score": norm_delay,
        "normalized_financial_score": norm_financial,
        "normalized_duplicate_score": norm_duplicate,
        "normalized_general_score": norm_general
    }, index=df.index)
    
    summary = {
        "delay_normalized_mean": round(float(norm_delay.dropna().mean()), 2),
        "financial_normalized_mean": round(float(norm_financial.dropna().mean()), 2),
        "duplicate_normalized_mean": round(float(norm_duplicate.dropna().mean()), 2),
        "general_normalized_mean": round(float(norm_general.dropna().mean()), 2),
        "delay_observed_count": int(obs_del.sum()),
        "financial_observed_count": int(obs_fin.sum()),
        "duplicate_observed_count": int(obs_dup.sum()),
        "general_observed_count": int(obs_gen.sum())
    }
    
    logger.info(f"Normalization complete. Means: Delay={summary['delay_normalized_mean']}, "
                f"Fin={summary['financial_normalized_mean']}, "
                f"Dup={summary['duplicate_normalized_mean']}, "
                f"Gen={summary['general_normalized_mean']}")
    
    return df_norm, summary
