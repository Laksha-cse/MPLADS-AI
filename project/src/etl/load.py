"""
Load Module for MPLADS Datasets
Exports clean relational tables to CSV in data/clean and populates
an optimized SQLite relational database (mplads_warehouse.db).
"""

import os
import sqlite3
import pandas as pd
from typing import Dict


def save_clean_datasets(clean_tables: Dict[str, pd.DataFrame], output_dir: str) -> Dict[str, str]:
    """
    Saves clean dataframes to CSV files and populates SQLite database.
    
    Returns:
        saved_paths: Dictionary mapping table name -> output file path
    """
    os.makedirs(output_dir, exist_ok=True)
    saved_paths = {}
    
    # 1. Export CSVs
    for table_name, df in clean_tables.items():
        csv_path = os.path.join(output_dir, f"{table_name}.csv")
        df.to_csv(csv_path, index=False, encoding='utf-8')
        saved_paths[table_name] = csv_path
        
    # 2. Populate SQLite Relational Database
    db_path = os.path.join(output_dir, "mplads_warehouse.db")
    conn = sqlite3.connect(db_path)
    
    try:
        for table_name, df in clean_tables.items():
            # Write to SQLite
            df.to_sql(table_name, conn, if_exists='replace', index=False)
            
        # Create indexes for high-speed queries
        cursor = conn.cursor()
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_wm_work_id ON works_master(work_id);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_wm_chamber ON works_master(chamber);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_wm_state ON works_master(state);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_wm_district ON works_master(district);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_wm_mp ON works_master(mp_name);")
        
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_exp_work_id ON expenditures(work_id);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_exp_vendor ON expenditures(vendor_name);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_exp_date ON expenditures(expenditure_date);")
        
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_rec_work_id ON works_recommended(work_id);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sanc_work_id ON works_sanctioned(work_id);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_comp_work_id ON works_completed(work_id);")
        conn.commit()
    finally:
        conn.close()
        
    saved_paths["sqlite_database"] = db_path
    return saved_paths
