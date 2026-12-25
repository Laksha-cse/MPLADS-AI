"""
Root Execution Script: Phase 3C Expenditure & Cost Anomaly Detection
SIH26102 — Problem Statement SIH26102

Executes end-to-end Phase 3C financial anomaly pipeline:
1. Work-level financials, utilization analysis, and cost-overrun ground truth verification
2. Transaction voucher mechanics, multiplicity, and timing bursts
3. Vendor procurement concentration and economic HHI calculation
4. Robust statistical (Median/MAD, IQR) and Machine Learning (Isolation Forest) outlier models
5. Transparent composite financial anomaly scoring across works and transactions
6. Automated audit and validation against governance rules
7. Generation of output datasets and JSON summaries under data/financial_anomalies/
"""

import sys
import os
import time

# Ensure project root is in python path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.financial.pipeline import run_financial_pipeline


def main():
    start_time = time.time()
    print("=" * 70)
    print("MPLADS FORENSIC ANALYTICS — PHASE 3C: FINANCIAL ANOMALY PIPELINE")
    print("=" * 70)
    
    works_master_path = os.path.join(project_root, "data", "features", "features_works_master.csv")
    expenditures_path = os.path.join(project_root, "data", "features", "features_expenditures.csv")
    output_dir = os.path.join(project_root, "data", "financial_anomalies")
    
    try:
        results = run_financial_pipeline(
            works_master_path=works_master_path,
            expenditures_path=expenditures_path,
            output_dir=output_dir
        )
        
        elapsed = round(time.time() - start_time, 2)
        print("\n" + "=" * 70)
        print(f"PIPELINE RUN COMPLETED IN {elapsed} SECONDS")
        print("=" * 70)
        print(f"Works Output Shape:        {results['works_shape']}")
        print(f"Transactions Output Shape: {results['transactions_shape']}")
        print(f"Peer Groups Output Shape:  {results['peer_groups_shape']}")
        print(f"Automated Validation:      {results['validation_status']}")
        print("=" * 70)
        
        if results["validation_status"] != "PASSED":
            print("WARNING: Some validation checks did not pass. Inspect logs.")
            sys.exit(1)
        else:
            print("ALL VALIDATION CHECKS PASSED. Ready for report documentation.")
            sys.exit(0)
            
    except Exception as e:
        print(f"\nFATAL ERROR during pipeline execution: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
