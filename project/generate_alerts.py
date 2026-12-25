"""
Executable Entrypoint for Phase 3G: Explainable Alert Generation and Decision-Support Layer
SIH26102 — Problem Statement SIH26102

Transforms Phase 3F risk-scored works into explainable, auditable administrative alerts.
Generates all 11 required datasets in data/alerts/ and executes the 20-point validation suite.
"""

import sys
import os
import logging
from datetime import datetime

# Add project root to sys.path
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
if PROJECT_DIR not in sys.path:
    sys.path.insert(0, PROJECT_DIR)

from src.alerts.pipeline import run_phase_3g_pipeline

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )

def main():
    setup_logging()
    logger = logging.getLogger("GenerateAlerts")
    logger.info("Initializing Phase 3G Alert Generation Pipeline...")
    
    start_time = datetime.now()
    results = run_phase_3g_pipeline(project_dir=PROJECT_DIR)
    elapsed = (datetime.now() - start_time).total_seconds()
    
    print("\n" + "=" * 80)
    print("PHASE 3G — EXPLAINABLE ALERT GENERATION PIPELINE EXECUTION SUMMARY")
    print("=" * 80)
    print(f"Execution Status:            {results['status']}")
    print(f"Elapsed Time:                {elapsed:.2f} seconds")
    print(f"Total Scored Works Census:   {results['total_scored_works']:,}")
    print(f"Master Alerts Generated:     {results['master_alerts_count']:,}")
    print(f"Insufficient Evidence Queue: {results['insufficient_evidence_count']:,}")
    print(f"Itemized Evidence Records:   {results['itemized_evidence_records']:,}")
    print(f"Itemized Action Records:     {results['itemized_action_records']:,}")
    print(f"Priority Review Queue (P1):  {results['priority_queue_count']:,}")
    print(f"Multi-Signal Alerts:         {results['multi_signal_count']:,}")
    print(f"Validation Checks Passed:    {results['validation_passed']}/{results['validation_total']}")
    print("-" * 80)
    print("Alert Severity Distribution:")
    for sev, cnt in results["severity_distribution"].items():
        pct = (cnt / results["master_alerts_count"]) * 100
        print(f"  - {sev:<24}: {cnt:>6,} ({pct:>5.2f}%)")
    print("-" * 80)
    print("Alert Type Distribution:")
    for a_type, cnt in results["type_distribution"].items():
        pct = (cnt / results["master_alerts_count"]) * 100
        print(f"  - {a_type:<24}: {cnt:>6,} ({pct:>5.2f}%)")
    print("-" * 80)
    print("Output Files Generated (data/alerts/):")
    for f in results["files_created"]:
        print(f"  [+] {os.path.basename(f)} ({os.path.getsize(f):,} bytes)")
    print("=" * 80 + "\n")
    
    if results["status"] != "SUCCESS":
        logger.error("Phase 3G pipeline validation checks failed! Exiting with code 1.")
        sys.exit(1)
        
    logger.info("Phase 3G completed successfully with 100% validation check pass rate.")
    sys.exit(0)

if __name__ == "__main__":
    main()
