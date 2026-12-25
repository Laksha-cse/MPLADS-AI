"""
Master Pipeline Orchestrator for Phase 3B Delay Detection & Stagnation Analytics
"""

import os
import json
import pandas as pd
import numpy as np
from typing import Dict, Any

from .recommendation_delay import analyze_recommendation_to_sanction
from .completion_duration import analyze_sanction_to_completion
from .stagnation import analyze_active_project_stagnation
from .survival import compute_cohort_survival_analysis
from .outlier_tiers import assign_composite_delay_tiers
from .validate_delay import validate_delay_outputs


def run_delay_analysis_pipeline(
    features_dir: str = r"D:\MPLADS_SIH\project\data\features",
    output_dir: str = r"D:\MPLADS_SIH\project\data\delay_analysis",
    raw_csv_dir: str = r"D:\MPLADS_SIH\datasets"
) -> Dict[str, Any]:
    """
    Executes the end-to-end delay detection and project stagnation analytical pipeline.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    print("[*] Loading master feature store from:", features_dir)
    master_path = os.path.join(features_dir, "features_works_master.csv")
    df_master = pd.read_csv(master_path, low_memory=False)
    print(f"    [+] Loaded {len(df_master):,d} records, {len(df_master.columns)} feature columns.")
    
    # STEP 1: Recommendation-to-Sanction Delay Analytics
    print("[*] Step 1: Analyzing Recommendation-to-Sanction approval timelines...")
    rec_sanc_feats, rec_sanc_summary, rec_peer_df = analyze_recommendation_to_sanction(df_master)
    print(f"    [+] Valid recommendation-to-sanction pairs : {rec_sanc_summary['valid_duration_records']:,d}")
    print(f"    [+] Exceeding 75-day MoSPI guideline       : {rec_sanc_summary['count_exceeds_75d_mospi_benchmark']:,d} ({rec_sanc_summary['pct_exceeds_75d_mospi_benchmark']}%)")
    print(f"    [+] Exceeding 180-day severe delay        : {rec_sanc_summary['count_exceeds_180d_severe_delay']:,d} ({rec_sanc_summary['pct_exceeds_180d_severe_delay']}%)")
    
    # STEP 2: Sanction-to-Completion Execution Duration Analytics
    print("[*] Step 2: Analyzing Sanction-to-Completion execution durations...")
    sanc_comp_feats, sanc_comp_summary, comp_peer_df = analyze_sanction_to_completion(df_master)
    print(f"    [+] Valid completed duration pairs        : {sanc_comp_summary['valid_completed_duration_records']:,d}")
    print(f"    [+] Historical completed median duration  : {sanc_comp_summary['median_days']} days (Mean: {sanc_comp_summary['mean_days']} days)")
    
    # STEP 3: Active Ongoing Project Stagnation Analytics
    print("[*] Step 3: Benchmarking active ongoing works against empirical peer completion rates...")
    # Extract lookup from comp_peer_df
    # Re-run lightweight benchmark lookup mapping
    from .peer_benchmarks import build_peer_group_benchmarks
    temp_comp = pd.DataFrame({
        "work_category": df_master["work_category"],
        "state": df_master["state"],
        "days_sanction_to_completion": (pd.to_datetime(df_master["completion_date"], errors="coerce") - pd.to_datetime(df_master["sanction_date"], errors="coerce")).dt.days
    })
    _, comp_peer_lookup = build_peer_group_benchmarks(temp_comp, "days_sanction_to_completion", "sanc_comp")
    
    stagnation_feats, stagnation_summary = analyze_active_project_stagnation(df_master, comp_peer_lookup)
    print(f"    [+] Total ongoing / uncompleted works     : {stagnation_summary['total_ongoing_works']:,d}")
    print(f"    [+] Prolonged active works (> peer p75)   : {stagnation_summary['count_prolonged_active']:,d}")
    print(f"    [+] Extreme prolonged active (> peer p90) : {stagnation_summary['count_extreme_prolonged_active']:,d}")
    
    # STEP 4: Non-Parametric Survival Analysis (Kaplan-Meier)
    print("[*] Step 4: Computing non-parametric Kaplan-Meier survival analysis...")
    survival_results = compute_cohort_survival_analysis(df_master)
    print(f"    [+] Naive completed-only median duration  : {survival_results['bias_comparison']['naive_completed_only_median_days']} days")
    print(f"    [+] Completed-only vs KM difference      : +{survival_results['bias_comparison']['bias_difference_days']} days (Completed-only can materially underestimate observed risk)")
    
    # STEP 5: Consolidate Work-Level Delay Analysis Dataset
    print("[*] Step 5: Assembling unified delay_work_analysis dataset...")
    base_cols = [
        "surrogate_work_id", "work_id", "work_id_status", "is_formal_work_id", "is_surrogate_work_id",
        "chamber", "state", "district", "authority_designation", "raw_ida", "mp_name",
        "work_category", "work_title", "current_lifecycle_stage", "current_work_status",
        "is_recommended", "is_sanctioned", "is_completed", "is_physically_completed",
        "recommended_date", "sanction_date", "completion_date",
        "recommended_amount", "sanction_amount", "disbursed_at_completion", "total_expenditure_disbursed",
        "expenditure_to_progress_mismatch_flag"
    ]
    
    df_combined = df_master[base_cols].copy()
    
    # Merge feature blocks
    for col in rec_sanc_feats.columns:
        if col not in df_combined.columns:
            df_combined[col] = rec_sanc_feats[col]
            
    for col in sanc_comp_feats.columns:
        if col not in df_combined.columns:
            df_combined[col] = sanc_comp_feats[col]
            
    for col in stagnation_feats.columns:
        if col not in df_combined.columns:
            df_combined[col] = stagnation_feats[col]
            
    # Assign composite triage priority tiers
    df_combined["delay_triage_priority"] = assign_composite_delay_tiers(df_combined)
    
    # STEP 6: Merge Consolidated Peer Groups Table
    print("[*] Step 6: Consolidating peer group benchmark table...")
    peer_groups_combined = rec_peer_df.merge(
        comp_peer_df,
        on=["peer_group", "work_category", "state", "tier_level"],
        how="outer"
    )
    
    # STEP 7: Master Delay Summary Dictionary
    delay_summary = {
        "snapshot_reference_date": "2026-08-27",
        "recommendation_to_sanction": rec_sanc_summary,
        "sanction_to_completion": sanc_comp_summary,
        "active_stagnation": stagnation_summary,
        "survival_analysis": survival_results,
        "triage_priority_distribution": df_combined["delay_triage_priority"].value_counts().to_dict(),
        "stagnation_bottleneck_distribution": df_combined["stagnation_bottleneck_reason"].value_counts().to_dict()
    }
    
    # STEP 8: Validate Outputs
    print("[*] Step 8: Executing validation and governance integrity checks...")
    val_report = validate_delay_outputs(df_combined, peer_groups_combined, delay_summary, raw_csv_dir)
    
    # STEP 9: Save Datasets
    print("[*] Step 9: Exporting analytical datasets to disk...")
    work_analysis_path = os.path.join(output_dir, "delay_work_analysis.csv")
    peer_groups_path = os.path.join(output_dir, "delay_peer_groups.csv")
    summary_path = os.path.join(output_dir, "delay_summary.json")
    val_path = os.path.join(output_dir, "delay_validation_summary.json")
    
    df_combined.to_csv(work_analysis_path, index=False, encoding="utf-8")
    peer_groups_combined.to_csv(peer_groups_path, index=False, encoding="utf-8")
    
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(delay_summary, f, indent=2)
        
    with open(val_path, "w", encoding="utf-8") as f:
        json.dump(val_report, f, indent=2)
        
    print(f"    [+] Saved delay_work_analysis.csv    : {len(df_combined):,d} rows x {len(df_combined.columns)} cols ({os.path.getsize(work_analysis_path)/1024:.1f} KB)")
    print(f"    [+] Saved delay_peer_groups.csv      : {len(peer_groups_combined):,d} peer benchmark rows ({os.path.getsize(peer_groups_path)/1024:.1f} KB)")
    print(f"    [+] Saved delay_summary.json          : Comprehensive analytics dictionary")
    print(f"    [+] Saved delay_validation_summary.json: Audit integrity report")
    
    return {
        "delay_work_analysis": df_combined,
        "peer_groups": peer_groups_combined,
        "summary": delay_summary,
        "validation": val_report
    }
