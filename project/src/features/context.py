"""
Work Context and Text Characteristic Feature Engineering Module
Encodes administrative hierarchy, legislative chamber, statutory categories, and scope text profiles.
"""

import pandas as pd
import numpy as np


def engineer_context_features(df_master: pd.DataFrame) -> pd.DataFrame:
    """
    Generates administrative, political context, category flags, and narrative length features.
    
    Returns:
        DataFrame of engineered context features aligned with df_master.
    """
    feats = pd.DataFrame(index=df_master.index)
    
    # 1. Chamber Encoding
    feats["chamber"] = df_master["chamber"]
    feats["is_lok_sabha"] = (df_master["chamber"] == "Lok Sabha").astype(int)
    feats["is_rajya_sabha"] = (df_master["chamber"] == "Rajya Sabha").astype(int)
    
    # 2. Administrative Hierarchy
    feats["state"] = df_master["state"]
    feats["district"] = df_master["district"]
    feats["authority_designation"] = df_master["authority_designation"]
    feats["mp_name"] = df_master["mp_name"]
    feats["constituency"] = df_master["constituency"]
    feats["membership_type"] = df_master["membership_type"]
    
    # 3. Work Category Categorical & Indicator Flags
    cat_series = df_master["work_category"].fillna("Unknown")
    feats["work_category"] = cat_series
    feats["is_trust_society"] = (cat_series == "Trust and Society").astype(int)
    feats["is_repair_renovation"] = (cat_series == "Repair and Renovation").astype(int)
    feats["is_normal_others"] = (cat_series == "Normal/Others").astype(int)
    feats["is_bar_associations"] = (cat_series == "Bar and Associations").astype(int)
    
    # 4. Work Title & Description Text Metrics
    feats["work_title"] = df_master["work_title"].fillna("Unknown")
    
    desc_series = df_master["work_description"]
    feats["work_description_is_missing"] = desc_series.isna().astype(int)
    
    # Text length metrics (computed on non-null text)
    feats["work_description_char_length"] = desc_series.fillna("").astype(str).str.len()
    feats["work_description_word_count"] = desc_series.fillna("").astype(str).str.split().str.len()
    
    # Set to NaN if description was genuinely missing
    feats["work_description_char_length"] = np.where(
        feats["work_description_is_missing"] == 1,
        np.nan,
        feats["work_description_char_length"]
    )
    feats["work_description_word_count"] = np.where(
        feats["work_description_is_missing"] == 1,
        np.nan,
        feats["work_description_word_count"]
    )
    
    # 5. Vendor Context
    feats["primary_vendor"] = df_master["primary_vendor"]
    feats["has_primary_vendor"] = df_master["primary_vendor"].notna().astype(int)
    
    return feats
