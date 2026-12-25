"""
Lexical Similarity Module
SIH26102 — Phase 3D Duplicate Detection Analytics Layer

Computes deterministic string and token similarity metrics:
- RapidFuzz token sort ratio (word order invariant)
- RapidFuzz Levenshtein ratio (character edit distance)
- Character n-gram Jaccard similarity (3-gram overlap)
- Composite lexical similarity metric
"""

import rapidfuzz.fuzz as fuzz
from typing import Set, Tuple


def char_ngrams(text: str, n: int = 3) -> Set[str]:
    """Generates a set of character n-grams from normalized text."""
    if not text or len(text) < n:
        return {text} if text else set()
    return {text[i:i+n] for i in range(len(text) - n + 1)}


def ngram_jaccard(text1: str, text2: str, n: int = 3) -> float:
    """Computes Jaccard similarity between character n-grams."""
    set1 = char_ngrams(text1, n)
    set2 = char_ngrams(text2, n)
    if not set1 or not set2:
        return 0.0
    intersection = len(set1.intersection(set2))
    union = len(set1.union(set2))
    return float(intersection / union) if union > 0 else 0.0


def compute_lexical_similarity(norm_text1: str, norm_text2: str) -> Tuple[float, float, float]:
    """
    Computes lexical similarity scores between two normalized strings.
    
    Returns:
        composite_lexical: Weighted composite lexical score [0.0 to 1.0]
        token_sort_score: RapidFuzz token sort ratio [0.0 to 1.0]
        levenshtein_score: RapidFuzz ratio [0.0 to 1.0]
    """
    if not norm_text1 or not norm_text2:
        return 0.0, 0.0, 0.0
        
    if norm_text1 == norm_text2:
        return 1.0, 1.0, 1.0
        
    # RapidFuzz returns 0-100, normalize to 0.0-1.0
    ts_ratio = fuzz.token_sort_ratio(norm_text1, norm_text2) / 100.0
    lev_ratio = fuzz.ratio(norm_text1, norm_text2) / 100.0
    jaccard_3g = ngram_jaccard(norm_text1, norm_text2, 3)
    
    # Composite: token sort is primary (handles word re-ordering), backed by character n-grams
    composite = round(0.50 * ts_ratio + 0.30 * lev_ratio + 0.20 * jaccard_3g, 4)
    
    return composite, round(ts_ratio, 4), round(lev_ratio, 4)
