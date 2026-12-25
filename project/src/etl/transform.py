"""
Transformation and Sanitization Module for MPLADS Datasets
Implements robust parsers for Work IDs, dates, currency amounts,
IDA district/designation splitting, and MP tenure extraction.
"""

import re
import hashlib
import pandas as pd
import numpy as np
from typing import Optional, Tuple, Any


def clean_str(val: Any) -> Optional[str]:
    """
    Cleans string value by stripping whitespace, removing non-breaking spaces (\xa0),
    and converting empty/null placeholder strings to None.
    """
    if pd.isna(val) or val is None:
        return None
    s = str(val).replace('\xa0', ' ').strip()
    # Normalize multiple whitespace characters to single space
    s = re.sub(r'[ \t\r\n]+', ' ', s).strip()
    if s == '' or s.lower() in ['nan', 'none', 'null']:
        return None
    return s


def extract_work_id(raw_val: Any) -> Tuple[Optional[str], Optional[str], str, Optional[str]]:
    """
    Robust extraction function for MPLADS Work ID and Work Title.
    Handles dirty tabs/spaces (e.g. 'WS/\\t MP620/...'), composite strings with hyphens,
    and unsanctioned proposals starting with 'NA-'.
    
    Returns:
        clean_work_id: Standardized canonical Work ID (e.g. 'WS/MP418/2024-2025/133409') or None
        work_title: Extracted project category / title (or None)
        status_code: 'VALID_EXTRACTED', 'UNSANCTIONED_PROPOSAL', 'EXPLICIT_ID', or 'EXTRACTION_FAILED'
        failure_reason: Error description if extraction failed, else None
    """
    cleaned = clean_str(raw_val)
    if not cleaned:
        return None, None, "MISSING_WORK_FIELD", "Work field is empty or null"
        
    # 1. Unsanctioned Proposal (prefixed with 'NA-' or 'NA -')
    if re.match(r'^NA\s*-\s*', cleaned, re.IGNORECASE):
        title = re.sub(r'^NA\s*-\s*', '', cleaned, flags=re.IGNORECASE).strip()
        title = clean_str(title)
        return None, title, "UNSANCTIONED_PROPOSAL", None
        
    # 2. Standard Composite Pattern: WS/MP<id>/<yyyy-yyyy>/<work_num>-<Work Title>
    # Handle optional tabs/spaces between WS, MP, and slashes
    m_std = re.match(r'^(WS\s*/\s*MP\s*\d+\s*/\s*\d{4}\s*-\s*\d{4}\s*/\s*\d+)\s*(?:-\s*(.*))?$', cleaned, re.IGNORECASE)
    if m_std:
        raw_id = m_std.group(1)
        raw_title = m_std.group(2)
        clean_id = re.sub(r'\s+', '', raw_id).upper()
        title = clean_str(raw_title)
        return clean_id, title, "VALID_EXTRACTED", None
        
    # 3. Pure Work ID Pattern (e.g. in Expenditure files where Work ID is a dedicated column)
    m_pure = re.match(r'^(WS\s*/\s*MP\s*\d+\s*/\s*\d{4}\s*-\s*\d{4}\s*/\s*\d+)$', cleaned, re.IGNORECASE)
    if m_pure:
        clean_id = re.sub(r'\s+', '', m_pure.group(1)).upper()
        return clean_id, None, "VALID_EXTRACTED", None
        
    # 4. Flexible Work ID Pattern: WS/<alphanumeric_path>-<Work Title>
    m_flex = re.match(r'^(WS\s*/\s*[A-Z0-9_/-]+?)\s*-\s*(.*)$', cleaned, re.IGNORECASE)
    if m_flex:
        raw_id = m_flex.group(1)
        raw_title = m_flex.group(2)
        clean_id = re.sub(r'\s+', '', raw_id).upper()
        title = clean_str(raw_title)
        return clean_id, title, "VALID_EXTRACTED", None
        
    # 5. Fallback: Extraction failed
    return None, cleaned, "EXTRACTION_FAILED", f"Unrecognized work format: '{cleaned[:50]}...'"


