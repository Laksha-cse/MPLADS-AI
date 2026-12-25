"""
Master Pipeline Orchestrator for Forensic Feature Engineering Layer
Coordinates extraction from clean datasets, feature transformations,
validation, metadata generation, and multi-format storage.
"""

import os
import json
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

from .lifecycle import engineer_lifecycle_features
from .financials import engineer_financial_features
from .context import engineer_context_features
from .traceability import engineer_traceability_features
from .expenditures import engineer_expenditure_features
from .aggregations import (
    engineer_district_ida_summary,
    engineer_mp_summary,
    engineer_vendor_summary
)
from .validate_features import validate_feature_datasets


def build_feature_metadata() -> Dict[str, Any]:
    """
    Constructs comprehensive metadata dictionary explaining all engineered features,
    their statistical formulation, source lineage, lifecycle availability tier, and target forensic task.
    """
    return {
        "metadata_version": "1.0",
        "reference_snapshot_date": "2026-08-27",
        "guideline_benchmarks": {
            "mospi_sanction_days": 75,
            "severe_sanction_delay_days": 180,
            "stale_payment_days": 90,
            "micro_amount_threshold_rupees": 100.0,
            "progress_mismatch_disbursement_ratio": 0.80
        },
        "lifecycle_availability_tiers": {
            "TIER_1_PROPOSAL": "Features available at initial recommendation/proposal submission (Pre-sanction inputs)",
            "TIER_2_SANCTION": "Features available at formal administrative sanction milestone",
            "TIER_3_EXECUTION": "Features generated dynamically during civil execution and phased contractor disbursements",
            "TIER_4_COMPLETION": "Outcome features generated exclusively at certified physical completion (Target variables for ML)"
        },
        "feature_definitions": {
            "days_recommend_to_sanction": {
                "tier": "TIER_2_SANCTION",
                "formula": "sanction_date - recommended_date (in days)",
                "sources": ["recommended_date", "sanction_date"],
                "target_task": "Administrative Delay & Bottleneck Analysis",
                "governance_type": "Data-derived continuous duration"
            },
            "sanction_delay_exceeds_75d": {
                "tier": "TIER_2_SANCTION",
                "formula": "1 if days_recommend_to_sanction > 75 else 0",
                "sources": ["recommended_date", "sanction_date"],
                "target_task": "Statutory Guideline Compliance Check",
                "governance_type": "MoSPI Policy Benchmark (Subject to district verification)"
            },
            "sanction_delay_exceeds_180d": {
                "tier": "TIER_2_SANCTION",
                "formula": "1 if days_recommend_to_sanction > 180 else 0",
                "sources": ["recommended_date", "sanction_date"],
                "target_task": "Severe Delay & Stagnation Alerting",
                "governance_type": "Data-derived extreme outlier indicator"
            },
            "days_sanction_to_completion": {
                "tier": "TIER_4_COMPLETION",
                "formula": "completion_date - sanction_date (in days)",
                "sources": ["sanction_date", "completion_date"],
                "target_task": "Execution Duration Target Variable / Historical Benchmarking",
                "governance_type": "Data-derived completion metric (Outcome variable)"
            },
            "peer_group_sanction_p90_days": {
                "tier": "TIER_2_SANCTION",
                "formula": "90th percentile of days_recommend_to_sanction grouped by (work_category, state)",
                "sources": ["work_category", "state", "days_recommend_to_sanction"],
                "target_task": "Non-Parametric Administrative Velocity Benchmark",
                "governance_type": "Statistical peer distribution"
            },
            "peer_group_completion_p90_days": {
                "tier": "TIER_2_SANCTION",
                "formula": "90th percentile of days_sanction_to_completion grouped by (work_category, state)",
                "sources": ["work_category", "state", "days_sanction_to_completion"],
                "target_task": "Non-Parametric Physical Duration Benchmark",
                "governance_type": "Statistical peer distribution"
            },
            "sanction_lag_peer_zscore": {
                "tier": "TIER_2_SANCTION",
                "formula": "(days_recommend_to_sanction - peer_mean) / peer_std",
                "sources": ["days_recommend_to_sanction", "work_category", "state"],
                "target_task": "Parametric Anomaly Detection",
                "governance_type": "Standardized peer Z-score"
            },
            "completion_duration_peer_zscore": {
                "tier": "TIER_4_COMPLETION",
                "formula": "(days_sanction_to_completion - peer_mean) / peer_std",
                "sources": ["days_sanction_to_completion", "work_category", "state"],
                "target_task": "Physical Execution Velocity Outlier Detection",
                "governance_type": "Standardized peer Z-score"
            },
            "stalled_in_progress_days": {
                "tier": "TIER_3_EXECUTION",
                "formula": "2026-08-27 - sanction_date (for uncompleted sanctioned projects)",
                "sources": ["sanction_date", "is_completed", "current_work_status"],
                "target_task": "Ongoing Project Stagnation Monitoring",
                "governance_type": "Operational monitoring duration"
            },
            "is_stalled_exceeds_peer_p90": {
                "tier": "TIER_3_EXECUTION",
                "formula": "1 if stalled_in_progress_days > peer_group_completion_p90_days else 0",
                "sources": ["stalled_in_progress_days", "peer_group_completion_p90_days"],
                "target_task": "High-Risk Stalled Project Flagging",
                "governance_type": "Statistical peer-threshold indicator"
            },
            "effective_work_cost": {
                "tier": "TIER_1_PROPOSAL",
                "formula": "Coalesce(sanction_amount, recommended_amount, total_expenditure_disbursed, disbursed_at_completion)",
                "sources": ["sanction_amount", "recommended_amount", "total_expenditure_disbursed", "disbursed_at_completion"],
                "target_task": "Capital Scale Sizing & Budget Clustering",
                "governance_type": "Hierarchical unified financial baseline"
            },
            "completion_disbursed_to_sanction_ratio": {
                "tier": "TIER_4_COMPLETION",
                "formula": "disbursed_at_completion / sanction_amount",
                "sources": ["disbursed_at_completion", "sanction_amount"],
                "target_task": "Budget Utilization Profile at Completion",
                "governance_type": "Data-derived financial ratio"
            },
            "completion_remaining_unspent_amount": {
                "tier": "TIER_4_COMPLETION",
                "formula": "sanction_amount - disbursed_at_completion",
                "sources": ["sanction_amount", "disbursed_at_completion"],
                "target_task": "Fiscal Savings and Unspent Fund Tracking",
                "governance_type": "Data-derived monetary difference"
            },
            "expenditure_to_sanction_ratio": {
                "tier": "TIER_3_EXECUTION",
                "formula": "total_expenditure_disbursed / sanction_amount",
                "sources": ["total_expenditure_disbursed", "sanction_amount"],
                "target_task": "In-Progress Disbursement Velocity Monitoring",
                "governance_type": "Data-derived financial ratio"
            },
            "expenditure_to_progress_mismatch_flag": {
                "tier": "TIER_3_EXECUTION",
                "formula": "1 if status in ['Physical Inspection', 'Vendor Identification', 'Work partially Completed'] and expenditure_to_sanction_ratio >= 0.80 else 0",
                "sources": ["current_work_status", "expenditure_to_sanction_ratio"],
                "target_task": "Financial-Physical Progress Mismatch Anomaly",
                "governance_type": "Audit triage alert (Priority review)"
            },
            "is_trust_society": {
                "tier": "TIER_1_PROPOSAL",
                "formula": "1 if work_category == 'Trust and Society' else 0",
                "sources": ["work_category"],
                "target_task": "Statutory Annual Ceiling Compliance Verification",
                "governance_type": "Authoritative MoSPI Guideline Check"
            },
            "is_micro_amount_entry": {
                "tier": "TIER_1_PROPOSAL",
                "formula": "1 if effective_work_cost <= 100.0 else 0",
                "sources": ["effective_work_cost"],
                "target_task": "Portal Testing / Nominal Entry Filtering",
                "governance_type": "Data quality flag"
            },
            "vendor_district_market_share": {
                "tier": "TIER_3_EXECUTION",
                "formula": "vendor_disbursements_in_district / total_district_disbursements",
                "sources": ["fund_disbursed_amount", "district", "vendor_name"],
                "target_task": "Procurement Monopoly / Concentration Anomaly Detection",
                "governance_type": "Statistical market share fraction"
            },
            "vendor_herfindahl_index": {
                "tier": "TIER_3_EXECUTION",
                "formula": "Sum of (vendor_share_pct)^2 across all vendors in district IDA",
                "sources": ["fund_disbursed_amount", "raw_ida", "vendor_name"],
                "target_task": "District-Level Procurement Concentration Index",
                "governance_type": "Standard Economic Concentration Index (0 to 10,000)"
            },
            "is_stale_inprogress_payment": {
                "tier": "TIER_3_EXECUTION",
                "formula": "1 if payment_status == 'Payment In-Progress' and (2026-08-27 - expenditure_date) > 90 days else 0",
                "sources": ["payment_status", "expenditure_date"],
                "target_task": "Stalled Payment Voucher / Settlement Failure Detection",
                "governance_type": "Operational banking settlement benchmark"
            }
        }
    }


