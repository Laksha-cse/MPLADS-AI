"""
Master Pipeline Orchestrator for Phase 3G
SIH26102 — Problem Statement SIH26102

Explainable Alert Generation and Decision-Support Layer Pipeline.
Executes signal ingestion, alert classification, evidence extraction,
narrative generation, action recommendation, priority ranking,
deduplication, summary generation, and 20-point validation.
"""

import os
import json
import logging
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, Any, Tuple

from .constants import (
    SNAPSHOT_DATE,
    ACTION_METADATA
)
from .alert_rules import apply_alert_classification
from .evidence_builder import build_alert_evidence_records
from .explanation_builder import build_alert_narratives
from .action_recommender import generate_all_actions
from .priority import assign_review_priority, extract_priority_alert_queue
from .deduplication import consolidate_and_deduplicate_alerts
from .validation import run_20_point_validation_suite, generate_representative_examples

from src.risk_scoring.signal_extractor import extract_all_signals

logger = logging.getLogger("Phase3G_Pipeline")


def run_phase_3g_pipeline(
    project_dir: str = r"D:\MPLADS_SIH\project"
) -> Dict[str, Any]:
    """
    Executes the complete end-to-end Phase 3G Alert Generation Pipeline.
    
    Returns:
        results: Dictionary of pipeline execution metrics and validation status.
    """
    logger.info("================================================================================")
    logger.info("STARTING PHASE 3G — EXPLAINABLE ALERT GENERATION & DECISION-SUPPORT LAYER")
    logger.info("================================================================================")
    
    data_dir = os.path.join(project_dir, "data")
    alerts_dir = os.path.join(data_dir, "alerts")
    os.makedirs(alerts_dir, exist_ok=True)
    
    # -------------------------------------------------------------
    # 1. Ingest Scored Works from Phase 3F
    # -------------------------------------------------------------
    risk_scored_path = os.path.join(data_dir, "risk_scoring", "risk_scored_works.csv")
    logger.info(f"Loading Phase 3F authoritative risk-scored census from {risk_scored_path}...")
    df_scored = pd.read_csv(risk_scored_path, low_memory=False)
    # Ensure work_id is never NaN by populating with surrogate_work_id where missing
    df_scored["work_id"] = df_scored["work_id"].fillna(df_scored["surrogate_work_id"])
    total_scored_works = len(df_scored)
    logger.info(f"Loaded {total_scored_works:,} scored works.")
    
    # Ingest unified signal data for granular evidence extraction
    logger.info("Extracting unified multi-phase analytical signals for evidence builder...")
    df_unified, extract_summary = extract_all_signals(project_dir)
    df_unified["work_id"] = df_unified["work_id"].fillna(df_unified["surrogate_work_id"])
    
    # -------------------------------------------------------------
    # 2. Separate Sufficient Evidence Works vs Insufficient Evidence Queue
    # -------------------------------------------------------------
    insufficient_mask = df_scored["risk_tier"] == "INSUFFICIENT_EVIDENCE"
    df_insufficient_raw = df_scored[insufficient_mask].copy().reset_index(drop=True)
    df_alert_candidates = df_scored[~insufficient_mask].copy().reset_index(drop=True)
    
    logger.info(f"Census split: {len(df_alert_candidates):,} works for alert generation, "
                f"{len(df_insufficient_raw):,} works for insufficient evidence queue.")
    
    # -------------------------------------------------------------
    # 3. Generate Alert IDs and Classify Alerts
    # -------------------------------------------------------------
    # Deterministic alert ID: ALT_000001, ALT_000002, ...
    alert_ids = [f"ALT_{i+1:06d}" for i in range(len(df_alert_candidates))]
    df_alert_candidates["alert_id"] = alert_ids
    
    # Apply deterministic alert rules
    df_classified = apply_alert_classification(df_alert_candidates)
    df_alert_candidates["alert_type"] = df_classified["alert_type"]
    df_alert_candidates["alert_severity"] = df_classified["alert_severity"]
    df_alert_candidates["temporal_status"] = df_classified["temporal_status"]
    
    # Align column names to Step 3 specification
    df_alert_candidates["risk_score"] = df_alert_candidates["composite_risk_score"]
    df_alert_candidates["evidence_coverage"] = df_alert_candidates["evidence_coverage_score"]
    df_alert_candidates["primary_driver"] = df_alert_candidates["primary_risk_driver"]
    df_alert_candidates["secondary_drivers"] = df_alert_candidates["secondary_risk_driver"]
    df_alert_candidates["evidence_family"] = df_alert_candidates["evidence_families_triggered"]
    df_alert_candidates["evidence_description"] = df_alert_candidates["risk_explanation"]
    df_alert_candidates["source_phase"] = "Phase 3F"
    df_alert_candidates["generated_at"] = SNAPSHOT_DATE
    
    # -------------------------------------------------------------
    # 4. Generate Explainable Narratives
    # -------------------------------------------------------------
    df_narratives = build_alert_narratives(df_alert_candidates)
    df_alert_candidates["alert_summary"] = df_narratives["alert_summary"]
    df_alert_candidates["why_flagged"] = df_narratives["why_flagged"]
    df_alert_candidates["evidence_explanation"] = df_narratives["evidence_explanation"]
    
    # -------------------------------------------------------------
    # 5. Generate Administrative Actions (Itemized & Synthesized)
    # -------------------------------------------------------------
    df_actions, s_actions = generate_all_actions(df_alert_candidates)
    df_alert_candidates["recommended_action"] = s_actions
    
    # -------------------------------------------------------------
    # 6. Build Granular Itemized Evidence Ledger
    # -------------------------------------------------------------
    df_evidence, evidence_summary = build_alert_evidence_records(df_alert_candidates, df_unified)
    
    # -------------------------------------------------------------
    # 7. Deduplicate & Validate Relational Integrity
    # -------------------------------------------------------------
    df_master_clean, dedup_metrics = consolidate_and_deduplicate_alerts(
        df_alert_candidates, df_evidence, df_actions
    )
    
    # -------------------------------------------------------------
    # 8. Deterministic Review Priority Assignment
    # -------------------------------------------------------------
    df_prioritized = assign_review_priority(df_master_clean)
    
    # Reorder columns cleanly for alerts_master.csv
    master_cols = [
        "alert_id", "work_id", "chamber", "state", "district", "constituency", "mp_name",
        "risk_score", "risk_tier", "evidence_coverage", "alert_severity", "alert_type",
        "primary_driver", "secondary_drivers", "evidence_family", "evidence_description",
        "temporal_status", "recommended_action", "review_priority", "priority_rank",
        "alert_summary", "why_flagged", "evidence_explanation", "retrospective_flag",
        "independent_high_signal_family_count", "cross_signal_escalation_flag",
        "source_phase", "generated_at"
    ]
    # Keep extra contextual columns if present
    for extra in ["work_category", "work_title", "lifecycle_stage", "current_work_status"]:
        if extra in df_prioritized.columns and extra not in master_cols:
            master_cols.append(extra)
            
    df_alerts_master = df_prioritized[[c for c in master_cols if c in df_prioritized.columns]].copy()
    
    # -------------------------------------------------------------
    # 9. Extract Priority Review Queue (Top 500 Actionable Alerts)
    # -------------------------------------------------------------
    df_priority_queue = extract_priority_alert_queue(df_alerts_master, top_n=500)
    
    # -------------------------------------------------------------
    # 10. Construct Insufficient Evidence Queue
    # -------------------------------------------------------------
    df_insufficient = df_insufficient_raw.copy()
    df_insufficient["temporal_status"] = "Concurrent monitoring evidence — observable during project execution"
    df_insufficient["recommended_review_action"] = (
        "INSUFFICIENT_DATA_FOR_ASSESSMENT: " + 
        ACTION_METADATA["INSUFFICIENT_DATA_FOR_ASSESSMENT"]["description"]
    )
    df_insufficient["why_flagged"] = "Available public snapshot does not contain sufficient observable evidence for reliable risk assessment."
    df_insufficient["review_priority"] = "P7_INSUFFICIENT_EVIDENCE"
    df_insufficient["source_phase"] = "Phase 3F"
    df_insufficient["generated_at"] = SNAPSHOT_DATE
    
    insufficient_cols = [
        "work_id", "chamber", "state", "district", "constituency", "mp_name",
        "work_category", "work_title", "lifecycle_stage", "current_work_status",
        "composite_risk_score", "risk_tier", "evidence_coverage_score",
        "temporal_status", "recommended_review_action", "why_flagged",
        "review_priority", "source_phase", "generated_at"
    ]
    df_insufficient_out = df_insufficient[[c for c in insufficient_cols if c in df_insufficient.columns]].copy()
    
    # -------------------------------------------------------------
    # 11. Aggregate Summary Tables
    # -------------------------------------------------------------
    logger.info("Computing aggregation summaries across alerts, tiers, states, and districts...")
    
    # Summary 1: alert_summary.csv (by Alert Type and Severity)
    summary_grouped = df_alerts_master.groupby(["alert_type", "alert_severity"]).agg(
        alert_count=("alert_id", "count"),
        mean_risk_score=("risk_score", "mean"),
        min_risk_score=("risk_score", "min"),
        max_risk_score=("risk_score", "max")
    ).reset_index()
    summary_grouped["pct_of_alerts"] = (summary_grouped["alert_count"] / len(df_alerts_master) * 100).round(2)
    summary_grouped["mean_risk_score"] = summary_grouped["mean_risk_score"].round(2)
    df_alert_summary = summary_grouped.sort_values(by=["alert_count"], ascending=False).reset_index(drop=True)
    
    # Summary 2: alert_tier_summary.csv (by Risk Tier and Severity)
    tier_grouped = df_alerts_master.groupby(["risk_tier", "alert_severity"]).agg(
        work_count=("alert_id", "count"),
        mean_risk_score=("risk_score", "mean")
    ).reset_index()
    tier_grouped["pct_of_total_scored"] = (tier_grouped["work_count"] / total_scored_works * 100).round(2)
    tier_grouped["mean_risk_score"] = tier_grouped["mean_risk_score"].round(2)
    
    # Add insufficient evidence row to tier summary
    insufficient_row = pd.DataFrame([{
        "risk_tier": "INSUFFICIENT_EVIDENCE",
        "alert_severity": "INSUFFICIENT_EVIDENCE",
        "work_count": len(df_insufficient_out),
        "pct_of_total_scored": round(len(df_insufficient_out) / total_scored_works * 100, 2),
        "mean_risk_score": round(df_insufficient_out["composite_risk_score"].mean(), 2)
    }])
    df_tier_summary = pd.concat([tier_grouped, insufficient_row], ignore_index=True)
    
    # Summary 3: alert_state_summary.csv
    # Ingest total scored count per state
    state_total_counts = df_scored.groupby("state")["work_id"].count().to_dict()
    state_insufficient_counts = df_insufficient.groupby("state")["work_id"].count().to_dict()
    
    state_grouped = df_alerts_master.groupby("state").agg(
        total_alerts=("alert_id", "count"),
        critical_alerts=("alert_severity", lambda s: (s == "CRITICAL_ALERT").sum()),
        high_alerts=("alert_severity", lambda s: (s == "HIGH_ALERT").sum()),
        medium_alerts=("alert_severity", lambda s: (s == "MEDIUM_ALERT").sum()),
        low_alerts=("alert_severity", lambda s: (s == "LOW_ALERT").sum()),
        informational_alerts=("alert_severity", lambda s: (s == "INFORMATIONAL").sum()),
        multi_signal_alerts=("alert_type", lambda t: (t == "MULTI_SIGNAL_ALERT").sum()),
        mean_risk_score=("risk_score", "mean")
    ).reset_index()
    
    state_grouped["total_scored_works"] = state_grouped["state"].map(state_total_counts).fillna(0).astype(int)
    state_grouped["insufficient_evidence_count"] = state_grouped["state"].map(state_insufficient_counts).fillna(0).astype(int)
    state_grouped["mean_risk_score"] = state_grouped["mean_risk_score"].round(2)
    df_state_summary = state_grouped.sort_values(by=["critical_alerts", "high_alerts"], ascending=[False, False]).reset_index(drop=True)
    
    # Summary 4: alert_district_summary.csv
    dist_total_counts = df_scored.groupby(["state", "district"])["work_id"].count().to_dict()
    dist_insufficient_counts = df_insufficient.groupby(["state", "district"])["work_id"].count().to_dict()
    
    dist_grouped = df_alerts_master.groupby(["state", "district"]).agg(
        total_alerts=("alert_id", "count"),
        critical_alerts=("alert_severity", lambda s: (s == "CRITICAL_ALERT").sum()),
        high_alerts=("alert_severity", lambda s: (s == "HIGH_ALERT").sum()),
        medium_alerts=("alert_severity", lambda s: (s == "MEDIUM_ALERT").sum()),
        low_alerts=("alert_severity", lambda s: (s == "LOW_ALERT").sum()),
        informational_alerts=("alert_severity", lambda s: (s == "INFORMATIONAL").sum()),
        multi_signal_alerts=("alert_type", lambda t: (t == "MULTI_SIGNAL_ALERT").sum()),
        mean_risk_score=("risk_score", "mean")
    ).reset_index()
    
    dist_tuples = list(zip(dist_grouped["state"], dist_grouped["district"]))
    dist_grouped["total_scored_works"] = [dist_total_counts.get(t, 0) for t in dist_tuples]
    dist_grouped["insufficient_evidence_count"] = [dist_insufficient_counts.get(t, 0) for t in dist_tuples]
    dist_grouped["mean_risk_score"] = dist_grouped["mean_risk_score"].round(2)
    df_district_summary = dist_grouped.sort_values(by=["critical_alerts", "high_alerts"], ascending=[False, False]).reset_index(drop=True)
    
    # -------------------------------------------------------------
    # 12. Generate Representative Alert Examples
    # -------------------------------------------------------------
    df_examples = generate_representative_examples(df_alerts_master, df_insufficient_out)
    
    # -------------------------------------------------------------
    # 13. Run 20-Point Quality Assurance & Validation Suite
    # -------------------------------------------------------------
    clean_works_path = os.path.join(data_dir, "clean", "works_master.csv")
    raw_data_dir = os.path.join(r"D:\MPLADS_SIH\datasets")
    
    validation_report, all_passed = run_20_point_validation_suite(
        df_master_alerts=df_alerts_master,
        df_evidence=df_evidence,
        df_actions=df_actions,
        df_insufficient=df_insufficient_out,
        df_scored_source=df_scored,
        clean_works_path=clean_works_path,
        raw_data_dir=raw_data_dir
    )
    
    # -------------------------------------------------------------
    # 14. Serialize All Output Tables to disk
    # -------------------------------------------------------------
    logger.info("Persisting all Phase 3G datasets and audit artifacts...")
    
    p_master = os.path.join(alerts_dir, "alerts_master.csv")
    p_evidence = os.path.join(alerts_dir, "alert_evidence.csv")
    p_actions = os.path.join(alerts_dir, "alert_actions.csv")
    p_summary = os.path.join(alerts_dir, "alert_summary.csv")
    p_state = os.path.join(alerts_dir, "alert_state_summary.csv")
    p_district = os.path.join(alerts_dir, "alert_district_summary.csv")
    p_tier = os.path.join(alerts_dir, "alert_tier_summary.csv")
    p_queue = os.path.join(alerts_dir, "priority_alert_queue.csv")
    p_insufficient = os.path.join(alerts_dir, "insufficient_evidence_queue.csv")
    p_examples = os.path.join(alerts_dir, "alert_examples.csv")
    p_validation = os.path.join(alerts_dir, "alert_validation.json")
    
    df_alerts_master.to_csv(p_master, index=False)
    df_evidence.to_csv(p_evidence, index=False)
    df_actions.to_csv(p_actions, index=False)
    df_alert_summary.to_csv(p_summary, index=False)
    df_state_summary.to_csv(p_state, index=False)
    df_district_summary.to_csv(p_district, index=False)
    df_tier_summary.to_csv(p_tier, index=False)
    df_priority_queue.to_csv(p_queue, index=False)
    df_insufficient_out.to_csv(p_insufficient, index=False)
    df_examples.to_csv(p_examples, index=False)
    
    with open(p_validation, "w", encoding="utf-8") as f:
        json.dump(validation_report, f, indent=2)
        
    logger.info("All 11 data files successfully serialized to data/alerts/.")
    
    # -------------------------------------------------------------
    # 15. Compile Completion Summary
    # -------------------------------------------------------------
    sev_counts = df_alerts_master["alert_severity"].value_counts().to_dict()
    type_counts = df_alerts_master["alert_type"].value_counts().to_dict()
    
    results = {
        "status": "SUCCESS" if all_passed else "VALIDATION_FAILED",
        "total_scored_works": total_scored_works,
        "master_alerts_count": len(df_alerts_master),
        "insufficient_evidence_count": len(df_insufficient_out),
        "itemized_evidence_records": len(df_evidence),
        "itemized_action_records": len(df_actions),
        "priority_queue_count": len(df_priority_queue),
        "severity_distribution": sev_counts,
        "type_distribution": type_counts,
        "multi_signal_count": int((df_alerts_master["alert_type"] == "MULTI_SIGNAL_ALERT").sum()),
        "validation_passed": validation_report["passed_checks"],
        "validation_total": validation_report["total_checks"],
        "files_created": [
            p_master, p_evidence, p_actions, p_summary, p_state,
            p_district, p_tier, p_queue, p_insufficient, p_examples, p_validation
        ]
    }
    
    logger.info("================================================================================")
    logger.info("PHASE 3G EXECUTION COMPLETED SUCCESSFULLY")
    logger.info(f"Master Alerts: {results['master_alerts_count']:,} | Insufficient: {results['insufficient_evidence_count']:,}")
    logger.info(f"Evidence Records: {results['itemized_evidence_records']:,} | Actions: {results['itemized_action_records']:,}")
    logger.info(f"Validation Checks Passed: {results['validation_passed']}/{results['validation_total']}")
    logger.info("================================================================================")
    
    return results
