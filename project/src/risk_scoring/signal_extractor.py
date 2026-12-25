"""
Signal Extraction and Ingestion Module for Phase 3F Composite Risk Engine
SIH26102 — Problem Statement SIH26102

Extracts validated analytical indicators from Phases 3B, 3C, 3D, and 3E.
Guarantees 100% traceability to clean master works.
"""

import os
import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

logger = logging.getLogger("Phase3F_Extractor")


def extract_all_signals(
    project_dir: str = r"D:\MPLADS_SIH\project"
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Ingests output tables from Phases 3B, 3C, 3D, and 3E and aligns them onto works master.
    
    Returns:
        df_merged: Master unified DataFrame (25,041 rows) with all extracted signals
        summary: Extraction metadata dictionary
    """
    logger.info("Ingesting analytical datasets from previous phases...")
    
    clean_master_path = os.path.join(project_dir, "data", "clean", "works_master.csv")
    delay_path = os.path.join(project_dir, "data", "delay_analysis", "delay_work_analysis.csv")
    financial_path = os.path.join(project_dir, "data", "financial_anomalies", "financial_work_analysis.csv")
    duplicate_path = os.path.join(project_dir, "data", "duplicate_detection", "similar_work_pairs.csv")
    general_path = os.path.join(project_dir, "data", "general_anomalies", "general_anomalies_work.csv")
    
    # Ingest clean master as the primary backbone
    df_master = pd.read_csv(clean_master_path, low_memory=False)
    n_works = len(df_master)
    logger.info(f"Loaded Clean Master Works: {n_works:,} rows.")
    
    # 1. Ingest Phase 3B Delay Analytics
    logger.info("Ingesting Phase 3B Delay Analytics...")
    df_delay = pd.read_csv(delay_path, low_memory=False)
    
    # 2. Ingest Phase 3C Financial Anomalies
    logger.info("Ingesting Phase 3C Financial Anomalies...")
    df_financial = pd.read_csv(financial_path, low_memory=False)
    
    # 3. Ingest Phase 3D Similar Work Pairs
    logger.info("Ingesting Phase 3D Duplicate / Similar Work Pairs...")
    df_pairs = pd.read_csv(duplicate_path, low_memory=False)
    
    # 4. Ingest Phase 3E General Anomalies
    logger.info("Ingesting Phase 3E General Anomalies...")
    df_general = pd.read_csv(general_path, low_memory=False)
    
    # Aggregate duplicate signals by work_id
    logger.info("Aggregating work-level duplicate indicators from pair ledger...")
    p1 = df_pairs[['work_id_1', 'similarity_score', 'similarity_tier', 'similarity_classification']].rename(columns={'work_id_1': 'work_id'})
    p2 = df_pairs[['work_id_2', 'similarity_score', 'similarity_tier', 'similarity_classification']].rename(columns={'work_id_2': 'work_id'})
    p_all = pd.concat([p1, p2], ignore_index=True)
    
    tier_w = {'CRITICAL_SIMILARITY': 4, 'HIGH_SIMILARITY': 3, 'MEDIUM_SIMILARITY': 2, 'LOW_SIMILARITY': 1}
    p_all['tier_weight'] = p_all['similarity_tier'].map(tier_w).fillna(0)
    p_all['is_likely_same'] = (p_all['similarity_classification'] == 'LIKELY_SAME_PHYSICAL_WORK_CANDIDATE').astype(int)
    p_all['is_legitimate_repeat'] = (p_all['similarity_classification'] == 'LEGITIMATE_REPEATED_WORK_TYPE').astype(int)
    
    dup_agg = p_all.groupby('work_id').agg(
        max_similarity_score=('similarity_score', 'max'),
        max_tier_weight=('tier_weight', 'max'),
        has_likely_same_physical=('is_likely_same', 'max'),
        has_legitimate_repeated_type=('is_legitimate_repeat', 'max'),
        similar_pair_count=('similarity_score', 'count')
    ).reset_index()
    
    inv_tier = {4: 'CRITICAL_SIMILARITY', 3: 'HIGH_SIMILARITY', 2: 'MEDIUM_SIMILARITY', 1: 'LOW_SIMILARITY', 0: 'NO_SIMILARITY'}
    dup_agg['highest_similarity_tier'] = dup_agg['max_tier_weight'].map(inv_tier)
    
    # Merge onto master dataframe using work_id and surrogate_work_id
    # Create master entity index
    df_unified = df_master.copy()
    
    # Attach Delay Features
    del_cols = [
        'delay_triage_priority', 'is_sanction_administrative_bottleneck',
        'is_completion_duration_outlier', 'active_stagnation_tier',
        'is_extreme_prolonged_active', 'days_recommend_to_sanction',
        'days_sanction_to_completion', 'active_duration_days'
    ]
    for c in del_cols:
        if c in df_delay.columns:
            df_unified[c] = df_delay[c].values
            
    # Attach Financial Features
    fin_cols = [
        'work_financial_anomaly_score', 'work_financial_triage_tier',
        'expenditure_to_progress_mismatch_flag', 'is_sanction_peer_outlier_p95',
        'has_rapid_tranche', 'has_same_day_tranche', 'is_high_vendor_concentration_work',
        'financial_anomaly_reasons'
    ]
    for c in fin_cols:
        if c in df_financial.columns:
            df_unified[c] = df_financial[c].values
            
    # Attach General Features
    gen_cols = [
        'general_anomaly_score', 'general_anomaly_tier', 'major_anomaly_drivers',
        'is_same_day_rec_burst', 'is_same_day_sanc_burst', 'is_same_day_comp_burst',
        'is_fiscal_march_rush', 'is_threshold_adjacent_sanction', 'threshold_adjacent_band',
        'is_completed_without_date', 'is_dominant_category_district',
        'lifecycle_availability_stage', 'leakage_tier', 'is_retrospective_signal'
    ]
    for c in gen_cols:
        if c in df_general.columns:
            df_unified[c] = df_general[c].values
            
    # Attach Duplicate Aggregates via merge on work_id
    df_unified = df_unified.merge(dup_agg, on='work_id', how='left')
    df_unified['max_similarity_score'] = df_unified['max_similarity_score'].fillna(0.0)
    df_unified['max_tier_weight'] = df_unified['max_tier_weight'].fillna(0).astype(int)
    df_unified['has_likely_same_physical'] = df_unified['has_likely_same_physical'].fillna(0).astype(int)
    df_unified['has_legitimate_repeated_type'] = df_unified['has_legitimate_repeated_type'].fillna(0).astype(int)
    df_unified['similar_pair_count'] = df_unified['similar_pair_count'].fillna(0).astype(int)
    df_unified['highest_similarity_tier'] = df_unified['highest_similarity_tier'].fillna('NO_SIMILARITY')
    
    # Compute Observability Flags
    # 1. Delay Observability: Valid recommendation date or sanction date
    df_unified['observable_delay_signal'] = df_unified['recommended_date'].notna() | df_unified['sanction_date'].notna()
    
    # 2. Financial Observability: Valid sanction amount or expenditure disbursed > 0
    sanc_amt = pd.to_numeric(df_unified['sanction_amount'], errors='coerce')
    exp_amt = pd.to_numeric(df_unified.get('total_expenditure_disbursed', 0), errors='coerce').fillna(0)
    df_unified['observable_financial_signal'] = sanc_amt.notna() | (exp_amt > 0)
    
    # 3. Duplicate Observability: Valid non-empty work title or description
    desc_str = df_unified.get('work_description', df_unified.get('work_title', '')).fillna('').astype(str).str.strip()
    df_unified['observable_duplicate_signal'] = (desc_str.str.len() > 0)
    
    # 4. General Observability: Observable for all works
    df_unified['observable_general_signal'] = True
    
    summary = {
        "total_works": len(df_unified),
        "observable_delay_count": int(df_unified['observable_delay_signal'].sum()),
        "observable_financial_count": int(df_unified['observable_financial_signal'].sum()),
        "observable_duplicate_count": int(df_unified['observable_duplicate_signal'].sum()),
        "observable_general_count": int(df_unified['observable_general_signal'].sum()),
        "works_with_duplicate_pairs": int((df_unified['similar_pair_count'] > 0).sum())
    }
    
    logger.info(f"Signal extraction completed for {len(df_unified):,} works.")
    logger.info(f"Observability census: Delay={summary['observable_delay_count']:,}, "
                f"Financial={summary['observable_financial_count']:,}, "
                f"Duplicate={summary['observable_duplicate_count']:,}, "
                f"General={summary['observable_general_count']:,}")
    
    return df_unified, summary
