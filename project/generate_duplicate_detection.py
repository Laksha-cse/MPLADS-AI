"""
Root Execution Script: Phase 3D Duplicate / Similar Work Detection
SIH26102 — Problem Statement SIH26102

Executes end-to-end Phase 3D duplicate detection pipeline:
1. Normalizes work descriptions while preserving raw text
2. Trains local reproducible LSA semantic embedding model
3. Generates candidate work pairs via multi-pass blocking
4. Performs cluster analysis on identical description groups
5. Computes multi-field contextual and similarity metrics
6. Assigns transparent scores, mutually exclusive tiers, and classifications
7. Executes comprehensive automated governance validation
8. Exports final CSV and JSON artifacts under data/duplicate_detection/
"""

import sys
import os
import time

# Ensure project root is in python path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from src.duplicate_detection.pipeline import run_duplicate_pipeline


def main():
    start_time = time.time()
    print("=" * 70)
    print("MPLADS FORENSIC ANALYTICS — PHASE 3D: DUPLICATE DETECTION PIPELINE")
    print("=" * 70)
    
    master_works_path = os.path.join(project_root, "data", "clean", "works_master.csv")
    output_dir = os.path.join(project_root, "data", "duplicate_detection")
    
    try:
        results = run_duplicate_pipeline(
            master_works_path=master_works_path,
            output_dir=output_dir
        )
        
        elapsed = round(time.time() - start_time, 2)
        print("\n" + "=" * 70)
        print(f"PIPELINE RUN COMPLETED IN {elapsed} SECONDS")
        print("=" * 70)
        print(f"Similar Work Pairs Output Shape: {results['pairs_shape']}")
        print(f"Duplicate Groups Output Shape:   {results['groups_shape']}")
        print(f"Automated Validation Status:     {results['validation_status']}")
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
