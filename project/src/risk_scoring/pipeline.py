"""
Master Pipeline Orchestrator for Phase 3F Composite Risk Engine
SIH26102 — Problem Statement SIH26102

Coordinates end-to-end composite risk scoring:
1. Signal extraction across Phases 3B, 3C, 3D, and 3E
2. Common-scale signal normalization [0, 100]
3. Coverage-aware composite score calculation and multi-signal escalation
4. Generation of final work-level output (risk_scored_works.csv)
5. Generation of summary tables (tier, signal, state, district summaries)
6. Prioritized operational review queue (priority_review_queue.csv)
7. Sensitivity analysis across weight regimes (risk_sensitivity_analysis.csv)
8. Feature lineage and leakage audit registry (risk_feature_lineage.csv)
9. Automated 16-point validation suite and audit examples
"""

import os
import json
import logging
import pandas as pd
import numpy as np
from typing import Dict, Any

from .constants import DEFAULT_PRIORITY_QUEUE_SIZE
from .signal_extractor import extract_all_signals
from .normalization import normalize_all_signals
from .composite_engine import compute_composite_risk
from .sensitivity_analysis import run_sensitivity_analysis
from .lineage_audit import generate_feature_lineage
from .validation import run_risk_scoring_validation

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("Phase3F_Pipeline")


