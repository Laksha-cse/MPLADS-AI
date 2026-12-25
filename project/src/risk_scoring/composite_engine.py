"""
Composite Risk Scoring & Alert Prioritization Engine
SIH26102 — Problem Statement SIH26102

Synthesizes normalized evidence families into an explainable composite risk score.
Applies coverage-aware weighting, multi-signal cross-family escalation,
mutually exclusive triage tiers, and explainable administrative driver attribution.
"""

import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

from .constants import (
    WEIGHT_DELAY,
    WEIGHT_FINANCIAL,
    WEIGHT_DUPLICATE,
    WEIGHT_GENERAL,
    HIGH_SIGNAL_DELAY_THRESHOLD,
    HIGH_SIGNAL_FINANCIAL_THRESHOLD,
    HIGH_SIGNAL_DUPLICATE_THRESHOLD,
    HIGH_SIGNAL_GENERAL_THRESHOLD,
    ESCALATION_BONUS_2_FAMILIES,
    ESCALATION_BONUS_3_PLUS_FAMILIES,
    TIER_CRITICAL,
    TIER_HIGH,
    TIER_MEDIUM,
    TIER_LOW,
    TIER_STANDARD,
    TIER_INSUFFICIENT,
    RECOMMENDED_ACTIONS
)

logger = logging.getLogger("Phase3F_CompositeEngine")


