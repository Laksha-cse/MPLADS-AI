"""
Phase 3E General Anomaly Detection Master Pipeline
SIH26102 — Problem Statement SIH26102

End-to-end orchestration of the General Anomaly Detection layer:
1. Ingests clean works master and vendor summary features
2. Evaluates hierarchical peer baselines (N >= 10, Modified Z-score, p95)
3. Detects temporal bursts and fiscal year-end clustering
4. Identifies round-sum and threshold-adjacent amount allocations
5. Validates lifecycle stage consistency and cohort boundaries
6. Identifies geographic concentration and category dominance
7. Computes administrative MP and IDA concentration metrics
8. Assesses vendor implementation breadth
9. Evaluates data quality and structural metadata flags
10. Computes explainable general anomaly scores and mutually exclusive tiers
11. Generates work-level outputs, peer statistics, and summary tables
12. Executes comprehensive automated validation and extracts representative examples
"""

import os
import json
import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

from .constants import (
    SNAPSHOT_REFERENCE_DATE,
    MIN_PEER_GROUP_SIZE,
    GENERAL_ANOMALY_TIERS
)
from .peer_baselines import build_hierarchical_peer_benchmarks
from .temporal_anomalies import detect_temporal_anomalies
from .amount_anomalies import detect_amount_anomalies
from .lifecycle_anomalies import detect_lifecycle_anomalies
from .geographic_anomalies import detect_geographic_anomalies
from .administrative_anomalies import detect_administrative_anomalies
from .vendor_anomalies import detect_vendor_anomalies
from .data_quality_anomalies import detect_data_quality_anomalies
from .anomaly_scoring import score_general_anomalies
from .validation import run_general_anomaly_validation

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("Phase3E_Pipeline")


