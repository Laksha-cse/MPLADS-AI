"""
Master Execution Script for Phase 3E — General Anomaly Detection
SIH26102 — Problem Statement SIH26102

Executes end-to-end General Anomaly Detection pipeline:
- Calculates empirical peer baselines (N >= 10, p95, Modified Z-score)
- Analyzes temporal bursts, fiscal year-end rushes, round-sum & threshold clustering
- Evaluates lifecycle consistency, geographic sector dominance, administrative volumes
- Evaluates vendor implementation breadth and data quality
- Computes explainable anomaly scores [0-100] and mutually exclusive review tiers
- Enforces strict governance (zero fabricated fraud labels)
- Verifies 13-point audit validation suite
"""

import sys
import json
import logging
from src.general_anomalies.pipeline import run_general_anomaly_pipeline

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("Phase3E_Runner")

def main():
    logger.info("Initializing Phase 3E Runner...")
    res = run_general_anomaly_pipeline()
    
    print("\n" + "="*70)
    print("PHASE 3E GENERAL ANOMALY DETECTION EXECUTION SUMMARY")
    print("="*70)
    print(f"Overall Status: {res['status']}")
    print(f"Validation Checks Passed: {res['validation_passed']}")
    print(f"Total Works Analyzed: {res['census']['total_works']:,}")
    print(f"Works with >= 1 Anomaly Flag: {res['census']['works_with_anomalies']:,}")
    print(f"Peer Baseline Groups (N >= 10): {res['census']['peer_groups_count']:,}")
    print("\nAnomaly Tier Distribution:")
    for tier, count in res['census']['tier_distribution'].items():
        pct = count / res['census']['total_works'] * 100.0
        print(f"  - {tier:<26}: {count:>6,} ({pct:>5.2f}%)")
        
    print("\nLifecycle Availability / Leakage Stage:")
    for l_tier, count in res['census']['leakage_distribution'].items():
        pct = count / res['census']['total_works'] * 100.0
        print(f"  - {l_tier:<22}: {count:>6,} ({pct:>5.2f}%)")
        
    print("\nGenerated Artifacts:")
    for name, path in res['files_generated'].items():
        print(f"  - {name:<20}: {path}")
    print("="*70 + "\n")
    
    if not res['validation_passed']:
        logger.error("Phase 3E validation suite reported failures. Review validation report.")
        sys.exit(1)
    else:
        logger.info("All Phase 3E validation checks PASSED successfully.")
        sys.exit(0)

if __name__ == "__main__":
    main()
