"""
Composite Financial Anomaly Scoring Module
SIH26102 — Phase 3C Financial Anomaly Analytics Layer

Computes transparent, defensible, explainable financial anomaly scores (0 to 100)
for both works (N = 25,041) and transaction vouchers (N = 15,000).
Assigns review triage tiers and detailed pipe-delimited reason codes.

GOVERNANCE NOTE:
These scores represent potential financial irregularities and administrative friction
prioritizing projects for HUMAN AUDIT. They are NOT fraud predictions or proof of wrongdoing.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import FINANCIAL_REVIEW_TIERS


def assign_financial_triage_tier(score: float) -> str:
    """Maps composite score [0-100] to an administrative review tier."""
    if pd.isna(score) or score <= 0:
        return "STANDARD_FINANCIALS"
    elif score < 25.0:
        return "LOW_FINANCIAL_REVIEW"
    elif score < 50.0:
        return "MEDIUM_FINANCIAL_REVIEW"
    elif score < 75.0:
        return "HIGH_FINANCIAL_REVIEW"
    else:
        return "CRITICAL_FINANCIAL_REVIEW"


def score_work_financials(
    df_works: pd.DataFrame
) -> Tuple[pd.Series, pd.Series, pd.Series, Dict[str, Any]]:
    """
    Computes transparent composite financial anomaly scores on work level.
    
    Args:
        df_works: Master work table with financial and transaction-aggregate features
        
    Returns:
        scores: Series of scores [0 to 100]
        tiers: Series of triage tiers
        reasons: Series of string reason codes
        summary: Score distribution dictionary
    """
    scores = []
    tiers = []
    reasons_list = []
    
    for idx, row in df_works.iterrows():
        pts = 0
        r_codes = []
        
        # 1. Progress Mismatch (Premature disbursement: in-progress with >= 80% expenditure)
        if row.get("expenditure_to_progress_mismatch_flag", 0) == 1:
            pts += 30
            r_codes.append("PROGRESS_MISMATCH_DISBURSEMENT_GTE_80PCT")
            
        # 2. Micro-Amount Baseline Entry (<= ₹100 capital)
        if row.get("is_micro_amount_work", 0) == 1:
            pts += 25
            r_codes.append("MICRO_AMOUNT_WORK_BASELINE_LTE_100")
            
        # 3. Peer Sanction Amount Outlier
        if row.get("is_sanction_peer_outlier_p95", 0) == 1:
            pts += 20
            r_codes.append("PEER_SANCTION_OUTLIER_P95")
        elif pd.notna(row.get("sanction_modified_zscore")) and row.get("sanction_modified_zscore", 0) > 3.5:
            pts += 20
            r_codes.append("MODIFIED_ZSCORE_SANCTION_OUTLIER")
        elif pd.notna(row.get("sanction_amount")) and pd.notna(row.get("sanction_peer_p90")) and row.get("sanction_amount", 0) > row.get("sanction_peer_p90", 0):
            pts += 10
            r_codes.append("PEER_SANCTION_ELEVATED_P90")
            
        # 4. Transaction Multiplicity on Work
        if row.get("is_extreme_multiplicity_work", 0) == 1:
            pts += 15
            r_codes.append("EXTREME_TRANSACTION_MULTIPLICITY_GTE_20")
        elif row.get("is_high_multiplicity_work", 0) == 1:
            pts += 10
            r_codes.append("HIGH_TRANSACTION_MULTIPLICITY_GTE_6")
            
        # 5. High Vendor Concentration on Work
        if row.get("is_high_vendor_concentration_work", 0) == 1:
            pts += 15
            r_codes.append("HIGH_VENDOR_MARKET_SHARE_GTE_30PCT")
            
        # 6. Payment Timing Irregularities (Rapid bursts or same-day clusters)
        if row.get("has_same_day_tranche", 0) == 1:
            pts += 10
            r_codes.append("SAME_DAY_MULTI_TRANCHE_CLUSTER")
        elif row.get("has_rapid_tranche", 0) == 1:
            pts += 10
            r_codes.append("RAPID_TRANCHE_INTERVAL_LTE_7D")
            
        # 7. Stale In-Progress Payment on Work
        if row.get("has_stale_payment", 0) == 1:
            pts += 10
            r_codes.append("STALE_INPROGRESS_PAYMENT_PENDING")
            
        # 8. Sanction Utilization Irregularity (Very low expenditure despite active project)
        if row.get("sanction_utilization_category") == "VERY_LOW_UTILIZATION":
            pts += 10
            r_codes.append("VERY_LOW_UTILIZATION_LTE_25PCT")
            
        score_val = min(float(pts), 100.0)
        tier_val = assign_financial_triage_tier(score_val)
        reason_str = "|".join(r_codes) if r_codes else "NONE_STANDARD"
        
        scores.append(score_val)
        tiers.append(tier_val)
        reasons_list.append(reason_str)
        
    s_scores = pd.Series(scores, index=df_works.index, name="work_financial_anomaly_score")
    s_tiers = pd.Series(tiers, index=df_works.index, name="work_financial_triage_tier")
    s_reasons = pd.Series(reasons_list, index=df_works.index, name="financial_anomaly_reasons")
    
    summary = {
        "work_triage_distribution": s_tiers.value_counts().to_dict(),
        "work_score_mean": round(float(s_scores.mean()), 2),
        "work_score_max": float(s_scores.max()),
        "works_with_reasons_count": int((s_scores > 0).sum())
    }
    
    return s_scores, s_tiers, s_reasons, summary


def score_transaction_financials(
    df_tx: pd.DataFrame
) -> Tuple[pd.Series, pd.Series, pd.Series, Dict[str, Any]]:
    """
    Computes transparent composite financial anomaly scores on transaction level.
    
    Args:
        df_tx: Enriched transaction table
        
    Returns:
        scores: Series of scores [0 to 100]
        tiers: Series of triage tiers
        reasons: Series of string reason codes
        summary: Score distribution dictionary
    """
    scores = []
    tiers = []
    reasons_list = []
    
    for idx, row in df_tx.iterrows():
        pts = 0
        r_codes = []
        
        # 1. Micro-Payment Voucher (<= ₹100)
        if row.get("is_micro_payment_flag", 0) == 1:
            pts += 30
            r_codes.append("MICRO_PAYMENT_VOUCHER_LTE_100")
            
        # 2. Extreme / Large Voucher Amount
        if row.get("is_extreme_transaction_p99", 0) == 1:
            pts += 25
            r_codes.append("EXTREME_VOUCHER_AMOUNT_P99")
        elif row.get("is_large_transaction_p95", 0) == 1:
            pts += 15
            r_codes.append("LARGE_VOUCHER_AMOUNT_P95")
        elif row.get("is_statistical_outlier_modz", 0) == 1:
            pts += 15
            r_codes.append("MODIFIED_ZSCORE_OUTLIER_GTE_3_5")
            
        # 3. Work Multiplicity on Voucher
        if row.get("is_extreme_multiplicity_tx", 0) == 1:
            pts += 20
            r_codes.append("EXTREME_PROJECT_MULTIPLICITY_GTE_20")
        elif row.get("is_high_multiplicity_tx", 0) == 1:
            pts += 10
            r_codes.append("HIGH_PROJECT_MULTIPLICITY_GTE_6")
            
        # 4. Vendor Dominance in District
        if row.get("is_extreme_vendor_district_share", 0) == 1:
            pts += 20
            r_codes.append("EXTREME_VENDOR_DISTRICT_SHARE_GTE_70PCT")
        elif row.get("is_high_vendor_district_share", 0) == 1:
            pts += 10
            r_codes.append("HIGH_VENDOR_DISTRICT_SHARE_GTE_30PCT")
            
        # 5. Timing Bursts vs Prolonged Intervals
        if row.get("is_same_day_tranche", 0) == 1:
            pts += 15
            r_codes.append("SAME_DAY_MULTI_TRANCHE")
        elif row.get("is_rapid_interval", 0) == 1:
            pts += 15
            r_codes.append("RAPID_TRANCHE_INTERVAL_LTE_7D")
            
        if row.get("is_prolonged_interval", 0) == 1:
            pts += 15
            r_codes.append("PROLONGED_TRANCHE_INTERVAL_GTE_180D")
            
        # 6. Stale In-Progress Payment
        if row.get("is_stale_inprogress_payment", 0) == 1:
            pts += 15
            r_codes.append("STALE_INPROGRESS_VOUCHER")
            
        # 7. Machine Learning Isolation Forest Flag
        if row.get("isolation_forest_outlier_flag", 0) == 1:
            pts += 10
            r_codes.append("ISOLATION_FOREST_ANOMALY")
            
        score_val = min(float(pts), 100.0)
        tier_val = assign_financial_triage_tier(score_val)
        reason_str = "|".join(r_codes) if r_codes else "NONE_STANDARD"
        
        scores.append(score_val)
        tiers.append(tier_val)
        reasons_list.append(reason_str)
        
    s_scores = pd.Series(scores, index=df_tx.index, name="transaction_financial_anomaly_score")
    s_tiers = pd.Series(tiers, index=df_tx.index, name="transaction_financial_triage_tier")
    s_reasons = pd.Series(reasons_list, index=df_tx.index, name="transaction_anomaly_reasons")
    
    summary = {
        "transaction_triage_distribution": s_tiers.value_counts().to_dict(),
        "transaction_score_mean": round(float(s_scores.mean()), 2),
        "transaction_score_max": float(s_scores.max()),
        "transactions_with_reasons_count": int((s_scores > 0).sum())
    }
    
    return s_scores, s_tiers, s_reasons, summary
