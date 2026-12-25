"""
MPLADS SIH26102 — Master Delay Analytics Runner (Phase 3B)
Executes delay detection, peer benchmarking, project stagnation analytics,
and non-parametric survival modeling.

Usage:
    python generate_delay_analysis.py
"""

import os
import sys
import time

# Ensure project root is in Python path
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from src.delay.pipeline import run_delay_analysis_pipeline


def main():
    start_time = time.time()
    
    features_dir = os.path.join(PROJECT_DIR, "data", "features")
    output_dir = os.path.join(PROJECT_DIR, "data", "delay_analysis")
    raw_csv_dir = r"D:\MPLADS_SIH\datasets"
    
    print("=" * 80)
    print("  MPLADS SIH26102 — DELAY DETECTION & STAGNATION ANALYTICS (PHASE 3B)")
    print("=" * 80)
    print(f"[*] Features Source Directory : {features_dir}")
    print(f"[*] Output Target Directory   : {output_dir}")
    print(f"[*] Raw Source Directory      : {raw_csv_dir}\n")
    
    results = run_delay_analysis_pipeline(features_dir, output_dir, raw_csv_dir)
    summary = results["summary"]
    val = results["validation"]
    
    elapsed = time.time() - start_time
    print("\n" + "=" * 80)
    print(f"  PHASE 3B ANALYTICS COMPLETED IN {elapsed:.2f} SECONDS")
    print("=" * 80)
    
    # Executive Printout
    rec = summary["recommendation_to_sanction"]
    comp = summary["sanction_to_completion"]
    stag = summary["active_stagnation"]
    surv = summary["survival_analysis"]
    
    print("\n--- MASTER DELAY CENSUS & BENCHMARKS ---")
    print(f"  * Total Master Projects Analyzed       : {val['dataset_integrity']['total_master_records']:,d}")
    print(f"  * Recommendation -> Sanction Analyzed  : {rec['valid_duration_records']:,d} works")
    print(f"    - Median Sanction Lag                : {rec['median_days']} days (Mean: {rec['mean_days']} days)")
    print(f"    - Exceeding MoSPI 75d Guideline      : {rec['count_exceeds_75d_mospi_benchmark']:,d} ({rec['pct_exceeds_75d_mospi_benchmark']}%)")
    print(f"    - Exceeding 180d Severe Delay        : {rec['count_exceeds_180d_severe_delay']:,d} ({rec['pct_exceeds_180d_severe_delay']}%)")
    print(f"    - Exceeding 1 Year (365d) Delay      : {rec['count_exceeds_365d_extreme_delay']:,d} ({rec['pct_exceeds_365d_extreme_delay']}%)")
    print(f"  * Sanction -> Completion Analyzed      : {comp['valid_completed_duration_records']:,d} completed works")
    print(f"    - Naive Completed Median Duration    : {comp['median_days']} days (Mean: {comp['mean_days']} days)")
    print(f"    - 90th Percentile Completion Duration: {comp['p90_days']:.1f} days")
    print(f"  * Non-Parametric Survival Analysis     :")
    print(f"    - Total Sanctioned Cohort Evaluated  : {surv['global_survival_profile']['sample_size']:,d} works")
    print(f"    - Completed Events (Observed)        : {surv['global_survival_profile']['events_count']:,d}")
    print(f"    - Ongoing Right-Censored Works       : {surv['global_survival_profile']['censored_count']:,d} ({surv['global_survival_profile']['censoring_rate_pct']}%)")
    print(f"    - True Kaplan-Meier Median Duration  : {surv['global_survival_profile']['km_median_days']} days")
    print(f"    - Completed-Only vs KM Difference    : {surv['bias_comparison']['bias_difference_days']} days (Completed-only can materially underestimate observed risk)")
    print(f"  * Ongoing Project Stagnation Census    : {stag['total_ongoing_works']:,d} active works (As of 2026-08-27)")
    print(f"    - Ongoing with Known Sanction Date   : {stag['ongoing_with_active_dates']:,d} works")
    print(f"    - Median Elapsed Age Since Sanction  : {stag['ongoing_median_active_days']} days")
    print(f"    - Prolonged Active Works (> peer p75): {stag['count_prolonged_active']:,d}")
    print(f"    - Extreme Prolonged Active (> peer 90): {stag['count_extreme_prolonged_active']:,d}")
    print(f"    - Active Elapsed Age > 1 Year        : {stag['count_active_exceeds_1_year']:,d}")
    print(f"    - Active Elapsed Age > 2 Years       : {stag['count_active_exceeds_2_years']:,d}")
    
    print("\n--- DELAY TRIAGE OPERATIONAL PRIORITY TIERS ---")
    for tier_name, cnt in summary["triage_priority_distribution"].items():
        print(f"  * {tier_name:25s}: {cnt:,d} works ({cnt/val['dataset_integrity']['total_master_records']*100:.2f}%)")
        
    print("\n--- GOVERNANCE & INTEGRITY AUDIT ---")
    print(f"  * Fabricated Fraud Columns Found       : {val['governance_guardrails']['fabricated_fraud_columns']} (PASSED: {val['governance_guardrails']['guardrail_passed']})")
    print(f"  * Negative Durations Computed          : {val['boundary_and_date_checks']['negative_rec_to_sanc_count'] + val['boundary_and_date_checks']['negative_sanc_to_comp_count'] + val['boundary_and_date_checks']['negative_active_days_count']}")
    print(f"  * Future Completion Dates Relative Cutoff: {val['boundary_and_date_checks']['future_completion_dates_count']}")
    print(f"  * Raw Source CSV Integrity             : {val['raw_csv_integrity']['raw_datasets_exist_and_intact']} (Read-only untouched)")
    print("-" * 80)


if __name__ == "__main__":
    main()
