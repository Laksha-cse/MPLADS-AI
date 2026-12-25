"""
Duplicate and Similar Work Detection Analytics Module
SIH26102 — Phase 3D Analytics Layer
"""

from .constants import (
    EXACT_MATCH_THRESHOLD,
    HIGH_LEXICAL_THRESHOLD,
    MEDIUM_LEXICAL_THRESHOLD,
    MIN_CANDIDATE_SIMILARITY,
    CRITICAL_SIMILARITY_THRESHOLD,
    HIGH_SIMILARITY_THRESHOLD,
    MEDIUM_SIMILARITY_THRESHOLD,
    LOW_SIMILARITY_THRESHOLD,
    SIMILARITY_TIERS,
    CLASSIFICATION_TYPES,
    GENERIC_TEMPLATE_KEYWORDS
)

from .text_normalization import (
    normalize_text,
    extract_tokens,
    prepare_normalized_descriptions
)

from .lexical_similarity import (
    char_ngrams,
    ngram_jaccard,
    compute_lexical_similarity
)

from .semantic_similarity import SemanticLSAModel

from .context_similarity import compute_pair_context

from .candidate_generation import generate_candidate_pairs

from .group_analysis import analyze_duplicate_groups

from .scoring import score_candidate_pair

from .validation import run_duplicate_validation

from .pipeline import run_duplicate_pipeline

__all__ = [
    "EXACT_MATCH_THRESHOLD",
    "HIGH_LEXICAL_THRESHOLD",
    "MEDIUM_LEXICAL_THRESHOLD",
    "MIN_CANDIDATE_SIMILARITY",
    "CRITICAL_SIMILARITY_THRESHOLD",
    "HIGH_SIMILARITY_THRESHOLD",
    "MEDIUM_SIMILARITY_THRESHOLD",
    "LOW_SIMILARITY_THRESHOLD",
    "SIMILARITY_TIERS",
    "CLASSIFICATION_TYPES",
    "GENERIC_TEMPLATE_KEYWORDS",
    "normalize_text",
    "extract_tokens",
    "prepare_normalized_descriptions",
    "char_ngrams",
    "ngram_jaccard",
    "compute_lexical_similarity",
    "SemanticLSAModel",
    "compute_pair_context",
    "generate_candidate_pairs",
    "analyze_duplicate_groups",
    "score_candidate_pair",
    "run_duplicate_validation",
    "run_duplicate_pipeline"
]
