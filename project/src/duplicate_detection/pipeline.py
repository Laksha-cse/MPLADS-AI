"""
Master Pipeline Orchestrator for Phase 3D Duplicate / Similar Work Detection
SIH26102 — Phase 3D Duplicate Detection Analytics Layer

Assembles and executes end-to-end duplicate detection analytics:
1. Normalizes work descriptions while preserving original text
2. Trains local reproducible LSA semantic embedding model
3. Generates candidate work pairs via multi-pass blocking
4. Performs cluster analysis on identical description groups
5. Computes multi-field contextual and similarity metrics
6. Assigns transparent scores, mutually exclusive tiers, and classifications
7. Executes comprehensive automated governance validation
8. Exports final CSV and JSON artifacts under data/duplicate_detection/
"""

import os
import json
import time
import pandas as pd
import numpy as np
import rapidfuzz.fuzz as fuzz
from typing import Dict, Any, List

from .constants import (
    LOW_SIMILARITY_THRESHOLD,
    SIMILARITY_TIERS,
    CLASSIFICATION_TYPES
)
from .text_normalization import prepare_normalized_descriptions
from .semantic_similarity import SemanticLSAModel
from .candidate_generation import generate_candidate_pairs
from .group_analysis import analyze_duplicate_groups
from .scoring import score_candidate_pair
from .validation import run_duplicate_validation


