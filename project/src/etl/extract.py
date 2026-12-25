"""
Extract Module for MPLADS Datasets
Loads 8 raw CSV files, removes portal footer rows ('Grand Total'),
and attaches source metadata without modifying original raw CSVs.
"""

import os
import glob
import pandas as pd
from typing import Dict, Tuple, List

# Define the expected 8 files and their structural metadata
RAW_FILES_METADATA = {
    "Expenditure on Completed and On-going Works as on Date (Lok Sabha).csv": {
        "chamber": "Lok Sabha",
        "stage": "EXPENDITURE",
        "has_constituency": True,
        "has_membership_type": False
    },
    "Expenditure on Completed and On-going Works as on Date (Rajya Sabha).csv": {
        "chamber": "Rajya Sabha",
        "stage": "EXPENDITURE",
        "has_constituency": False,
        "has_membership_type": True
    },
    "Works Completed (Lok Sabha).csv": {
        "chamber": "Lok Sabha",
        "stage": "COMPLETED",
        "has_constituency": True,
        "has_membership_type": False
    },
    "Works Completed (Rajya Sabha).csv": {
        "chamber": "Rajya Sabha",
        "stage": "COMPLETED",
        "has_constituency": False,
        "has_membership_type": True
    },
    "Works Recommended (Lok Sabha).csv": {
        "chamber": "Lok Sabha",
        "stage": "RECOMMENDED",
        "has_constituency": True,
        "has_membership_type": False
    },
    "Works Recommended (Rajya Sabha).csv": {
        "chamber": "Rajya Sabha",
        "stage": "RECOMMENDED",
        "has_constituency": False,
        "has_membership_type": True
    },
    "Works Sanctioned (Lok Sabha).csv": {
        "chamber": "Lok Sabha",
        "stage": "SANCTIONED",
        "has_constituency": True,
        "has_membership_type": False
    },
    "Works Sanctioned (Rajya Sabha).csv": {
        "chamber": "Rajya Sabha",
        "stage": "SANCTIONED",
        "has_constituency": False,
        "has_membership_type": True
    }
}


def extract_raw_datasets(datasets_dir: str) -> Tuple[Dict[str, pd.DataFrame], Dict[str, dict]]:
    """
    Extracts all 8 raw CSV datasets from datasets_dir.
    
    Returns:
        raw_dfs: Dictionary mapping filename -> DataFrame of active data rows (footer removed)
        extraction_stats: Dictionary containing before/after row counts and audit metadata
    """
    raw_dfs = {}
    extraction_stats = {}
    
    total_raw_rows = 0
    total_footers_removed = 0
    total_active_rows = 0
    
    for filename, meta in RAW_FILES_METADATA.items():
        filepath = os.path.join(datasets_dir, filename)
        if not os.path.exists(filepath):
            raise FileNotFoundError(f"Required raw dataset not found: {filepath}")
            
        # Read raw CSV with utf-8 encoding
        try:
            df = pd.read_csv(filepath, dtype=str, low_memory=False, encoding='utf-8')
        except UnicodeDecodeError:
            df = pd.read_csv(filepath, dtype=str, low_memory=False, encoding='latin1')
            
        raw_row_count = len(df)
        total_raw_rows += raw_row_count
        
        # Identify the terminal 'Grand Total' footer row
        # In MPLADS portal exports, the last row has Sr. No. == 'Grand Total'
        is_footer = (df['Sr. No.'].astype(str).str.strip() == 'Grand Total')
        footers_found = int(is_footer.sum())
        total_footers_removed += footers_found
        
        # Filter out footer rows, keeping legitimate data rows
        df_active = df[~is_footer].copy()
        active_row_count = len(df_active)
        total_active_rows += active_row_count
        
        # Attach lineage and audit metadata
        df_active['source_dataset'] = filename
        df_active['source_row_id'] = df_active['Sr. No.'].astype(str).str.strip()
        df_active['chamber'] = meta['chamber']
        df_active['lifecycle_stage'] = meta['stage']
        
        raw_dfs[filename] = df_active
        
        extraction_stats[filename] = {
            "raw_rows": raw_row_count,
            "footers_removed": footers_found,
            "active_rows": active_row_count,
            "columns_count": len(df_active.columns),
            "chamber": meta['chamber'],
            "lifecycle_stage": meta['stage']
        }
        
    extraction_stats["_summary"] = {
        "total_files": len(RAW_FILES_METADATA),
        "total_raw_rows": total_raw_rows,
        "total_footers_removed": total_footers_removed,
        "total_active_rows": total_active_rows
    }
    
    return raw_dfs, extraction_stats
