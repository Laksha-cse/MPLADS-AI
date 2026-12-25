"""
Transparent Similarity Scoring & Triage Module
SIH26102 — Phase 3D Duplicate Detection Analytics Layer

Computes transparent, defensible similarity scores [0 to 100] representing
strength of evidence that two records describe the same or highly similar work.
Assigns mutually exclusive similarity tiers and qualitative classifications.

GOVERNANCE NOTE:
This score represents analytical similarity for human review. It is NOT a fraud score.
Similarity alone is never proof of fraud, corruption, or illegality.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import (
    CRITICAL_SIMILARITY_THRESHOLD,
    HIGH_SIMILARITY_THRESHOLD,
    MEDIUM_SIMILARITY_THRESHOLD,
    LOW_SIMILARITY_THRESHOLD
)


def score_candidate_pair(
    lexical_sim: float,
    semantic_sim: float,
    ctx: Dict[str, Any],
    has_detailed_1: int,
    has_detailed_2: int,
    desc_group_size_dist: int = 1
) -> Tuple[float, str, str, str]:
    """
    Computes transparent similarity score, review tier, classification, and reason codes.
    
    Returns:
        similarity_score: Float [0.0 to 100.0]
        similarity_tier: CRITICAL, HIGH, MEDIUM, LOW
        classification: LIKELY_SAME_PHYSICAL_WORK_CANDIDATE, LEGITIMATE_REPEATED_WORK_TYPE, etc.
        review_reason: Pipe-delimited string of active indicator codes
    """
    pts = 0.0
    reasons = []
    
    # 1. Lexical Similarity (Up to 40 Points)
    if lexical_sim >= 0.999:
        pts += 40.0
        reasons.append("EXACT_NORMALIZED_DESCRIPTION_MATCH")
    elif lexical_sim >= 0.85:
        pts += 30.0
        reasons.append(f"HIGH_LEXICAL_SIMILARITY_{int(lexical_sim*100)}PCT")
    elif lexical_sim >= 0.70:
        pts += 20.0
        reasons.append(f"MODERATE_LEXICAL_SIMILARITY_{int(lexical_sim*100)}PCT")
    elif lexical_sim >= 0.60:
        pts += 10.0
        reasons.append(f"BASE_LEXICAL_SIMILARITY_{int(lexical_sim*100)}PCT")
        
    # 2. Semantic Similarity (Up to 15 Points)
    if semantic_sim >= 0.85:
        pts += 15.0
        reasons.append("HIGH_SEMANTIC_SIMILARITY_LSA")
    elif semantic_sim >= 0.70:
        pts += 10.0
        reasons.append("MODERATE_SEMANTIC_SIMILARITY_LSA")
    elif semantic_sim >= 0.55:
        pts += 5.0
        reasons.append("BASE_SEMANTIC_SIMILARITY_LSA")
        
    # 3. Geographic Alignment (Up to 20 Points)
    if ctx.get("same_district", 0) == 1:
        pts += 15.0
        reasons.append("SAME_DISTRICT")
        if ctx.get("same_constituency", 0) == 1:
            pts += 5.0
            reasons.append("SAME_CONSTITUENCY")
    elif ctx.get("same_state", 0) == 1:
        pts += 5.0
        reasons.append("SAME_STATE")
        
    # 4. Administrative Alignment (Up to 10 Points)
    if ctx.get("same_ida", 0) == 1:
        pts += 5.0
        reasons.append("SAME_IMPLEMENTING_AGENCY")
    if ctx.get("same_mp", 0) == 1:
        pts += 5.0
        reasons.append("SAME_MP")
        
    # 5. Work Category Alignment (Up to 5 Points)
    if ctx.get("same_category", 0) == 1:
        pts += 5.0
        reasons.append("SAME_WORK_CATEGORY")
        
    # 6. Financial Amount Proximity (Up to 10 Points)
    amt_ratio = ctx.get("amount_ratio", 0.0)
    if pd.notna(amt_ratio) and amt_ratio > 0:
        if amt_ratio >= 0.95:
            pts += 10.0
            reasons.append("IDENTICAL_OR_CLOSE_AMOUNT_LTE_5PCT")
        elif amt_ratio >= 0.85:
            pts += 5.0
            reasons.append("CLOSE_AMOUNT_LTE_15PCT")
            
    # 7. Temporal Proximity (Up to 10 Points)
    date_diff = ctx.get("date_difference_days")
    if pd.notna(date_diff):
        if date_diff <= 90:
            pts += 10.0
            reasons.append("TIGHT_DATE_PROXIMITY_LTE_90D")
        elif date_diff <= 180:
            pts += 5.0
            reasons.append("MODERATE_DATE_PROXIMITY_LTE_180D")
        elif date_diff <= 365:
            pts += 2.0
            reasons.append("ANNUAL_DATE_PROXIMITY_LTE_365D")
            
    # 8. Adjustments for Fallback Titles & Massive Clusters
    is_title_only = (has_detailed_1 == 0 and has_detailed_2 == 0)
    is_massive_cluster = (desc_group_size_dist >= 10)
    
    if is_title_only:
        pts = min(pts, 45.0)
        reasons.append("TITLE_ONLY_CATEGORY_CAP_APPLIED")
    elif is_massive_cluster:
        # Massive cluster (>= 10 in district, e.g. 100 street lights across villages)
        pts = min(pts - 30.0, 55.0)
        reasons.append("MASSIVE_DISTRICT_CLUSTER_DISCOUNT_APPLIED")
        
    # Clamp score to [0.0, 100.0]
    final_score = round(max(0.0, min(100.0, pts)), 2)
    
    # 9. Mutually Exclusive Review Tier Assignment
    if final_score >= CRITICAL_SIMILARITY_THRESHOLD:
        tier = "CRITICAL_SIMILARITY"
    elif final_score >= HIGH_SIMILARITY_THRESHOLD:
        tier = "HIGH_SIMILARITY"
    elif final_score >= MEDIUM_SIMILARITY_THRESHOLD:
        tier = "MEDIUM_SIMILARITY"
    else:
        tier = "LOW_SIMILARITY"
        
    # 10. Qualitative Classification
    if is_title_only:
        classification = "INSUFFICIENT_EVIDENCE"
    elif is_massive_cluster:
        classification = "LEGITIMATE_REPEATED_WORK_TYPE"
    elif final_score >= HIGH_SIMILARITY_THRESHOLD and ctx.get("same_district", 0) == 1:
        classification = "LIKELY_SAME_PHYSICAL_WORK_CANDIDATE"
    elif final_score >= MEDIUM_SIMILARITY_THRESHOLD:
        classification = "GENERIC_DESCRIPTION_SIMILARITY"
    else:
        classification = "INSUFFICIENT_EVIDENCE"
        
    reason_str = "|".join(reasons) if reasons else "BASE_SIMILARITY"
    
    return final_score, tier, classification, reason_str
