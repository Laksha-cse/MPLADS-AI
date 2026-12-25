"""
Constants and Policy Thresholds for Duplicate / Similar Work Detection
SIH26102 — Phase 3D Duplicate Detection Analytics Layer
"""

# Text Similarity Thresholds
EXACT_MATCH_THRESHOLD = 1.0
HIGH_LEXICAL_THRESHOLD = 0.85
MEDIUM_LEXICAL_THRESHOLD = 0.70
MIN_CANDIDATE_SIMILARITY = 0.65

# Minimum Character Length to Consider Non-Trivial Description
MIN_DESC_CHAR_LENGTH = 8

# Composite Similarity Score Thresholds (0 to 100 Scale)
CRITICAL_SIMILARITY_THRESHOLD = 80.0
HIGH_SIMILARITY_THRESHOLD = 60.0
MEDIUM_SIMILARITY_THRESHOLD = 40.0
LOW_SIMILARITY_THRESHOLD = 20.0

# Mutually Exclusive Similarity Tiers
SIMILARITY_TIERS = [
    "CRITICAL_SIMILARITY",
    "HIGH_SIMILARITY",
    "MEDIUM_SIMILARITY",
    "LOW_SIMILARITY"
]

# Legitimate Similarity Classifications
CLASSIFICATION_TYPES = [
    "LIKELY_SAME_PHYSICAL_WORK_CANDIDATE",
    "LEGITIMATE_REPEATED_WORK_TYPE",
    "GENERIC_DESCRIPTION_SIMILARITY",
    "INSUFFICIENT_EVIDENCE"
]

# Common generic template terms in MPLADS (often repeated legitimately across villages)
GENERIC_TEMPLATE_KEYWORDS = [
    "high mast", "semi high mast", "street light", "solar light",
    "led light", "cc road", "c.c. road", "cement concrete road",
    "purchase of books", "periodicals for libraries", "drinking water",
    "borewell", "hand pump", "community hall", "community bhawan",
    "boundary wall", "shed", "installation of", "construction of",
    "renovation of", "repair of"
]

# Date Proximity Thresholds (Days)
TIGHT_DATE_PROXIMITY_DAYS = 90
MODERATE_DATE_PROXIMITY_DAYS = 180
ANNUAL_DATE_PROXIMITY_DAYS = 365

# Financial Amount Proximity Thresholds (Percentage Difference)
TIGHT_AMOUNT_TOLERANCE_PCT = 0.05    # <= 5% difference
MODERATE_AMOUNT_TOLERANCE_PCT = 0.15 # <= 15% difference
