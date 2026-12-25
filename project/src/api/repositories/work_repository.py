"""
In-Memory Work Repository for Phase 4A API
SIH26102 — Problem Statement SIH26102

Provides read-only, indexed access to all 25,041 MPLADS work records.
Merges clean master entity data with authoritative Phase 3F risk scores and alert linkage.
"""

import logging
from typing import Optional, List, Dict, Any, Tuple
import pandas as pd
import numpy as np

from ..config import settings

logger = logging.getLogger("WorkRepository")


def derive_friendly_id(work_id: str) -> str:
    """Derives a human-friendly work identifier (e.g. WRK-91485 or PROP-00012)."""
    wid = str(work_id).strip()
    if wid.startswith("WS/"):
        parts = wid.split("/")
        if len(parts) >= 4:
            return f"WRK-{parts[-1]}"
    elif "SURR_REC_" in wid:
        parts = wid.split("_")
        return f"PROP-{parts[-1]}"
    return f"WRK-{wid}"


class WorkRepository:
    """Read-only in-memory repository for MPLADS work entities."""

    def __init__(self):
        self._df_works: pd.DataFrame = pd.DataFrame()
        self._work_map: Dict[str, Dict[str, Any]] = {}
        self._alias_map: Dict[str, str] = {}
        self._is_loaded: bool = False

    def load_data(self) -> None:
        """Loads and indexes clean works and risk scores into memory."""
        logger.info("Initializing WorkRepository from disk...")
        
        # 1. Ingest clean works master
        df_clean = pd.read_csv(settings.CLEAN_WORKS_PATH, low_memory=False)
        df_clean["work_id"] = df_clean["work_id"].fillna(df_clean["surrogate_work_id"])
        
        # 2. Ingest risk scored works
        df_scored = pd.read_csv(settings.RISK_SCORED_WORKS_PATH, low_memory=False)
        df_scored["work_id"] = df_scored["work_id"].fillna(df_scored["surrogate_work_id"])
        
        # 3. Ingest alerts master to map current alert severity
        df_alerts = pd.read_csv(settings.ALERTS_MASTER_PATH, usecols=["work_id", "alert_severity"], low_memory=False)
        alert_status_map = dict(zip(df_alerts["work_id"], df_alerts["alert_severity"]))
        
        # 4. Merge clean data with risk scores
        # Distinct risk score columns to take from df_scored
        risk_cols = [
            "work_id", "composite_risk_score", "risk_tier", "evidence_coverage_score",
            "primary_risk_driver", "secondary_risk_driver", "evidence_families_triggered",
            "risk_explanation", "recommended_review_action", "retrospective_flag",
            "independent_high_signal_family_count", "cross_signal_escalation_flag",
            "observable_delay_signal", "observable_financial_signal",
            "observable_duplicate_signal", "observable_general_signal"
        ]
        scored_subset = df_scored[[c for c in risk_cols if c in df_scored.columns]]
        
        # Drop duplicates on work_id just in case
        scored_subset = scored_subset.drop_duplicates(subset=["work_id"])
        df_clean = df_clean.drop_duplicates(subset=["work_id"])
        
        df_merged = df_clean.merge(scored_subset, on="work_id", how="left")
        
        # Assign alert_status
        df_merged["alert_status"] = df_merged["work_id"].map(alert_status_map)
        df_merged.loc[df_merged["risk_tier"] == "INSUFFICIENT_EVIDENCE", "alert_status"] = "INSUFFICIENT_EVIDENCE"
        df_merged["alert_status"] = df_merged["alert_status"].fillna("NO_ALERT")
        
        # Ensure numeric columns are cleanly cast
        df_merged["composite_risk_score"] = pd.to_numeric(df_merged["composite_risk_score"], errors="coerce").fillna(0.0)
        df_merged["evidence_coverage_score"] = pd.to_numeric(df_merged["evidence_coverage_score"], errors="coerce").fillna(0.0)
        df_merged["recommended_amount"] = pd.to_numeric(df_merged["recommended_amount"], errors="coerce")
        df_merged["sanction_amount"] = pd.to_numeric(df_merged["sanction_amount"], errors="coerce")
        df_merged["total_expenditure_disbursed"] = pd.to_numeric(df_merged["total_expenditure_disbursed"], errors="coerce")
        df_merged["disbursed_at_completion"] = pd.to_numeric(df_merged["disbursed_at_completion"], errors="coerce")
        
        # Calculate utilization ratio
        sanc = df_merged["sanction_amount"].replace(0, np.nan)
        df_merged["utilization_ratio"] = (df_merged["total_expenditure_disbursed"] / sanc).round(4)
        
        # Derive friendly_id
        df_merged["friendly_id"] = df_merged["work_id"].apply(derive_friendly_id)
        df_merged["display_code"] = "#" + df_merged["friendly_id"]

        # Search index string for fast lowercase matching
        df_merged["_search_text"] = (
            df_merged["friendly_id"].astype(str) + " " +
            df_merged["display_code"].astype(str) + " " +
            df_merged["work_id"].astype(str) + " " +
            df_merged["work_title"].fillna("").astype(str) + " " +
            df_merged["work_description"].fillna("").astype(str) + " " +
            df_merged["mp_name"].fillna("").astype(str) + " " +
            df_merged["constituency"].fillna("").astype(str) + " " +
            df_merged["district"].fillna("").astype(str) + " " +
            df_merged["state"].fillna("").astype(str)
        ).str.lower()
        
        self._df_works = df_merged
        
        # Build O(1) hash map by work_id and alias index
        records = df_merged.to_dict(orient="records")
        self._work_map = {r["work_id"]: r for r in records}
        self._alias_map = {}
        for r in records:
            wid = str(r["work_id"]).strip()
            fid = str(r.get("friendly_id", "")).strip().lower()
            if fid:
                self._alias_map[fid] = wid
                self._alias_map[f"#{fid}"] = wid
                # also map bare serial e.g. 91485
                bare_num = fid.replace("wrk-", "").replace("prop-", "")
                if bare_num:
                    self._alias_map[bare_num] = wid
            # If standard WS/MP847/2025-2026/91485
            parts = wid.split("/")
            if len(parts) >= 4:
                serial = parts[-1].lower()
                self._alias_map[serial] = wid
                self._alias_map[f"wrk-{serial}"] = wid
            elif "SURR_REC_" in wid:
                surr_parts = wid.split("_")
                serial = surr_parts[-1].lower()
                self._alias_map[serial] = wid
                self._alias_map[f"prop-{serial}"] = wid

        self._is_loaded = True
        logger.info(f"WorkRepository loaded {len(self._work_map):,} works and {len(self._alias_map):,} aliases into memory.")

    def count(self) -> int:
        """Returns total count of loaded works."""
        return len(self._df_works)

    def get_by_id(self, work_id: str) -> Optional[Dict[str, Any]]:
        """O(1) retrieval of a work record by work_id, friendly_id, or bare serial."""
        if not work_id:
            return None
        clean_key = str(work_id).strip()
        if clean_key in self._work_map:
            return self._work_map[clean_key]
        clean_lower = clean_key.lower().lstrip("#")
        if clean_lower in self._alias_map:
            return self._work_map.get(self._alias_map[clean_lower])
        if f"wrk-{clean_lower}" in self._alias_map:
            return self._work_map.get(self._alias_map[f"wrk-{clean_lower}"])
        if f"prop-{clean_lower}" in self._alias_map:
            return self._work_map.get(self._alias_map[f"prop-{clean_lower}"])
        return None

    def list_works(
        self,
        page: int = 1,
        page_size: int = 25,
        risk_tier: Optional[str] = None,
        state: Optional[str] = None,
        district: Optional[str] = None,
        chamber: Optional[str] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Filters and paginates works.
        Returns (items, total_count).
        """
        if not self._is_loaded:
            return [], 0
            
        df = self._df_works
        mask = pd.Series(True, index=df.index)
        
        if risk_tier:
            mask &= (df["risk_tier"] == risk_tier)
        if state:
            mask &= (df["state"].str.lower() == state.lower())
        if district:
            mask &= (df["district"].str.lower() == district.lower())
        if chamber:
            mask &= (df["chamber"].str.lower() == chamber.lower())
        if search:
            q = search.strip().lower()
            mask &= df["_search_text"].str.contains(q, regex=False, na=False)
            
        filtered_df = df[mask]
        total = len(filtered_df)
        
        # Sort by composite_risk_score descending, then work_id
        sorted_df = filtered_df.sort_values(
            by=["composite_risk_score", "work_id"],
            ascending=[False, True]
        )
        
        # Paginate
        start = (page - 1) * page_size
        end = start + page_size
        paged_df = sorted_df.iloc[start:end]
        
        items = paged_df.to_dict(orient="records")
        return items, total

    def search_works(self, query: str, limit: int = 25) -> List[Dict[str, Any]]:
        """Fast keyword search across work entities limited to top results."""
        if not self._is_loaded or not query:
            return []
            
        q = query.strip().lower()
        mask = self._df_works["_search_text"].str.contains(q, regex=False, na=False)
        matched = self._df_works[mask].sort_values(
            by=["composite_risk_score"],
            ascending=False
        ).head(limit)
        
        return matched.to_dict(orient="records")
