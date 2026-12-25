"""
Candidate Blocking & Retrieval Module
SIH26102 — Phase 3D Duplicate Detection Analytics Layer

Executes multi-pass candidate generation to avoid O(N^2) brute force:
1. Pass 1: Exact Normalized Description Blocking (Detailed works)
2. Pass 2: Intra-District TF-IDF Sparse Cosine Retrieval (>= 0.70)
3. Pass 3: Intra-State Same-Category High-Similarity Blocking (>= 0.75)
4. Pass 4: Same-MP Tenure High-Similarity Blocking (>= 0.75)

Enforces canonical ordering (idx_1 < idx_2) and eliminates reverse duplicates.
"""

import time
import pandas as pd
import numpy as np
from typing import Set, Tuple, List, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer


def generate_candidate_pairs(
    df_norm: pd.DataFrame
) -> Tuple[List[Tuple[int, int, str]], Dict[str, Any], TfidfVectorizer, Any]:
    """
    Generates high-potential candidate duplicate work pairs using multi-pass blocking.
    
    Returns:
        candidate_pairs: List of tuples (idx1, idx2, source_pass) where idx1 < idx2
        stats: Dictionary of candidate generation statistics
        tfidf: Fitted TfidfVectorizer
        X_tfidf: Sparse TF-IDF matrix
    """
    t0 = time.time()
    
    # 1. Fit Global TF-IDF Matrix for Fast Sparse Dot-Product Blocking
    tfidf = TfidfVectorizer(
        min_df=2,
        ngram_range=(1, 2),
        max_features=15000,
        sublinear_tf=True
    )
    texts = df_norm["normalized_description"].tolist()
    X_tfidf = tfidf.fit_transform(texts)
    
    pair_sources: Dict[Tuple[int, int], str] = {}
    
    # Pass 1: Exact Normalized Description Matches
    t_p1 = time.time()
    p1_count = 0
    detailed_mask = df_norm["has_detailed_description"] == 1
    exact_groups = df_norm[detailed_mask & (df_norm["normalized_description"].str.len() >= 8)].groupby("normalized_description")
    
    for desc, grp in exact_groups:
        n = len(grp)
        if n >= 2:
            idxs = grp.index.values
            if n <= 50:
                for i in range(n):
                    for j in range(i + 1, n):
                        pair = (min(idxs[i], idxs[j]), max(idxs[i], idxs[j]))
                        if pair not in pair_sources:
                            pair_sources[pair] = "PASS_1_EXACT_MATCH"
                            p1_count += 1
            else:
                # For massive groups, block within same district or same state
                dists = grp["district"].values
                states = grp["state"].values
                for i in range(n):
                    di, si = dists[i], states[i]
                    for j in range(i + 1, n):
                        if di == dists[j] or si == states[j]:
                            pair = (min(idxs[i], idxs[j]), max(idxs[i], idxs[j]))
                            if pair not in pair_sources:
                                pair_sources[pair] = "PASS_1_EXACT_MATCH_LOCAL"
                                p1_count += 1
                                
    time_p1 = round(time.time() - t_p1, 2)
    
    # Pass 2: Intra-District Lexical Similarity Blocking
    t_p2 = time.time()
    p2_count = 0
    has_det = df_norm["has_detailed_description"].values
    
    for (st, dt), idxs in df_norm.groupby(["state", "district"]).indices.items():
        if len(idxs) < 2:
            continue
        sub_X = X_tfidf[idxs]
        sim = (sub_X * sub_X.T).tocoo()
        mask = (sim.row < sim.col) & (sim.data >= 0.70)
        
        for r, c, d in zip(sim.row[mask], sim.col[mask], sim.data[mask]):
            i, j = idxs[r], idxs[c]
            # If at least one work has detailed description, or high sim on title
            if has_det[i] == 1 or has_det[j] == 1 or d >= 0.90:
                pair = (min(i, j), max(i, j))
                if pair not in pair_sources:
                    pair_sources[pair] = "PASS_2_INTRA_DISTRICT"
                    p2_count += 1
                    
    time_p2 = round(time.time() - t_p2, 2)
    
    # Pass 3: Intra-State + Same Work Category Blocking (Detailed Works)
    t_p3 = time.time()
    p3_count = 0
    detailed_idxs_set = set(df_norm[df_norm["has_detailed_description"] == 1].index)
    
    for (st, cat), idxs in df_norm.groupby(["state", "work_category"]).indices.items():
        # Filter to detailed works
        sub_det_idxs = [idx for idx in idxs if idx in detailed_idxs_set]
        if len(sub_det_idxs) < 2:
            continue
        sub_X = X_tfidf[sub_det_idxs]
        sim = (sub_X * sub_X.T).tocoo()
        mask = (sim.row < sim.col) & (sim.data >= 0.80)
        
        for r, c in zip(sim.row[mask], sim.col[mask]):
            i, j = sub_det_idxs[r], sub_det_idxs[c]
            pair = (min(i, j), max(i, j))
            if pair not in pair_sources:
                pair_sources[pair] = "PASS_3_INTRA_STATE_CAT"
                p3_count += 1
                
    time_p3 = round(time.time() - t_p3, 2)
    
    # Pass 4: Same-MP High-Similarity Blocking
    t_p4 = time.time()
    p4_count = 0
    valid_mp_mask = df_norm["mp_name"].notna() & (df_norm["mp_name"] != "Unknown")
    
    for mp, idxs in df_norm[valid_mp_mask].groupby("mp_name").indices.items():
        sub_det_idxs = [idx for idx in idxs if idx in detailed_idxs_set]
        if len(sub_det_idxs) < 2:
            continue
        sub_X = X_tfidf[sub_det_idxs]
        sim = (sub_X * sub_X.T).tocoo()
        mask = (sim.row < sim.col) & (sim.data >= 0.75)
        
        for r, c in zip(sim.row[mask], sim.col[mask]):
            i, j = sub_det_idxs[r], sub_det_idxs[c]
            pair = (min(i, j), max(i, j))
            if pair not in pair_sources:
                pair_sources[pair] = "PASS_4_SAME_MP"
                p4_count += 1
                
    time_p4 = round(time.time() - t_p4, 2)
    
    # Assemble candidate pairs
    candidate_list = [(p[0], p[1], src) for p, src in pair_sources.items()]
    total_time = round(time.time() - t0, 2)
    
    stats = {
        "pass_1_exact_matches": p1_count,
        "pass_2_intra_district_near_exact": p2_count,
        "pass_3_intra_state_category": p3_count,
        "pass_4_same_mp": p4_count,
        "total_unique_candidate_pairs": len(candidate_list),
        "execution_time_seconds": {
            "pass_1": time_p1,
            "pass_2": time_p2,
            "pass_3": time_p3,
            "pass_4": time_p4,
            "total": total_time
        }
    }
    
    return candidate_list, stats, tfidf, X_tfidf