def run_composite_risk_pipeline(
    project_dir: str = r"D:\MPLADS_SIH\project",
    raw_dir: str = r"D:\MPLADS_SIH\datasets"
) -> Dict[str, Any]:
    """
    Executes the entire Phase 3F Composite Risk Scoring Pipeline.
    
    Returns:
        results: Dictionary containing execution status, file paths, and census metrics
    """
    logger.info("====================================================================")
    logger.info("STARTING PHASE 3F: COMPOSITE RISK SCORING PIPELINE")
    logger.info("====================================================================")
    
    out_dir = os.path.join(project_dir, "data", "risk_scoring")
    os.makedirs(out_dir, exist_ok=True)
    
    # 1. Signal Extraction
    df_unified, summary_ext = extract_all_signals(project_dir=project_dir)
    
    # 2. Signal Normalization
    df_norm, summary_norm = normalize_all_signals(df_unified)
    
    # 3. Composite Risk Engine
    df_composite, summary_comp = compute_composite_risk(df_unified, df_norm)
    
    # 4. Construct Master Work-Level Output (risk_scored_works.csv)
    logger.info("Assembling master work-level table (risk_scored_works.csv)...")
    
    # Descriptive qualitative signal labels for transparency
    del_sig_desc = df_unified['delay_triage_priority'].fillna('UNOBSERVED_PROGRESS')
    fin_sig_desc = df_unified['work_financial_triage_tier'].fillna('UNOBSERVED_FINANCIALS')
    dup_sig_desc = df_unified['highest_similarity_tier'].fillna('NO_SIMILARITY')
    gen_sig_desc = df_unified['general_anomaly_tier'].fillna('STANDARD_PATTERN')
    
    work_output_cols = {
        # Identifiers & Traceability
        "work_id": df_unified["work_id"],
        "surrogate_work_id": df_unified.get("surrogate_work_id", np.nan),
        "work_id_status": df_unified.get("work_id_status", "FORMAL_SANCTION"),
        "chamber": df_unified.get("chamber", "Unknown"),
        "state": df_unified.get("state", "Unknown"),
        "district": df_unified.get("district", "Unknown"),
        "constituency": df_unified.get("constituency", "Unknown"),
        "mp_name": df_unified.get("mp_name", "Unknown"),
        "authority_designation": df_unified.get("authority_designation", df_unified.get("raw_ida", "Unknown")),
        "work_category": df_unified.get("work_category", "Normal/Others"),
        "work_title": df_unified.get("work_title", ""),
        "lifecycle_stage": df_unified.get("current_lifecycle_stage", df_unified.get("lifecycle_availability_stage", "PROPOSAL")),
        "current_work_status": df_unified.get("current_work_status", "Unknown"),
        
        # Raw Qualitative Signal Indicators
        "delay_signal": del_sig_desc,
        "financial_signal": fin_sig_desc,
        "duplicate_signal": dup_sig_desc,
        "general_anomaly_signal": gen_sig_desc,
        
        # Normalized Continuous Scores [0, 100]
        "normalized_delay_score": df_norm["normalized_delay_score"],
        "normalized_financial_score": df_norm["normalized_financial_score"],
        "normalized_duplicate_score": df_norm["normalized_duplicate_score"],
        "normalized_general_score": df_norm["normalized_general_score"],
        
        # Observability & Evidence Coverage
        "observable_delay_signal": df_unified["observable_delay_signal"].astype(int),
        "observable_financial_signal": df_unified["observable_financial_signal"].astype(int),
        "observable_duplicate_signal": df_unified["observable_duplicate_signal"].astype(int),
        "observable_general_signal": df_unified["observable_general_signal"].astype(int),
        "evidence_family_count": df_composite["evidence_family_count"],
        "evidence_coverage_score": df_composite["evidence_coverage_score"],
        
        # Multi-Signal Escalation Metrics
        "independent_high_signal_family_count": df_composite["independent_high_signal_family_count"],
        "cross_signal_escalation_flag": df_composite["cross_signal_escalation_flag"],
        
        # Final Composite Scoring & Prioritization
        "composite_risk_score": df_composite["composite_risk_score"],
        "risk_tier": df_composite["risk_tier"],
        "primary_risk_driver": df_composite["primary_risk_driver"],
        "secondary_risk_driver": df_composite["secondary_risk_driver"],
        "evidence_families_triggered": df_composite["evidence_families_triggered"],
        "risk_explanation": df_composite["risk_explanation"],
        "recommended_review_action": df_composite["recommended_review_action"],
        
        # Governance & Leakage Controls
        "retrospective_flag": df_unified.get("is_retrospective_signal", 0).fillna(0).astype(int),
        "leakage_tier": df_unified.get("leakage_tier", "TIER_1_PROPOSAL")
    }
    
    df_scored_works = pd.DataFrame(work_output_cols, index=df_unified.index)
    scored_works_path = os.path.join(out_dir, "risk_scored_works.csv")
    df_scored_works.to_csv(scored_works_path, index=False)
    logger.info(f"Saved master work-level risk scores ({len(df_scored_works):,} rows) to: {scored_works_path}")
    
    # 5. Risk Tier Summary Table (risk_tier_summary.csv)
    tier_rows = []
    n_tot = len(df_scored_works)
    for tier_name, grp in df_scored_works.groupby("risk_tier"):
        s = grp["composite_risk_score"]
        tier_rows.append({
            "tier": tier_name,
            "work_count": len(grp),
            "percentage": round(len(grp) / n_tot * 100.0, 2),
            "mean_score": round(float(s.mean()), 2),
            "median_score": round(float(s.median()), 2),
            "min_score": round(float(s.min()), 2),
            "max_score": round(float(s.max()), 2),
            "mean_evidence_coverage": round(float(grp["evidence_coverage_score"].mean()), 2),
            "cross_escalated_count": int(grp["cross_signal_escalation_flag"].sum())
        })
    df_tier_summary = pd.DataFrame(tier_rows).sort_values("mean_score", ascending=False)
    tier_summary_path = os.path.join(out_dir, "risk_tier_summary.csv")
    df_tier_summary.to_csv(tier_summary_path, index=False)
    logger.info(f"Saved tier summary to: {tier_summary_path}")
    
    # 6. Risk Signal Summary Table (risk_signal_summary.csv)
    signal_rows = [
        {
            "signal_family": "LIFECYCLE_DELAY",
            "source_phase": "Phase 3B",
            "base_weight": 0.25,
            "observable_works": int(df_scored_works["observable_delay_signal"].sum()),
            "observable_pct": round(df_scored_works["observable_delay_signal"].sum() / n_tot * 100.0, 2),
            "mean_normalized_score": round(float(df_scored_works["normalized_delay_score"].dropna().mean()), 2),
            "high_strength_cases": int((df_scored_works["normalized_delay_score"] >= 60.0).sum()),
            "primary_driver_count": int((df_scored_works["primary_risk_driver"] == "DELAY").sum())
        },
        {
            "signal_family": "FINANCIAL_TRANSACTION",
            "source_phase": "Phase 3C",
            "base_weight": 0.30,
            "observable_works": int(df_scored_works["observable_financial_signal"].sum()),
            "observable_pct": round(df_scored_works["observable_financial_signal"].sum() / n_tot * 100.0, 2),
            "mean_normalized_score": round(float(df_scored_works["normalized_financial_score"].dropna().mean()), 2),
            "high_strength_cases": int((df_scored_works["normalized_financial_score"] >= 40.0).sum()),
            "primary_driver_count": int((df_scored_works["primary_risk_driver"] == "FINANCIAL").sum())
        },
        {
            "signal_family": "SIMILAR_WORK",
            "source_phase": "Phase 3D",
            "base_weight": 0.20,
            "observable_works": int(df_scored_works["observable_duplicate_signal"].sum()),
            "observable_pct": round(df_scored_works["observable_duplicate_signal"].sum() / n_tot * 100.0, 2),
            "mean_normalized_score": round(float(df_scored_works["normalized_duplicate_score"].dropna().mean()), 2),
            "high_strength_cases": int((df_scored_works["normalized_duplicate_score"] >= 60.0).sum()),
            "primary_driver_count": int((df_scored_works["primary_risk_driver"] == "DUPLICATE").sum())
        },
        {
            "signal_family": "GENERAL_OPERATIONAL",
            "source_phase": "Phase 3E",
            "base_weight": 0.25,
            "observable_works": int(df_scored_works["observable_general_signal"].sum()),
            "observable_pct": round(df_scored_works["observable_general_signal"].sum() / n_tot * 100.0, 2),
            "mean_normalized_score": round(float(df_scored_works["normalized_general_score"].dropna().mean()), 2),
            "high_strength_cases": int((df_scored_works["normalized_general_score"] >= 50.0).sum()),
            "primary_driver_count": int((df_scored_works["primary_risk_driver"] == "GENERAL").sum())
        }
    ]
    df_signal_summary = pd.DataFrame(signal_rows)
    signal_summary_path = os.path.join(out_dir, "risk_signal_summary.csv")
    df_signal_summary.to_csv(signal_summary_path, index=False)
    logger.info(f"Saved signal summary to: {signal_summary_path}")
    
    # 7. State Summary (risk_state_summary.csv)
    state_rows = []
    for st, grp in df_scored_works.groupby("state"):
        s = grp["composite_risk_score"]
        state_rows.append({
            "state": st,
            "total_works": len(grp),
            "critical_review_count": int((grp["risk_tier"] == "CRITICAL_REVIEW").sum()),
            "high_review_count": int((grp["risk_tier"] == "HIGH_REVIEW").sum()),
            "medium_review_count": int((grp["risk_tier"] == "MEDIUM_REVIEW").sum()),
            "low_review_count": int((grp["risk_tier"] == "LOW_REVIEW").sum()),
            "standard_review_count": int((grp["risk_tier"] == "STANDARD_REVIEW").sum()),
            "insufficient_evidence_count": int((grp["risk_tier"] == "INSUFFICIENT_EVIDENCE").sum()),
            "mean_risk_score": round(float(s.mean()), 2),
            "median_risk_score": round(float(s.median()), 2),
            "max_risk_score": round(float(s.max()), 2),
            "cross_signal_escalated_count": int(grp["cross_signal_escalation_flag"].sum())
        })
    df_state_summary = pd.DataFrame(state_rows).sort_values("critical_review_count", ascending=False)
    state_summary_path = os.path.join(out_dir, "risk_state_summary.csv")
    df_state_summary.to_csv(state_summary_path, index=False)
    logger.info(f"Saved state summary ({len(df_state_summary)} states) to: {state_summary_path}")
    
    # 8. District Summary (risk_district_summary.csv)
    dist_rows = []
    for (st, dt), grp in df_scored_works.groupby(["state", "district"]):
        s = grp["composite_risk_score"]
        dist_rows.append({
            "state": st,
            "district": dt,
            "total_works": len(grp),
            "critical_review_count": int((grp["risk_tier"] == "CRITICAL_REVIEW").sum()),
            "high_review_count": int((grp["risk_tier"] == "HIGH_REVIEW").sum()),
            "medium_review_count": int((grp["risk_tier"] == "MEDIUM_REVIEW").sum()),
            "low_review_count": int((grp["risk_tier"] == "LOW_REVIEW").sum()),
            "mean_risk_score": round(float(s.mean()), 2),
            "max_risk_score": round(float(s.max()), 2),
            "cross_signal_escalated_count": int(grp["cross_signal_escalation_flag"].sum())
        })
    df_dist_summary = pd.DataFrame(dist_rows).sort_values(["critical_review_count", "high_review_count"], ascending=False)
    dist_summary_path = os.path.join(out_dir, "risk_district_summary.csv")
    df_dist_summary.to_csv(dist_summary_path, index=False)
    logger.info(f"Saved district summary ({len(df_dist_summary)} districts) to: {dist_summary_path}")
    
    # 9. Priority Review Queue (priority_review_queue.csv)
    # Ranked top 500 actionable audit candidates
    df_queue = df_scored_works.sort_values(
        by=["composite_risk_score", "independent_high_signal_family_count", "evidence_coverage_score"],
        ascending=[False, False, False]
    ).head(DEFAULT_PRIORITY_QUEUE_SIZE).copy()
    
    df_queue.insert(0, "review_rank", range(1, len(df_queue) + 1))
    queue_cols = [
        "review_rank", "work_id", "state", "district", "mp_name", "work_category",
        "composite_risk_score", "risk_tier", "primary_risk_driver", "secondary_risk_driver",
        "evidence_family_count", "evidence_coverage_score", "independent_high_signal_family_count",
        "cross_signal_escalation_flag", "risk_explanation", "recommended_review_action"
    ]
    df_priority_queue = df_queue[queue_cols].copy()
    queue_path = os.path.join(out_dir, "priority_review_queue.csv")
    df_priority_queue.to_csv(queue_path, index=False)
    logger.info(f"Saved Priority Review Queue ({len(df_priority_queue)} candidates) to: {queue_path}")
    
    # 10. Sensitivity Analysis
    df_sensitivity, summary_sens = run_sensitivity_analysis(
        df_raw=df_unified,
        df_norm=df_norm,
        baseline_scores=df_scored_works["composite_risk_score"]
    )
    sensitivity_path = os.path.join(out_dir, "risk_sensitivity_analysis.csv")
    df_sensitivity.to_csv(sensitivity_path, index=False)
    logger.info(f"Saved sensitivity analysis to: {sensitivity_path}")
    
    # 11. Feature Lineage & Leakage Audit Registry
    df_lineage, summary_lineage = generate_feature_lineage()
    lineage_path = os.path.join(out_dir, "risk_feature_lineage.csv")
    df_lineage.to_csv(lineage_path, index=False)
    logger.info(f"Saved feature lineage registry to: {lineage_path}")
    
    # 12. Automated 16-Point Validation Suite
    val_report, df_examples = run_risk_scoring_validation(
        df_scored=df_scored_works,
        df_master=df_unified,
        raw_data_dir=raw_dir,
        project_dir=project_dir
    )
    val_path = os.path.join(out_dir, "risk_scoring_validation.json")
    with open(val_path, "w", encoding="utf-8") as f:
        json.dump(val_report, f, indent=2)
    logger.info(f"Saved validation audit JSON to: {val_path}")
    
    examples_path = os.path.join(out_dir, "top_risk_examples.csv")
    df_examples.to_csv(examples_path, index=False)
    logger.info(f"Saved representative audit examples ({len(df_examples)} cases) to: {examples_path}")
    
    all_ok = val_report.get("all_checks_passed", False)
    logger.info(f"Validation Suite Status: {'SUCCESS (16/16 PASS)' if all_ok else 'ATTENTION (SOME CHECKS FAILED)'}")
    
    logger.info("====================================================================")
    logger.info("PHASE 3F COMPOSITE RISK SCORING PIPELINE COMPLETE")
    logger.info("====================================================================")
    
    return {
        "status": "SUCCESS" if all_ok else "PARTIAL",
        "validation_passed": all_ok,
        "files_generated": {
            "risk_scored_works": scored_works_path,
            "risk_tier_summary": tier_summary_path,
            "risk_signal_summary": signal_summary_path,
            "risk_state_summary": state_summary_path,
            "risk_district_summary": dist_summary_path,
            "priority_review_queue": queue_path,
            "risk_sensitivity_analysis": sensitivity_path,
            "risk_feature_lineage": lineage_path,
            "risk_scoring_validation": val_path,
            "top_risk_examples": examples_path
        },
        "census": {
            "total_works": len(df_scored_works),
            "tier_distribution": val_report["audit_details"]["tier_distribution"],
            "score_mean": summary_comp["score_mean"],
            "score_median": summary_comp["score_median"],
            "score_min": summary_comp["score_min"],
            "score_max": summary_comp["score_max"],
            "cross_signal_escalated_count": summary_comp["cross_signal_escalation_count"],
            "queue_size": len(df_priority_queue),
            "min_sensitivity_correlation": summary_sens["min_spearman_correlation"]
        }
    }
