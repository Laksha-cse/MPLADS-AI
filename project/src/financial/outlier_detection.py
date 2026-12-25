"""
Financial Outlier Detection & Machine Learning Module
SIH26102 — Phase 3C Financial Anomaly Analytics Layer

Implements:
1. Robust Statistical Baselines:
   - Median Absolute Deviation (MAD) / Modified Z-Scores
   - Interquartile Range (IQR) mild (1.5x) and extreme (3.0x) rules
   - Percentile thresholds (p95, p99)
2. Unsupervised Machine Learning Baseline:
   - Isolation Forest (multi-dimensional anomaly detection on expenditure vouchers)
   - Explainable driver attribution for all flagged records
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from sklearn.ensemble import IsolationForest
from .constants import (
    ISOLATION_FOREST_CONTAMINATION,
    ISOLATION_FOREST_RANDOM_STATE,
    LARGE_TRANSACTION_P95,
    EXTREME_TRANSACTION_P99,
    MICRO_AMOUNT_THRESHOLD,
    EXTREME_MULTIPLICITY_COUNT
)


def detect_financial_outliers(
    df_tx: pd.DataFrame
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Computes robust statistical and unsupervised ML anomaly scores on transactions.
    
    Args:
        df_tx: Enriched transaction-level DataFrame (15,000 rows)
        
    Returns:
        df_tx_scored: Transactions with statistical and ML outlier metrics
        summary: Statistical summary dictionary of outlier findings
    """
    tx = df_tx.copy()
    amt = tx["fund_disbursed_amount"].values
    
    # 1. Robust 1D Statistical Metrics (National Baseline)
    med = float(np.median(amt))
    mad = float(np.median(np.abs(amt - med)))
    
    # Modified Z-score: 0.6745 * (x - median) / MAD
    if mad > 0:
        mod_z = np.round(0.6745 * (amt - med) / mad, 3)
    else:
        mod_z = np.zeros_like(amt)
    tx["transaction_modified_zscore"] = mod_z
    tx["is_statistical_outlier_modz"] = (np.abs(mod_z) > 3.5).astype(int)
    
    # IQR Rules
    p25, p75 = float(np.percentile(amt, 25)), float(np.percentile(amt, 75))
    iqr = p75 - p25
    tx["is_iqr_outlier_mild"] = (amt > (p75 + 1.5 * iqr)).astype(int)
    tx["is_iqr_outlier_extreme"] = (amt > (p75 + 3.0 * iqr)).astype(int)
    
    # 2. Multi-Dimensional Isolation Forest Model
    # Feature Matrix:
    # 1. log10(amount) -> voucher magnitude
    # 2. work multiplicity -> installment count
    # 3. days_since_prev -> payment cadence (-1 for first tranche)
    # 4. vendor_district_share -> market dominance
    log_amt = tx["log10_disbursed_amount"].fillna(0.0).values
    multiplicity = tx["total_work_transactions"].fillna(1.0).values
    days_prev = tx["days_since_prev_expenditure"].fillna(-1.0).values
    v_share = tx.get("vendor_district_share_calc", tx.get("vendor_district_market_share", 0.0)).fillna(0.0).values
    
    X = np.column_stack([log_amt, multiplicity, days_prev, v_share])
    
    iso_model = IsolationForest(
        n_estimators=100,
        contamination=ISOLATION_FOREST_CONTAMINATION,
        random_state=ISOLATION_FOREST_RANDOM_STATE,
        n_jobs=-1
    )
    iso_model.fit(X)
    
    # Raw decision function: lower means more anomalous in scikit-learn
    # We invert and normalize to [0, 1] so higher score = higher anomaly likelihood
    raw_scores = -iso_model.score_samples(X)
    score_min, score_max = raw_scores.min(), raw_scores.max()
    norm_scores = (raw_scores - score_min) / (score_max - score_min) if score_max > score_min else np.zeros_like(raw_scores)
    
    tx["isolation_forest_anomaly_score"] = np.round(norm_scores, 4)
    # Binary outlier flag: -1 is flagged in scikit-learn
    tx["isolation_forest_outlier_flag"] = (iso_model.predict(X) == -1).astype(int)
    
    # 3. Explainability: Assign primary anomaly driver for Isolation Forest flagged records
    if_drivers = []
    for idx, row in tx.iterrows():
        if row["isolation_forest_outlier_flag"] == 1:
            reasons = []
            if row["fund_disbursed_amount"] <= MICRO_AMOUNT_THRESHOLD:
                reasons.append("MICRO_AMOUNT_VOUCHER")
            if row["fund_disbursed_amount"] >= EXTREME_TRANSACTION_P99:
                reasons.append("EXTREME_VOUCHER_AMOUNT_P99")
            elif row["fund_disbursed_amount"] >= LARGE_TRANSACTION_P95:
                reasons.append("LARGE_VOUCHER_AMOUNT_P95")
            if row["total_work_transactions"] >= EXTREME_MULTIPLICITY_COUNT:
                reasons.append("EXTREME_PROJECT_MULTIPLICITY")
            if row.get("is_extreme_vendor_district_share", 0) == 1:
                reasons.append("EXTREME_VENDOR_MARKET_SHARE")
            elif row.get("is_high_vendor_district_share", 0) == 1:
                reasons.append("HIGH_VENDOR_MARKET_SHARE")
            if row.get("is_prolonged_interval", 0) == 1:
                reasons.append("PROLONGED_INTERVAL_GAP")
            if row.get("is_same_day_tranche", 0) == 1 and row.get("same_day_tranche_count", 0) >= 3:
                reasons.append("SAME_DAY_MULTI_BURST")
            if not reasons:
                reasons.append("MULTI_DIMENSIONAL_GEOMETRIC_OUTLIER")
            if_drivers.append("; ".join(reasons))
        else:
            if_drivers.append("NOMINAL")
            
    tx["isolation_forest_primary_driver"] = if_drivers
    
    # 4. Summary Census
    summary = {
        "statistical_baseline": {
            "national_median_voucher": med,
            "national_mad_voucher": mad,
            "modified_zscore_outliers_count": int(tx["is_statistical_outlier_modz"].sum()),
            "iqr_mild_outliers_count": int(tx["is_iqr_outlier_mild"].sum()),
            "iqr_extreme_outliers_count": int(tx["is_iqr_outlier_extreme"].sum())
        },
        "isolation_forest_model": {
            "contamination_rate": ISOLATION_FOREST_CONTAMINATION,
            "random_state": ISOLATION_FOREST_RANDOM_STATE,
            "features_used": ["log10_disbursed_amount", "total_work_transactions", "days_since_prev_expenditure", "vendor_district_share"],
            "flagged_transactions_count": int(tx["isolation_forest_outlier_flag"].sum()),
            "driver_breakdown": tx[tx["isolation_forest_outlier_flag"] == 1]["isolation_forest_primary_driver"].value_counts().to_dict()
        }
    }
    
    return tx, summary
