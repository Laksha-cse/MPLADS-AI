"""
Text Normalization Pipeline for Work Descriptions
SIH26102 — Phase 3D Duplicate Detection Analytics Layer

Performs robust text cleaning:
- Unicode decomposition (NFKD)
- Case standardization (lowercase)
- Leading item enumeration stripping (e.g., '1.', '1)', '(a)')
- Standard punctuation and separator normalization
- Common abbreviation harmonization without removing essential domain terms
- Whitespace canonicalization
- Preservation of original description text
"""

import re
import unicodedata
import pandas as pd
from typing import Set, Tuple


# Regex patterns for normalization
RE_LEADING_ENUM = re.compile(r"^\s*(?:\d+[\.\)\-]|(?:\([a-zA-Z0-9]+\))\s*)\s*")
RE_PUNCTUATION = re.compile(r"[\.,;:()\[\]{}\-_\'\"`~!@#$%^&*+=<>?/\\|]")
RE_WHITESPACE = re.compile(r"\s+")

# Domain abbreviation mappings (preserves domain semantics while standardizing orthography)
ABBREVIATION_MAP = [
    (re.compile(r"\bc\.c\.\b", re.IGNORECASE), "cc"),
    (re.compile(r"\bc\s+c\b", re.IGNORECASE), "cc"),
    (re.compile(r"\bmtrs\b|\bmtr\b|\bm\.\b", re.IGNORECASE), "meter"),
    (re.compile(r"\bno\.\b", re.IGNORECASE), "no"),
    (re.compile(r"\bward\s+no\.\b", re.IGNORECASE), "ward no"),
    (re.compile(r"\bg\.p\.\b|\bgp\b", re.IGNORECASE), "gram panchayat"),
    (re.compile(r"\btq\b|\btq\.\b", re.IGNORECASE), "taluka"),
    (re.compile(r"\bdist\b|\bdist\.\b", re.IGNORECASE), "district"),
    (re.compile(r"\bgovt\b|\bgovt\.\b", re.IGNORECASE), "government"),
    (re.compile(r"\bpry\b|\bpry\.\b", re.IGNORECASE), "primary"),
    (re.compile(r"\bbldg\b|\bbldg\.\b", re.IGNORECASE), "building"),
    (re.compile(r"\bconst\b|\bconst\.\b", re.IGNORECASE), "construction"),
    (re.compile(r"\binst\b|\binst\.\b", re.IGNORECASE), "installation"),
    (re.compile(r"\brenov\b|\brenov\.\b", re.IGNORECASE), "renovation")
]


def normalize_text(text: str) -> str:
    """
    Normalizes a single text string into a clean, canonical representation.
    Preserves meaningful domain vocabulary (roads, bridges, schools, etc.).
    """
    if not isinstance(text, str) or not text.strip():
        return ""
        
    # 1. Unicode decomposition (NFKD) and ASCII conversion
    norm = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("utf-8")
    
    # 2. Lowercase
    norm = norm.lower().strip()
    
    # 3. Strip leading enumeration (e.g., '1.', '2)', '(1)')
    norm = RE_LEADING_ENUM.sub("", norm).strip()
    
    # 4. Standardize abbreviations
    for pattern, replacement in ABBREVIATION_MAP:
        norm = pattern.sub(replacement, norm)
        
    # 5. Replace punctuation and separators with single space
    norm = RE_PUNCTUATION.sub(" ", norm)
    
    # 6. Canonicalize whitespace
    norm = RE_WHITESPACE.sub(" ", norm).strip()
    
    return norm


def extract_tokens(normalized_text: str) -> Set[str]:
    """Returns a set of unique whitespace-delimited tokens."""
    if not normalized_text:
        return set()
    return set(normalized_text.split())


def prepare_normalized_descriptions(df_master: pd.DataFrame) -> pd.DataFrame:
    """
    Prepares text fields for duplicate detection:
    - Preserves raw original_description
    - Distinguishes detailed description from title fallback
    - Adds normalized_description, token count, and char length
    """
    df = df_master.copy()
    
    # Determine primary text source: work_description if present, else work_title
    has_desc = df["work_description"].notna() & (df["work_description"].astype(str).str.strip().str.len() > 0)
    
    original_descs = []
    has_detailed = []
    normalized_descs = []
    token_counts = []
    char_lens = []
    
    for idx, row in df.iterrows():
        raw_desc = row.get("work_description")
        raw_title = row.get("work_title")
        
        if pd.notna(raw_desc) and str(raw_desc).strip():
            orig_text = str(raw_desc).strip()
            is_detailed = 1
        elif pd.notna(raw_title) and str(raw_title).strip():
            orig_text = str(raw_title).strip()
            is_detailed = 0
        else:
            orig_text = ""
            is_detailed = 0
            
        norm_text = normalize_text(orig_text)
        tokens = norm_text.split()
        
        original_descs.append(orig_text)
        has_detailed.append(is_detailed)
        normalized_descs.append(norm_text)
        token_counts.append(len(tokens))
        char_lens.append(len(norm_text))
        
    df["original_description"] = original_descs
    df["has_detailed_description"] = has_detailed
    df["normalized_description"] = normalized_descs
    df["description_token_count"] = token_counts
    df["description_char_length"] = char_lens
    
    return df
