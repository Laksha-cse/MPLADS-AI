"""
Constants and Policy Thresholds for Delay Detection & Stagnation Analytics
SIH26102 — Phase 3B Delay Analytics Layer
"""

# Fixed snapshot reference date corresponding to the latest observed record in the export batch
SNAPSHOT_REFERENCE_DATE = "2026-08-27"

# MoSPI (Ministry of Statistics and Programme Implementation) administrative guideline benchmark
# NOTE: This is an administrative guideline benchmark for district review, NOT legal proof of violation.
MOSPI_SANCTION_GUIDELINE_DAYS = 75

# Severe administrative sanction delay benchmark (approx 6 months)
SEVERE_SANCTION_DELAY_DAYS = 180

# Annual administrative delay benchmark (1 year)
ANNUAL_DELAY_DAYS = 365

# Extreme multi-year stagnation benchmark (2 years)
EXTREME_STAGNATION_DAYS = 730

# Minimum observation count required to calculate stable peer-group percentiles
# Groups with N < MIN_PEER_GROUP_SIZE fall back to the national category baseline
MIN_PEER_GROUP_SIZE = 10

# Delay classification tiers for governance reporting
DELAY_TIERS = ["NORMAL", "LONG", "VERY_LONG", "EXTREME"]