def compute_composite_risk(
    df_raw: pd.DataFrame,
    df_norm: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Computes composite risk score, review tier, escalation flags, and explainability fields.
    
    Returns:
        df_result: DataFrame containing composite risk metrics and explanations
        summary: Statistical summary dictionary
    """
    logger.info("Computing coverage-aware composite risk scores and multi-signal escalation...")
    
    s_del = df_norm['normalized_delay_score']
    s_fin = df_norm['normalized_financial_score']
    s_dup = df_norm['normalized_duplicate_score']
    s_gen = df_norm['normalized_general_score']
    
    obs_del = df_raw['observable_delay_signal'].astype(bool)
    obs_fin = df_raw['observable_financial_signal'].astype(bool)
    obs_dup = df_raw['observable_duplicate_signal'].astype(bool)
    obs_gen = df_raw['observable_general_signal'].astype(bool)
    
    # 1. Evidence Observability Count & Coverage Score
    ev_count = (obs_del.astype(int) + obs_fin.astype(int) +
                obs_dup.astype(int) + obs_gen.astype(int))
    ev_coverage = np.round((ev_count / 4.0) * 100.0, 2)
    
    # 2. Coverage-Aware Re-Weighted Base Composite
    sum_w = (np.where(obs_del, WEIGHT_DELAY, 0.0) +
             np.where(obs_fin, WEIGHT_FINANCIAL, 0.0) +
             np.where(obs_dup, WEIGHT_DUPLICATE, 0.0) +
             np.where(obs_gen, WEIGHT_GENERAL, 0.0))
             
    weighted_sum = (np.where(obs_del, WEIGHT_DELAY * s_del.fillna(0.0), 0.0) +
                    np.where(obs_fin, WEIGHT_FINANCIAL * s_fin.fillna(0.0), 0.0) +
                    np.where(obs_dup, WEIGHT_DUPLICATE * s_dup.fillna(0.0), 0.0) +
                    np.where(obs_gen, WEIGHT_GENERAL * s_gen.fillna(0.0), 0.0))
                    
    base_composite = np.where(sum_w > 0, weighted_sum / sum_w, 0.0)
    
    # 3. Independent High-Strength Family Counting
    is_high_del = (obs_del & (s_del >= HIGH_SIGNAL_DELAY_THRESHOLD)).astype(int)
    is_high_fin = (obs_fin & (s_fin >= HIGH_SIGNAL_FINANCIAL_THRESHOLD)).astype(int)
    is_high_dup = (obs_dup & (s_dup >= HIGH_SIGNAL_DUPLICATE_THRESHOLD)).astype(int)
    is_high_gen = (obs_gen & (s_gen >= HIGH_SIGNAL_GENERAL_THRESHOLD)).astype(int)
    
    high_family_count = is_high_del + is_high_fin + is_high_dup + is_high_gen
    
    # 4. Multi-Signal Cross-Family Escalation
    escalation_bonus = np.where(high_family_count >= 3, ESCALATION_BONUS_3_PLUS_FAMILIES,
                       np.where(high_family_count == 2, ESCALATION_BONUS_2_FAMILIES, 0.0))
                       
    cross_signal_flag = (high_family_count >= 2).astype(int)
    
    composite_score = np.minimum(100.0, np.round(base_composite + escalation_bonus, 2))
    
    # 5. Mutually Exclusive Triage Tier Assignment
    tiers = []
    primary_drivers = []
    secondary_drivers = []
    explanations = []
    actions = []
    families_triggered_list = []
    
    for idx in range(len(df_raw)):
        score = composite_score[idx]
        h_cnt = high_family_count[idx]
        e_cnt = ev_count[idx]
        
        d_val = s_del.iloc[idx] if obs_del.iloc[idx] else -1.0
        f_val = s_fin.iloc[idx] if obs_fin.iloc[idx] else -1.0
        u_val = s_dup.iloc[idx] if obs_dup.iloc[idx] else -1.0
        g_val = s_gen.iloc[idx] if obs_gen.iloc[idx] else -1.0
        
        # Rank families by normalized score for explainability
        fam_scores = [
            ("DELAY", d_val, "prolonged sanction/execution stagnation"),
            ("FINANCIAL", f_val, "unusual expenditure disbursement / progress mismatch"),
            ("DUPLICATE", u_val, "high similarity to existing project records"),
            ("GENERAL", g_val, "administrative clustering / allocation anomaly")
        ]
        # Filter to observed and sort descending
        valid_fams = [f for f in fam_scores if f[1] >= 0.0]
        valid_fams.sort(key=lambda x: x[1], reverse=True)
        
        top1 = valid_fams[0] if len(valid_fams) > 0 else ("NONE", 0.0, "no observable data")
        top2 = valid_fams[1] if len(valid_fams) > 1 and valid_fams[1][1] >= 15.0 else ("NONE", 0.0, "none")
        
        prim_str = top1[0] if top1[1] >= 10.0 else "NONE_STANDARD"
        sec_str = top2[0] if top2[1] >= 15.0 else "NONE"
        
        trig = [f[0] for f in valid_fams if f[1] >= 20.0]
        trig_str = "|".join(trig) if trig else "NONE"
        
        # Determine Tier
        if score >= 70.0 and (h_cnt >= 2 or score >= 80.0):
            tier = TIER_CRITICAL
        elif score >= 50.0:
            tier = TIER_HIGH
        elif score >= 25.0:
            tier = TIER_MEDIUM
        elif score >= 10.0:
            tier = TIER_LOW
        elif e_cnt <= 2:
            tier = TIER_INSUFFICIENT
        else:
            tier = TIER_STANDARD
            
        # Compose Narrative Explanation
        if tier == TIER_CRITICAL:
            expl = f"Critical priority candidate: High multi-attribute risk driven by {top1[2]}"
            if top2[0] != "NONE":
                expl += f" compounded by {top2[2]} across {h_cnt} independent evidence families."
            else:
                expl += f" with severe single-family anomaly magnitude."
            act = RECOMMENDED_ACTIONS["MULTI_SIGNAL_COMPOUND"]
        elif tier == TIER_HIGH:
            expl = f"High priority candidate: Significant risk signal driven primarily by {top1[2]}."
            if top2[0] != "NONE":
                expl += f" Secondary compounding signal observed in {top2[0]}."
            # Map action
            if prim_str == "DELAY":
                act = RECOMMENDED_ACTIONS["DELAY_STAGNATION"]
            elif prim_str == "FINANCIAL":
                act = RECOMMENDED_ACTIONS["FINANCIAL_MISMATCH"]
            elif prim_str == "DUPLICATE":
                act = RECOMMENDED_ACTIONS["DUPLICATE_CANDIDATE"]
            else:
                act = RECOMMENDED_ACTIONS["GENERAL_CLUSTER"]
        elif tier == TIER_MEDIUM:
            expl = f"Medium priority candidate: Moderate risk signal driven by {top1[2]}."
            act = RECOMMENDED_ACTIONS["GENERAL_CLUSTER"]
        elif tier == TIER_LOW:
            expl = f"Low priority candidate: Minor operational deviation in {top1[0]}."
            act = RECOMMENDED_ACTIONS["STANDARD_ROUTINE"]
        elif tier == TIER_INSUFFICIENT:
            expl = f"Insufficient evidence: Only {e_cnt} of 4 evidence families observable in this snapshot. Cannot verify risk."
            act = RECOMMENDED_ACTIONS["INSUFFICIENT_DATA"]
        else:
            expl = "Standard review: Project exhibits normal operational parameters across comprehensively observable families."
            act = RECOMMENDED_ACTIONS["STANDARD_ROUTINE"]
            
        tiers.append(tier)
        primary_drivers.append(prim_str)
        secondary_drivers.append(sec_str)
        explanations.append(expl)
        actions.append(act)
        families_triggered_list.append(trig_str)
        
    df_result = pd.DataFrame({
        "evidence_family_count": ev_count,
        "evidence_coverage_score": ev_coverage,
        "independent_high_signal_family_count": high_family_count,
        "cross_signal_escalation_flag": cross_signal_flag,
        "composite_risk_score": composite_score,
        "risk_tier": tiers,
        "primary_risk_driver": primary_drivers,
        "secondary_risk_driver": secondary_drivers,
        "evidence_families_triggered": families_triggered_list,
        "risk_explanation": explanations,
        "recommended_review_action": actions
    }, index=df_raw.index)
    
    tier_counts = df_result['risk_tier'].value_counts().to_dict()
    summary = {
        "score_mean": round(float(composite_score.mean()), 2),
        "score_median": round(float(np.median(composite_score)), 2),
        "score_min": float(composite_score.min()),
        "score_max": float(composite_score.max()),
        "tier_distribution": tier_counts,
        "cross_signal_escalation_count": int(cross_signal_flag.sum()),
        "independent_high_family_distribution": pd.Series(high_family_count).value_counts().to_dict()
    }
    
    logger.info(f"Composite risk scoring complete. Tier breakdown: {tier_counts}")
    logger.info(f"Cross-signal escalation applied to {summary['cross_signal_escalation_count']:,} works.")
    
    return df_result, summary