def run_general_anomaly_pipeline(
    project_dir: str = r"D:\MPLADS_SIH\project",
    raw_dir: str = r"D:\MPLADS_SIH\datasets"
) -> Dict[str, Any]:
    """
    Executes the entire Phase 3E General Anomaly Detection Pipeline.
    
    Returns:
        results: Dictionary containing execution status, file paths, and audit metrics
    """
    logger.info("====================================================================")
    logger.info("STARTING PHASE 3E: GENERAL ANOMALY DETECTION PIPELINE")
    logger.info("====================================================================")
    
    clean_master_path = os.path.join(project_dir, "data", "clean", "works_master.csv")
    vendor_summary_path = os.path.join(project_dir, "data", "features", "features_vendor_summary.csv")
    out_dir = os.path.join(project_dir, "data", "general_anomalies")
    os.makedirs(out_dir, exist_ok=True)
    
    # 1. Ingest Master Data
    logger.info(f"Loading clean works master from: {clean_master_path}")
    df_works = pd.read_csv(clean_master_path, low_memory=False)
    logger.info(f"Loaded {len(df_works):,} works across {len(df_works.columns)} attributes.")
    
    # Ingest Vendor Summary if available
    df_vendor = pd.DataFrame()
    if os.path.exists(vendor_summary_path):
        logger.info(f"Loading vendor features from: {vendor_summary_path}")
        df_vendor = pd.read_csv(vendor_summary_path, low_memory=False)
    
    # 2. Hierarchical Peer-Group Baselines
    logger.info("Computing hierarchical peer-group baselines (District x Cat -> State x Cat -> Cat -> Global)...")
    df_peer_feats, peer_lookup, df_peer_stats = build_hierarchical_peer_benchmarks(
        df_works=df_works,
        value_col="sanction_amount",
        min_size=MIN_PEER_GROUP_SIZE
    )
    logger.info(f"Generated {len(df_peer_stats):,} valid peer baselines (N >= {MIN_PEER_GROUP_SIZE}).")
    
    # 3. Temporal Bursts & Fiscal Rush
    logger.info("Detecting temporal bursts and fiscal year-end clustering...")
    df_temporal, summary_temporal = detect_temporal_anomalies(df_works)
    logger.info(f"Temporal bursts identified: Rec Bursts={summary_temporal['works_with_same_day_rec_burst']}, "
                f"Sanc Bursts={summary_temporal['works_with_same_day_sanc_burst']}, "
                f"March Rush={summary_temporal['works_with_fiscal_march_rush']}")
    
    # 4. Amount Allocation & Threshold Clustering
    logger.info("Detecting round sums, threshold-adjacent clusters, and Benford distributions...")
    df_amount, summary_amount = detect_amount_anomalies(df_works)
    logger.info(f"Amount anomalies: Round 5L={summary_amount['works_with_round_lump_sum_5l']}, "
                f"Threshold Adjacent={summary_amount['works_with_threshold_adjacent_sanction']}")
    
    # 5. Lifecycle Consistency & Cohort Boundaries
    logger.info("Detecting lifecycle inconsistencies and unlinked cohort records...")
    df_lifecycle, summary_lifecycle = detect_lifecycle_anomalies(df_works)
    logger.info(f"Lifecycle findings: Completed without date={summary_lifecycle['works_completed_without_date']}, "
                f"Isolated proposals={summary_lifecycle['isolated_proposals_count']}")
    
    # 6. Geographic Concentration & Sector Dominance
    logger.info("Detecting geographic volume outliers and sector dominance...")
    df_geo, summary_geo = detect_geographic_anomalies(df_works)
    logger.info(f"Geographic findings: Dominant sector districts={summary_geo['works_in_dominant_category_districts']}, "
                f"Volume outliers={summary_geo['works_in_extreme_volume_districts']}")
    
    # 7. Administrative Volume Concentration
    logger.info("Detecting administrative volume outliers for MPs and IDAs...")
    df_admin, summary_admin = detect_administrative_anomalies(df_works)
    logger.info(f"Admin findings: High MP volume={summary_admin['works_with_high_volume_mp']}, "
                f"Extreme IDA volume={summary_admin['works_with_extreme_volume_ida']}")
    
    # 8. Vendor Implementation Breadth
    logger.info("Detecting vendor implementation breadth across districts...")
    df_vendor_feats, summary_vendor = detect_vendor_anomalies(df_works, df_vendor)
    logger.info(f"Vendor findings: Cross-district vendors={summary_vendor['works_with_cross_district_vendor']}, "
                f"Multi-project vendors={summary_vendor['works_with_high_multi_project_vendor']}")
    
    # 9. Data Quality & Structural Metadata
    logger.info("Detecting data quality and metadata irregularities...")
    df_dq, summary_dq = detect_data_quality_anomalies(df_works)
    logger.info(f"Data quality findings: Truncated desc={summary_dq['works_with_truncated_description']}, "
                f"Sanctioned without date={summary_dq['works_sanctioned_without_date']}")
    
    # 10. Combine All Indicator Features
    logger.info("Consolidating all analytical features...")
    feature_dfs = [
        df_works,
        df_peer_feats,
        df_temporal,
        df_amount,
        df_lifecycle,
        df_geo,
        df_admin,
        df_vendor_feats,
        df_dq
    ]
    df_combined = pd.concat(feature_dfs, axis=1)
    # Deduplicate any duplicate columns resulting from concat
    df_combined = df_combined.loc[:, ~df_combined.columns.duplicated()]
    
    # 11. Anomaly Scoring and Explainable Triage
    logger.info("Computing transparent anomaly score and mutually exclusive triage tiers...")
    scores, tiers, counts, drivers, stages, leakage, retro, summary_scoring = score_general_anomalies(df_combined)
    
    df_combined["general_anomaly_score"] = scores
    df_combined["general_anomaly_tier"] = tiers
    df_combined["anomaly_count"] = counts
    df_combined["major_anomaly_drivers"] = drivers
    df_combined["lifecycle_availability_stage"] = stages
    df_combined["leakage_tier"] = leakage
    df_combined["is_retrospective_signal"] = retro
    
    # 12. Structure and Save Work-Level Table (general_anomalies_work.csv)
    # Organize columns cleanly: Core Identifiers -> Indicators -> Scores & Triage
    core_cols = [
        "work_id", "surrogate_work_id", "work_id_status", "chamber", "state", "district",
        "constituency", "mp_name", "authority_designation", "raw_ida", "primary_vendor",
        "work_category", "work_title", "work_description",
        "recommended_date", "sanction_date", "completion_date",
        "recommended_amount", "sanction_amount", "current_work_status",
        "current_lifecycle_stage", "is_recommended", "is_sanctioned", "is_completed"
    ]
    peer_cols = [
        "peer_group_used", "peer_group_size", "peer_fallback_level",
        "peer_median", "peer_mad", "peer_p95",
        "amount_modified_zscore", "is_peer_amount_outlier_p95", "is_peer_amount_modz_outlier"
    ]
    temporal_cols = [
        "same_day_rec_count", "is_same_day_rec_burst", "is_extreme_rec_burst",
        "same_day_sanc_count", "is_same_day_sanc_burst", "is_extreme_sanc_burst",
        "same_day_comp_count", "is_same_day_comp_burst", "is_fiscal_march_rush"
    ]
    amount_cols = [
        "is_round_lump_sum_sanction", "is_threshold_adjacent_sanction",
        "threshold_adjacent_band", "amount_first_digit"
    ]
    lifecycle_cols = [
        "is_completed_without_date", "is_illogical_date_sequence",
        "is_unlinked_isolated_proposal", "is_unlinked_isolated_completion"
    ]
    geo_cols = [
        "district_total_works", "district_category_share",
        "is_dominant_category_district", "is_extreme_volume_district"
    ]
    admin_cols = [
        "mp_total_works", "is_high_volume_mp",
        "ida_total_works", "is_extreme_volume_ida"
    ]
    vendor_cols = [
        "vendor_districts_served", "vendor_total_works_served",
        "is_cross_district_vendor", "is_high_multi_project_vendor"
    ]
    dq_cols = [
        "is_truncated_short_description", "is_sanctioned_without_date",
        "is_missing_category", "is_surrogate_work_id"
    ]
    triage_cols = [
        "general_anomaly_score", "general_anomaly_tier", "anomaly_count",
        "major_anomaly_drivers", "lifecycle_availability_stage",
        "leakage_tier", "is_retrospective_signal"
    ]
    
    all_ordered_cols = (
        core_cols + peer_cols + temporal_cols + amount_cols +
        lifecycle_cols + geo_cols + admin_cols + vendor_cols +
        dq_cols + triage_cols
    )
    # Keep only available columns
    final_cols = [c for c in all_ordered_cols if c in df_combined.columns]
    df_work_output = df_combined[final_cols].copy()
    
    work_output_path = os.path.join(out_dir, "general_anomalies_work.csv")
    logger.info(f"Writing work-level anomaly analysis ({len(df_work_output):,} rows) to: {work_output_path}")
    df_work_output.to_csv(work_output_path, index=False)
    
    # 13. Save Peer Benchmark Statistics (general_anomaly_peer_statistics.csv)
    peer_stats_path = os.path.join(out_dir, "general_anomaly_peer_statistics.csv")
    logger.info(f"Writing peer statistics ({len(df_peer_stats):,} groups) to: {peer_stats_path}")
    df_peer_stats.to_csv(peer_stats_path, index=False)
    
    # 14. Generate Multi-Dimensional Summary Table (general_anomalies_summary.csv)
    logger.info("Constructing multi-dimensional summary table across administrative hierarchies...")
    summary_rows = []
    
    # Helper to compute slice metrics
    def aggregate_slice(dim_type: str, dim_val: str, slice_df: pd.DataFrame) -> Dict[str, Any]:
        n = len(slice_df)
        if n == 0:
            return {}
        anom_n = int((slice_df["anomaly_count"] > 0).sum())
        crit_n = int((slice_df["general_anomaly_tier"] == "CRITICAL_ANOMALY_REVIEW").sum())
        high_n = int((slice_df["general_anomaly_tier"] == "HIGH_ANOMALY_REVIEW").sum())
        med_n = int((slice_df["general_anomaly_tier"] == "MEDIUM_ANOMALY_REVIEW").sum())
        low_n = int((slice_df["general_anomaly_tier"] == "LOW_ANOMALY_REVIEW").sum())
        std_n = int((slice_df["general_anomaly_tier"] == "STANDARD_PATTERN").sum())
        
        return {
            "dimension_type": dim_type,
            "dimension_value": str(dim_val),
            "total_works": n,
            "anomalous_works_count": anom_n,
            "anomalous_works_pct": round(anom_n / n * 100.0, 2),
            "mean_anomaly_score": round(float(slice_df["general_anomaly_score"].mean()), 2),
            "median_anomaly_score": round(float(slice_df["general_anomaly_score"].median()), 2),
            "critical_review_count": crit_n,
            "high_review_count": high_n,
            "medium_review_count": med_n,
            "low_review_count": low_n,
            "standard_pattern_count": std_n,
            "temporal_burst_works": int((slice_df["is_same_day_rec_burst"] | slice_df["is_same_day_sanc_burst"] | slice_df["is_same_day_comp_burst"]).sum()),
            "march_rush_works": int(slice_df["is_fiscal_march_rush"].sum()),
            "threshold_adjacent_works": int(slice_df["is_threshold_adjacent_sanction"].sum()),
            "round_lump_sum_works": int(slice_df["is_round_lump_sum_sanction"].sum()),
            "peer_amount_outlier_works": int(slice_df["is_peer_amount_outlier_p95"].sum()),
            "completed_without_date_works": int(slice_df["is_completed_without_date"].sum()),
            "dominant_category_works": int(slice_df["is_dominant_category_district"].sum())
        }
        
    # National Total
    summary_rows.append(aggregate_slice("NATIONAL", "ALL_INDIA", df_work_output))
    
    # By General Anomaly Tier
    for tier in GENERAL_ANOMALY_TIERS:
        t_df = df_work_output[df_work_output["general_anomaly_tier"] == tier]
        if len(t_df) > 0:
            summary_rows.append(aggregate_slice("ANOMALY_TIER", tier, t_df))
            
    # By Chamber
    for chamber, grp in df_work_output.groupby("chamber"):
        summary_rows.append(aggregate_slice("CHAMBER", chamber, grp))
        
    # By Work Category
    for cat, grp in df_work_output.groupby("work_category"):
        summary_rows.append(aggregate_slice("WORK_CATEGORY", cat, grp))
        
    # By State
    for st, grp in df_work_output.groupby("state"):
        summary_rows.append(aggregate_slice("STATE", st, grp))
        
    # By Top 20 Districts by work count
    top_districts = df_work_output["district"].value_counts().head(20).index
    for dist in top_districts:
        d_df = df_work_output[df_work_output["district"] == dist]
        summary_rows.append(aggregate_slice("DISTRICT_TOP20", dist, d_df))
        
    df_summary = pd.DataFrame(summary_rows)
    summary_output_path = os.path.join(out_dir, "general_anomalies_summary.csv")
    logger.info(f"Writing summary table ({len(df_summary):,} rows) to: {summary_output_path}")
    df_summary.to_csv(summary_output_path, index=False)
    
    # 15. Validation Suite & Anomaly Examples
    logger.info("Executing comprehensive automated validation checks (13 points)...")
    val_report, df_examples = run_general_anomaly_validation(
        df_works_output=df_work_output,
        df_peer_stats=df_peer_stats,
        df_master=df_works,
        raw_data_dir=raw_dir,
        project_dir=project_dir
    )
    
    # Save Validation JSON
    val_path = os.path.join(out_dir, "general_anomaly_validation.json")
    with open(val_path, "w", encoding="utf-8") as f:
        json.dump(val_report, f, indent=2)
    logger.info(f"Validation report saved to: {val_path}")
    
    # Save Anomaly Examples CSV
    examples_path = os.path.join(out_dir, "anomaly_examples.csv")
    df_examples.to_csv(examples_path, index=False)
    logger.info(f"Anomaly examples table ({len(df_examples)} cases) saved to: {examples_path}")
    
    all_ok = val_report.get("all_checks_passed", False)
    logger.info(f"Validation Status: {'SUCCESS (ALL PASS)' if all_ok else 'ATTENTION (SOME CHECKS FAILED)'}")
    
    logger.info("====================================================================")
    logger.info("PHASE 3E PIPELINE COMPLETE")
    logger.info("====================================================================")
    
    return {
        "status": "SUCCESS" if all_ok else "PARTIAL",
        "validation_passed": all_ok,
        "files_generated": {
            "work_analysis": work_output_path,
            "peer_statistics": peer_stats_path,
            "summary_table": summary_output_path,
            "validation_report": val_path,
            "anomaly_examples": examples_path
        },
        "census": {
            "total_works": len(df_work_output),
            "tier_distribution": val_report["audit_details"]["tier_distribution"],
            "leakage_distribution": val_report["audit_details"]["leakage_tier_distribution"],
            "peer_groups_count": len(df_peer_stats),
            "works_with_anomalies": int((df_work_output["anomaly_count"] > 0).sum())
        }
    }