def parse_ida(raw_ida: Any) -> Tuple[Optional[str], Optional[str]]:
    """
    Parses the Implementing District Authority (IDA) field.
    Format: 'DISTRICT(DESIGNATION_IDA)' -> ('District', 'Designation')
    
    Example:
        'GHAZIABAD(DISTRICT MAGISTRAE GHAZIABAD_IDA)' -> ('Ghaziabad', 'DISTRICT MAGISTRAE GHAZIABAD')
        'FARIDKOT(DEPUTY COMMISSIONER FARIDKOT_IDA)' -> ('Faridkot', 'DEPUTY COMMISSIONER FARIDKOT')
    """
    cleaned = clean_str(raw_ida)
    if not cleaned:
        return None, None
        
    m = re.match(r'^([^(]+)\(([^)]+)\)$', cleaned)
    if m:
        district = m.group(1).strip().title()
        designation = m.group(2).strip()
        # Clean suffix _IDA or _1, _2
        designation = re.sub(r'_IDA$', '', designation, flags=re.IGNORECASE).strip()
        return district, designation
        
    return cleaned.title(), ""


def parse_mp(raw_mp: Any) -> Tuple[Optional[str], Optional[str]]:
    """
    Parses Member of Parliament name and extracts Rajya Sabha tenure brackets if present.
    
    Example:
        'Shri Javed Ali Khan (2022-28) (2022-2028)' -> ('Shri Javed Ali Khan', '2022-2028')
        'ATUL GARG' -> ('Atul Garg', None)
    """
    cleaned = clean_str(raw_mp)
    if not cleaned:
        return None, None
        
    # Look for tenure years in parentheses e.g. (2022-2028) or (2022-28)
    tenure_matches = re.findall(r'\((\d{4}\s*-\s*\d{2,4})\)', cleaned)
    tenure = tenure_matches[-1] if tenure_matches else None
    
    # Clean the name part by stripping out all (year-year) or (NaN-NaN) brackets
    name_clean = re.sub(r'\([0-9\s\-NaN]+\)', '', cleaned).strip()
    name_clean = re.sub(r'\s+', ' ', name_clean).strip()
    
    return name_clean, tenure


def parse_date(raw_date: Any) -> Optional[str]:
    """
    Parses portal date formats (e.g. '21-Aug-2026', '08-Jul-2024') into ISO format 'YYYY-MM-DD'.
    Returns None if date is empty or invalid.
    """
    cleaned = clean_str(raw_date)
    if not cleaned:
        return None
        
    try:
        dt = pd.to_datetime(cleaned, format='%d-%b-%Y', errors='coerce')
        if pd.notna(dt):
            return dt.strftime('%Y-%m-%d')
    except Exception:
        pass
        
    # Fallback to mixed parser
    try:
        dt = pd.to_datetime(cleaned, format='mixed', errors='coerce')
        if pd.notna(dt):
            return dt.strftime('%Y-%m-%d')
    except Exception:
        pass
        
    return None


def parse_amount(raw_amt: Any) -> Optional[float]:
    """
    Converts currency strings with commas (e.g. '1,000,000', '497185') into float numeric values.
    Returns None if amount is missing or invalid.
    """
    cleaned = clean_str(raw_amt)
    if not cleaned:
        return None
        
    # Strip commas and any rupee symbols
    val_str = re.sub(r'[,₹\s]', '', cleaned)
    try:
        num = float(val_str)
        return num
    except (ValueError, TypeError):
        return None


def clean_work_category(raw_cat: Any) -> Optional[str]:
    """
    Standardizes work category names across files.
    """
    cleaned = clean_str(raw_cat)
    if not cleaned:
        return None
    # Normalize common casing and spacing
    c_lower = cleaned.lower()
    if 'normal' in c_lower or 'other' in c_lower:
        return 'Normal/Others'
    elif 'repair' in c_lower or 'renovation' in c_lower:
        return 'Repair and Renovation'
    elif 'trust' in c_lower or 'society' in c_lower:
        return 'Trust and Society'
    elif 'bar' in c_lower or 'association' in c_lower:
        return 'Bar and Associations'
    return cleaned


def generate_surrogate_id(prefix: str, *components: Any) -> str:
    """
    Generates a deterministic surrogate key using MD5 hash of input components.
    Used for unsanctioned proposals ('NA-') lacking a formal Work ID.
    """
    payload = "|".join(str(c).strip().upper() if c is not None else "" for c in components)
    digest = hashlib.md5(payload.encode('utf-8')).hexdigest()[:12]
    return f"{prefix}_{digest}"