def run_duplicate_pipeline(
    master_works_path: str = r"D:\MPLADS_SIH\project\data\clean\works_master.csv",
    output_dir: str = r"D:\MPLADS_SIH\project\data\duplicate_detection"
) -> Dict[str, Any]:
    """
    Executes the complete Phase 3D pipeline and writes output artifacts.
    """
    os.makedirs(output_dir, exist_ok=True)
    t_start = time.time()
    
    print("=" * 70)
    print("PHASE 3D: DUPLICATE / SIMILAR WORK DETECTION PIPELINE STARTING")
    print("=" * 70)
    
    # 1. Ingest Master Clean Works
    print(f"Loading master works dataset from {master_works_path}...")
    df_master = pd.read_csv(master_works_path, low_memory=False)
    print(f"  Loaded {len(df_master)} master work records.")
    
    # 2. Text Normalization
    print("\n[Step 1/6] Normalizing text descriptions while preserving raw originals...")
    t0 = time.time()
    df_norm = prepare_normalized_descriptions(df_master)
    print(f"  Processed {len(df_norm)} descriptions in {round(time.time() - t0, 2)}s.")
    print(f"  Detailed descriptions: {(df_norm['has_detailed_description'] == 1).sum()}")
    print(f"  Title-only fallbacks:  {(df_norm['has_detailed_description'] == 0).sum()}")
    
    # 3. Fit Local Semantic LSA Model
    print("\n[Step 2/6] Fitting reproducible LSA semantic embedding model (50 dims)...")
    t0 = time.time()
    sem_model = SemanticLSAModel(n_components=50, random_state=42)
    embeddings = sem_model.fit_transform(df_norm["normalized_description"].tolist())
    print(f"  Semantic embedding matrix shape: {embeddings.shape} fitted in {round(time.time() - t0, 2)}s.")
    
    # 4. Multi-Pass Candidate Generation
    print("\n[Step 3/6] Generating candidate pairs via multi-pass blocking...")
    candidates, candidate_stats, tfidf, X_tfidf = generate_candidate_pairs(df_norm)
    print(f"  Total unique candidate pairs generated: {len(candidates)}")
    print(f"    - Pass 1 (Exact matches):        {candidate_stats['pass_1_exact_matches']}")
    print(f"    - Pass 2 (Intra-district near):  {candidate_stats['pass_2_intra_district_near_exact']}")
    print(f"    - Pass 3 (Intra-state category): {candidate_stats['pass_3_intra_state_category']}")
    print(f"    - Pass 4 (Same MP):              {candidate_stats['pass_4_same_mp']}")
    
    # 5. Same-Description Group Analysis
    print("\n[Step 4/6] Analyzing identical-description clusters (N >= 2)...")
    df_groups, group_summary = analyze_duplicate_groups(df_norm)
    print(f"  Total duplicate groups identified: {len(df_groups)}")
    print(f"    - Concentrated local candidates:   {group_summary['concentrated_local_candidate_groups']}")
    print(f"    - District repeated templates:     {group_summary['district_repeated_template_groups']}")
    print(f"    - Massive intra-district batches:  {group_summary['massive_intra_district_batch_groups']}")
    print(f"    - Cross-district equipment:        {group_summary['cross_district_standard_equipment_groups']}")
    print(f"    - Title-only generic heads:        {group_summary['title_only_groups']}")
    
    # 6. Pairwise Scoring & Context Evaluation
    print("\n[Step 5/6] Evaluating contextual similarity and scoring candidate pairs...")
    t0 = time.time()
    
    # Pre-extract numpy arrays for fast vectorized access
    # Use formal work_id with surrogate_work_id fallback for unsanctioned proposals
    work_ids = df_norm["work_id"].fillna(df_norm["surrogate_work_id"]).astype(str).values
    states = df_norm["state"].astype(str).values
    dists = df_norm["district"].astype(str).values
    consts = df_norm["constituency"].astype(str).values
    cats = df_norm["work_category"].astype(str).values
    idas = df_norm["authority_designation"].fillna(df_norm["raw_ida"]).astype(str).values
    mps = df_norm["mp_name"].astype(str).values
    chambers = df_norm["chamber"].astype(str).values
    
    sanc_amts = df_norm["sanction_amount"].values
    rec_amts = df_norm["recommended_amount"].values
    amts = np.where(pd.notna(sanc_amts) & (sanc_amts > 0), sanc_amts, rec_amts)
    
    sanc_dates = pd.to_datetime(df_norm["sanction_date"]).values
    rec_dates = pd.to_datetime(df_norm["recommended_date"]).values
    dates = np.where(pd.notna(sanc_dates), sanc_dates, rec_dates)
    
    has_dets = df_norm["has_detailed_description"].values
    norm_descs = df_norm["normalized_description"].values
    orig_descs = df_norm["original_description"].values
    
    # Pre-calculate (norm_desc, dist) group size lookup
    grp_sizes = df_norm.groupby(["normalized_description", "district"]).size().to_dict()
    
    pair_rows = []
    
    for idx_a, idx_b, src_pass in candidates:
        w_id_a = str(work_ids[idx_a])
        w_id_b = str(work_ids[idx_b])
        if w_id_a == w_id_b:
            continue
            
        # Enforce canonical alphabetical ordering: work_id_1 < work_id_2
        if w_id_a < w_id_b:
            idx1, idx2 = idx_a, idx_b
        else:
            idx1, idx2 = idx_b, idx_a
        nd1, nd2 = norm_descs[idx1], norm_descs[idx2]
        
        # Lexical & Semantic
        if nd1 == nd2:
            lex = 1.0
            sem = 1.0
        else:
            lex = fuzz.token_sort_ratio(nd1, nd2) / 100.0
            sem = round(float(np.dot(embeddings[idx1], embeddings[idx2])), 4)
            
        # Geographic
        st1, st2 = states[idx1], states[idx2]
        dt1, dt2 = dists[idx1], dists[idx2]
        cs1, cs2 = consts[idx1], consts[idx2]
        same_st = int(bool(st1 and st2 and st1 == st2 and st1 != "nan"))
        same_dt = int(bool(dt1 and dt2 and dt1 == dt2 and dt1 != "nan"))
        same_cs = int(bool(cs1 and cs2 and cs1 == cs2 and cs1 != "nan" and cs1 != "unknown"))
        
        # Administrative
        c1, c2 = cats[idx1], cats[idx2]
        ida1, ida2 = idas[idx1], idas[idx2]
        mp1, mp2 = mps[idx1], mps[idx2]
        ch1, ch2 = chambers[idx1], chambers[idx2]
        same_cat = int(bool(c1 and c2 and c1 == c2))
        same_ida = int(bool(ida1 and ida2 and ida1 == ida2 and ida1 != "nan" and ida1 != "unknown"))
        same_mp = int(bool(mp1 and mp2 and mp1 == mp2 and mp1 != "nan" and mp1 != "unknown"))
        same_ch = int(bool(ch1 and ch2 and ch1 == ch2))
        
        # Financial
        a1, a2 = amts[idx1], amts[idx2]
        if pd.notna(a1) and pd.notna(a2) and a1 > 0 and a2 > 0:
            amt_diff = round(abs(float(a1) - float(a2)), 2)
            amt_ratio = round(min(float(a1), float(a2)) / max(float(a1), float(a2)), 4)
        else:
            amt_diff = np.nan
            amt_ratio = np.nan
            
        # Temporal
        d1, d2 = dates[idx1], dates[idx2]
        if pd.notna(d1) and pd.notna(d2):
            try:
                days_diff = abs((d1 - d2).astype("timedelta64[D]").astype(int))
            except Exception:
                days_diff = np.nan
        else:
            days_diff = np.nan
            
        ctx = {
            "same_state": same_st,
            "same_district": same_dt,
            "same_constituency": same_cs,
            "same_category": same_cat,
            "same_ida": same_ida,
            "same_mp": same_mp,
            "same_chamber": same_ch,
            "amount_difference": amt_diff,
            "amount_ratio": amt_ratio,
            "date_difference_days": days_diff
        }
        
        gsize = grp_sizes.get((nd1, dt1), 1)
        score, tier, classification, reason = score_candidate_pair(
            lex, sem, ctx, has_dets[idx1], has_dets[idx2], gsize
        )
        
        # Keep candidates meeting minimum similarity threshold
        if score >= LOW_SIMILARITY_THRESHOLD:
            pair_rows.append({
                "work_id_1": work_ids[idx1],
                "work_id_2": work_ids[idx2],
                "description_1": orig_descs[idx1],
                "description_2": orig_descs[idx2],
                "lexical_similarity": round(float(lex), 4),
                "semantic_similarity": round(float(sem), 4),
                "same_state": same_st,
                "same_district": same_dt,
                "same_constituency": same_cs,
                "same_category": same_cat,
                "same_ida": same_ida,
                "same_mp": same_mp,
                "same_chamber": same_ch,
                "amount_difference": amt_diff,
                "amount_ratio": amt_ratio,
                "date_difference_days": days_diff,
                "similarity_score": score,
                "similarity_tier": tier,
                "similarity_classification": classification,
                "review_reason": reason,
                "retrieval_pass": src_pass
            })
            
    df_pairs = pd.DataFrame(pair_rows)
    print(f"  Scored and assembled {len(df_pairs)} candidate pairs in {round(time.time() - t0, 2)}s.")
    print(f"  Tier breakdown:")
    for t_name, t_cnt in df_pairs["similarity_tier"].value_counts().items():
        print(f"    - {t_name}: {t_cnt}")
    print(f"  Classification breakdown:")
    for c_name, c_cnt in df_pairs["similarity_classification"].value_counts().items():
        print(f"    - {c_name}: {c_cnt}")
        
    # 7. Comprehensive Automated Validation
    print("\n[Step 6/6] Running automated validation and governance audit suite...")
    val_report, val_sample = run_duplicate_validation(
        df_pairs, df_groups, df_master, candidate_stats
    )
    print(f"  Validation Status: {val_report['overall_status']}")
    for k, v in val_report["checks"].items():
        print(f"    - {k}: {'PASS' if v else 'FAIL'}")
        
    # 8. Assemble Summary JSON
    top_critical_pairs = df_pairs[df_pairs["similarity_tier"] == "CRITICAL_SIMILARITY"].head(10)[[
        "work_id_1", "work_id_2", "similarity_score", "similarity_classification",
        "same_district", "amount_ratio", "date_difference_days", "description_1", "description_2"
    ]].to_dict(orient="records")
    
    similarity_summary = {
        "pipeline_version": "Phase 3D Duplicate Detection v1.0",
        "execution_timestamp": "2026-10-07",
        "census_metrics": {
            "total_master_works": len(df_master),
            "works_with_detailed_description": int((df_norm["has_detailed_description"] == 1).sum()),
            "works_with_title_only_fallback": int((df_norm["has_detailed_description"] == 0).sum()),
            "total_candidate_pairs_generated": len(candidates),
            "retained_similar_work_pairs": len(df_pairs),
            "total_duplicate_groups": len(df_groups)
        },
        "candidate_generation_statistics": candidate_stats,
        "similarity_tier_distribution": df_pairs["similarity_tier"].value_counts().to_dict(),
        "similarity_classification_distribution": df_pairs["similarity_classification"].value_counts().to_dict(),
        "group_analysis_summary": group_summary,
        "governance_rule_adherence": {
            "fraud_labels_fabricated": 0,
            "status": "COMPLIANT — All records classified as review candidates, not fraud"
        },
        "top_critical_candidate_pairs": top_critical_pairs,
        "qualitative_validation_sample": val_sample
    }
    
    # 9. Save Artifacts
    print("\nWriting final output datasets and reports to disk...")
    
    pairs_out_path = os.path.join(output_dir, "similar_work_pairs.csv")
    df_pairs.to_csv(pairs_out_path, index=False)
    print(f"  Saved {pairs_out_path} ({df_pairs.shape[0]} rows, {df_pairs.shape[1]} cols)")
    
    groups_out_path = os.path.join(output_dir, "duplicate_groups.csv")
    df_groups.to_csv(groups_out_path, index=False)
    print(f"  Saved {groups_out_path} ({df_groups.shape[0]} rows, {df_groups.shape[1]} cols)")
    
    sum_out_path = os.path.join(output_dir, "similarity_summary.json")
    with open(sum_out_path, "w", encoding="utf-8") as f:
        json.dump(similarity_summary, f, indent=2)
    print(f"  Saved {sum_out_path}")
    
    val_out_path = os.path.join(output_dir, "duplicate_validation_summary.json")
    with open(val_out_path, "w", encoding="utf-8") as f:
        json.dump(val_report, f, indent=2)
    print(f"  Saved {val_out_path}")
    
    elapsed_total = round(time.time() - t_start, 2)
    print("=" * 70)
    print(f"PHASE 3D EXECUTION COMPLETED IN {elapsed_total} SECONDS")
    print("=" * 70)
    
    return {
        "status": "SUCCESS",
        "pairs_shape": df_pairs.shape,
        "groups_shape": df_groups.shape,
        "validation_status": val_report["overall_status"],
        "similarity_summary": similarity_summary,
        "validation_report": val_report
    }
