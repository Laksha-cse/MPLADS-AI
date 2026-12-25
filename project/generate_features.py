"""
MPLADS SIH26102 — Feature Engineering Runner (Phase 3A)
Executes the forensic analytics feature engineering layer,
generating work-level, transaction-level, and entity-level feature matrices.

Usage:
    python generate_features.py
"""

import os
import sys
import time
import json

# Ensure project root is in Python path
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from src.features.pipeline import run_feature_engineering


def main():
    start_time = time.time()
    
    clean_dir = os.path.join(PROJECT_DIR, "data", "clean")
    features_dir = os.path.join(PROJECT_DIR, "data", "features")
    
    print("=" * 80)
    print("  MPLADS SIH26102 — FORENSIC FEATURE ENGINEERING (PHASE 3A)")
    print("=" * 80)
    print(f"[*] Clean Source Directory  : {clean_dir}")
    print(f"[*] Features Target Directory: {features_dir}\n")
    
    results = run_feature_engineering(clean_dir, features_dir)
    val_report = results["validation_report"]
    
    elapsed = time.time() - start_time
    print("\n" + "=" * 80)
    print(f"  FEATURE ENGINEERING COMPLETED IN {elapsed:.2f} SECONDS")
    print("=" * 80)
    
    # Print Executive Census
    print("\n--- FEATURE MATRICES SUMMARY ---")
    census = val_report["dataset_census"]
    for ds_name, info in census.items():
        print(f"  * {ds_name:30s}: {info['rows']:,d} rows x {info['columns']:2d} columns")
        
    print("\n--- GOVERNANCE & INTEGRITY CHECKS ---")
    print(f"  * Fabricated Fraud Labels Found : {val_report['governance_guardrails']['fabricated_fraud_columns_found']} (PASSED: {val_report['governance_guardrails']['guardrail_passed']})")
    print(f"  * Master Key Uniqueness         : {val_report['integrity_checks']['master_surrogate_key_unique']}")
    print(f"  * Negative Sanction Amounts     : {val_report['boundary_checks']['negative_sanction_amounts_count']}")
    print(f"  * Negative Expenditure Amounts  : {val_report['boundary_checks']['negative_expenditure_amounts_count']}")
    print(f"  * Sanction Delays > 75 Days     : {val_report['boundary_checks']['sanction_delay_exceeds_75d_count']:,d}")
    print(f"  * Sanction Delays > 180 Days    : {val_report['boundary_checks']['sanction_delay_exceeds_180d_count']:,d}")
    print(f"  * Completion > Peer 90th Pct    : {val_report['boundary_checks']['completion_exceeds_p90_count']:,d}")
    print(f"  * Stale Pending Payments (>90d) : {val_report['boundary_checks']['stale_in_progress_payments_count']:,d}")
    print(f"  * Progress Mismatch Anomalies   : {val_report['boundary_checks']['expenditure_to_progress_mismatch_count']:,d}")
    print(f"  * Micro-Amount Records (< Rs. 100) : {val_report['boundary_checks']['micro_amounts_count_master']:,d}")
    print("-" * 80)


if __name__ == "__main__":
    main()