def run_feature_engineering(
    clean_dir: str = r"D:\MPLADS_SIH\project\data\clean",
    features_dir: str = r"D:\MPLADS_SIH\project\data\features"
) -> Dict[str, Any]:
    """
    Executes end-to-end feature engineering pipeline and writes verified datasets to features_dir.
    """
    os.makedirs(features_dir, exist_ok=True)
    
    # 1. Load Clean Source Datasets
    print("[*] Loading verified clean datasets from:", clean_dir)
    df_master = pd.read_csv(os.path.join(clean_dir, "works_master.csv"), low_memory=False)
    df_exp = pd.read_csv(os.path.join(clean_dir, "expenditures.csv"), low_memory=False)
    dim_ida = pd.read_csv(os.path.join(clean_dir, "dim_district_ida.csv"), low_memory=False)
    dim_mp = pd.read_csv(os.path.join(clean_dir, "dim_parliament_member.csv"), low_memory=False)
    dim_vendor = pd.read_csv(os.path.join(clean_dir, "dim_vendor.csv"), low_memory=False)
    
    # 2. Engineer Submodule Features for Works Master
    print("[*] Engineering Lifecycle and Delay features...")
    f_lifecycle = engineer_lifecycle_features(df_master)
    
    print("[*] Engineering Financial and Utilization features...")
    f_financials = engineer_financial_features(df_master, df_exp)
    
    print("[*] Engineering Context and Text Narrative features...")
    f_context = engineer_context_features(df_master)
    
    print("[*] Engineering Traceability and Quality features...")
    f_traceability = engineer_traceability_features(df_master)
    
    # 3. Assemble Comprehensive Works Master Feature Matrix
    print("[*] Assembling unified features_works_master matrix...")
    # Base keys
    base_keys = df_master[[
        "surrogate_work_id", "work_id", "work_id_status", "chamber", "state", "district",
        "authority_designation", "raw_ida", "mp_name", "constituency", "membership_type",
        "mp_tenure", "current_lifecycle_stage", "current_work_status", "is_recommended",
        "is_sanctioned", "is_completed", "has_expenditure", "recommended_date",
        "sanction_date", "completion_date"
    ]].copy()
    
    # Combine feature blocks cleanly, avoiding any column name collisions
    feats_master = pd.concat([
        base_keys,
        f_lifecycle.drop(columns=[c for c in f_lifecycle.columns if c in base_keys.columns], errors="ignore"),
        f_financials.drop(columns=[c for c in f_financials.columns if c in base_keys.columns], errors="ignore"),
        f_context.drop(columns=[c for c in f_context.columns if c in base_keys.columns], errors="ignore"),
        f_traceability.drop(columns=[c for c in f_traceability.columns if c in base_keys.columns], errors="ignore")
    ], axis=1)
    
    # 4. Engineer Transaction-Level Expenditure Features
    print("[*] Engineering features_expenditures transaction matrix...")
    feats_exp = engineer_expenditure_features(df_exp)
    
    # 5. Engineer Entity Aggregation Features
    print("[*] Engineering entity summary aggregations (District IDA, MP, Vendor)...")
    feats_ida = engineer_district_ida_summary(df_master, df_exp, dim_ida)
    feats_mp = engineer_mp_summary(df_master, dim_mp)
    feats_vendor = engineer_vendor_summary(df_exp, dim_vendor)
    
    # 6. Validate All Feature Sets
    print("[*] Executing automated feature layer validation...")
    val_report = validate_feature_datasets(
        feats_master, feats_exp, feats_ida, feats_mp, feats_vendor
    )
    
    # 7. Generate and Export Metadata
    print("[*] Generating feature metadata data dictionary...")
    meta_dict = build_feature_metadata()
    meta_path = os.path.join(features_dir, "feature_metadata.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta_dict, f, indent=2)
        
    val_path = os.path.join(features_dir, "feature_validation_summary.json")
    with open(val_path, "w", encoding="utf-8") as f:
        json.dump(val_report, f, indent=2)
        
    # 8. Save CSV Outputs
    print("[*] Saving feature datasets to disk...")
    paths = {
        "features_works_master": os.path.join(features_dir, "features_works_master.csv"),
        "features_expenditures": os.path.join(features_dir, "features_expenditures.csv"),
        "features_district_ida_summary": os.path.join(features_dir, "features_district_ida_summary.csv"),
        "features_mp_summary": os.path.join(features_dir, "features_mp_summary.csv"),
        "features_vendor_summary": os.path.join(features_dir, "features_vendor_summary.csv")
    }
    
    feats_master.to_csv(paths["features_works_master"], index=False, encoding="utf-8")
    feats_exp.to_csv(paths["features_expenditures"], index=False, encoding="utf-8")
    feats_ida.to_csv(paths["features_district_ida_summary"], index=False, encoding="utf-8")
    feats_mp.to_csv(paths["features_mp_summary"], index=False, encoding="utf-8")
    feats_vendor.to_csv(paths["features_vendor_summary"], index=False, encoding="utf-8")
    
    for name, p in paths.items():
        sz_kb = os.path.getsize(p) / 1024
        print(f"    [+] Saved '{name}.csv' -> {len(pd.read_csv(p, nrows=1)):,d} sample cols, {sz_kb:.1f} KB")
        
    print("[+] Feature Engineering Pipeline Completed Successfully!")
    return {
        "validation_report": val_report,
        "metadata": meta_dict,
        "file_paths": paths
    }
