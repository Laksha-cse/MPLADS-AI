"""
Master Execution Script for Phase 3F — Composite Risk Scoring & Alert Prioritization
SIH26102 — Problem Statement SIH26102

Executes end-to-end Composite Risk Scoring Pipeline:
- Synthesizes validated evidence from Phases 3B, 3C, 3D, and 3E
- Performs coverage-aware normalization and cross-signal escalation
- Assigns mutually exclusive administrative review tiers
- Generates priority review queue (top 500 audit candidates)
- Performs sensitivity analysis across 5 weight regimes
- Performs feature lineage and temporal leakage audit
- Verifies 16-point automated quality assurance suite
"""

import sys
import logging
from src.risk_scoring.pipeline import run_composite_risk_pipeline

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("Phase3F_Runner")


def main():
    logger.info("Initializing Phase 3F Composite Risk Scoring Runner...")
    res = run_composite_risk_pipeline()
    
    print("\n" + "="*75)
    print("PHASE 3F COMPOSITE RISK SCORING & ALERT PRIORITIZATION SUMMARY")
    print("="*75)
    print(f"Execution Status: {res['status']}")
    print(f"Validation Suite Passed (16/16 Checks): {res['validation_passed']}")
    print(f"Total Works Scored: {res['census']['total_works']:,}")
    print(f"Score Range: [{res['census']['score_min']:.2f}, {res['census']['score_max']:.2f}] (Mean: {res['census']['score_mean']:.2f}, Median: {res['census']['score_median']:.2f})")
    print(f"Multi-Signal Escalated Works: {res['census']['cross_signal_escalated_count']:,}")
    print(f"Priority Review Queue Size: {res['census']['queue_size']:,} works")
    print(f"Sensitivity Analysis Stability (Min Spearman Corr): {res['census']['min_sensitivity_correlation']:.4f}")
    
    print("\nReview Priority Tier Distribution:")
    for tier, count in res['census']['tier_distribution'].items():
        pct = count / res['census']['total_works'] * 100.0
        print(f"  - {tier:<26}: {count:>6,} ({pct:>5.2f}%)")
        
    print("\nGenerated Phase 3F Artifacts:")
    for name, path in res['files_generated'].items():
        print(f"  - {name:<26}: {path}")
    print("="*75 + "\n")
    
    if not res['validation_passed']:
        logger.error("Phase 3F validation suite reported failures. Review validation report.")
        sys.exit(1)
    else:
        logger.info("All Phase 3F validation checks PASSED successfully.")
        sys.exit(0)


if __name__ == "__main__":
    main()
