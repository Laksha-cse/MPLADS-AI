"""
MPLADS SIH26102 — Master ETL Pipeline Runner
Executes the full automated cleaning, normalization, relational modeling,
validation, and storage pipeline.

Usage:
    python run_etl.py
"""

import os
import sys
import json
import time

# Ensure src package is importable
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from src.etl.extract import extract_raw_datasets
from src.etl.relational import build_relational_tables
from src.etl.validate import validate_clean_data
from src.etl.load import save_clean_datasets


def run_pipeline():
    start_time = time.time()
    
    datasets_dir = r"D:\MPLADS_SIH\datasets"
    clean_dir = r"D:\MPLADS_SIH\project\data\clean"
    
    print("=" * 80)
    print("  MPLADS SIH26102 — AUTOMATED DATA CLEANING & ETL PIPELINE")
    print("=" * 80)
    print(f"[*] Raw Source Directory : {datasets_dir}")
    print(f"[*] Clean Output Directory: {clean_dir}\n")
    
    # STEP 1: EXTRACTION & FOOTER REMOVAL
    print(">>> STEP 1: Ingesting 8 raw CSVs & removing footer rows...")
    raw_dfs, extraction_stats = extract_raw_datasets(datasets_dir)
    print(f"    [+] Ingested {extraction_stats['_summary']['total_raw_rows']} raw rows across 8 files.")
    print(f"    [+] Dropped {extraction_stats['_summary']['total_footers_removed']} terminal footer rows ('Grand Total').")
    print(f"    [+] Preserved {extraction_stats['_summary']['total_active_rows']} active data rows (0 data rows dropped).\n")
    
    # STEP 2: TRANSFORMATION & RELATIONAL MODELING
    print(">>> STEP 2: Parsing Work IDs, dates, currency, IDAs, MPs, and building relational model...")
    clean_tables = build_relational_tables(raw_dfs)
    for t_name, df in clean_tables.items():
        print(f"    [+] Built table '{t_name}': {len(df):,d} records, {len(df.columns)} columns.")
    print()
    
    # STEP 3: LOADING & STORAGE
    print(">>> STEP 3: Exporting clean CSVs and populating SQLite database...")
    saved_paths = save_clean_datasets(clean_tables, clean_dir)
    for name, path in saved_paths.items():
        size_kb = os.path.getsize(path) / 1024
        print(f"    [+] Saved '{name}' -> {os.path.basename(path)} ({size_kb:.1f} KB)")
    print()
    
    # STEP 4: DATA VALIDATION & AUDIT
    print(">>> STEP 4: Running automated validation and integrity verification...")
    val_report = validate_clean_data(raw_dfs, extraction_stats, clean_tables)
    
    # Save validation report as JSON in data/clean for reference
    val_json_path = os.path.join(clean_dir, "validation_summary.json")
    with open(val_json_path, "w", encoding="utf-8") as f:
        json.dump(val_report, f, indent=2)
    print(f"    [+] Saved validation summary to {val_json_path}\n")
    
    elapsed = time.time() - start_time
    print("=" * 80)
    print(f"  ETL PIPELINE COMPLETED SUCCESSFULLY IN {elapsed:.2f} SECONDS")
    print("=" * 80)
    
    # Print Key Statistics
    print("\n--- MASTER AUDIT SUMMARY ---")
    print(f"  * Total Raw Rows Ingested     : {val_report['summary_counts']['total_raw_rows']:,d}")
    print(f"  * Footer Rows Removed         : {val_report['summary_counts']['total_footers_removed']:,d}")
    print(f"  * Total Clean Active Rows     : {val_report['summary_counts']['total_cleaned_active_rows']:,d}")
    print(f"  * Exact Duplicate Rows Found  : {sum(val_report['duplicates'].values()):,d}")
    print(f"  * Master Unique Works         : {val_report['summary_counts']['table_row_counts']['works_master']:,d}")
    print(f"    - Formal Extracted Work IDs : {val_report['work_id_stats']['works_master']['unique_formal_work_ids']:,d}")
    print(f"    - Unsanctioned Proposals    : {val_report['work_id_stats']['works_master']['unsanctioned_surrogate_records']:,d}")
    print(f"  * Total Expenditure Records   : {val_report['summary_counts']['table_row_counts']['expenditures']:,d}")
    print(f"  * Total Unique MPs Dimension  : {val_report['summary_counts']['table_row_counts']['dim_parliament_member']:,d}")
    print(f"  * Total Unique IDAs Dimension : {val_report['summary_counts']['table_row_counts']['dim_district_ida']:,d}")
    print(f"  * Total Unique Vendors        : {val_report['summary_counts']['table_row_counts']['dim_vendor']:,d}")
    print("-" * 80)
    
    return val_report


if __name__ == "__main__":
    run_pipeline()
