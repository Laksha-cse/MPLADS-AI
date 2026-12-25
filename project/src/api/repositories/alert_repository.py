"""
In-Memory Alert Repository for Phase 4A API
SIH26102 — Problem Statement SIH26102

Provides read-only, indexed access to all 16,849 master alerts,
36,800 supporting evidence records, 47,006 administrative actions,
500 priority review candidates, and 8,192 insufficient evidence records.
"""

import logging
from typing import Optional, List, Dict, Any, Tuple
from collections import defaultdict
import pandas as pd
import numpy as np

from ..config import settings

logger = logging.getLogger("AlertRepository")


class AlertRepository:
    """Read-only in-memory repository for alerts, evidence, actions, and queues."""

    def __init__(self):
        self._df_alerts: pd.DataFrame = pd.DataFrame()
        self._df_evidence: pd.DataFrame = pd.DataFrame()
        self._df_actions: pd.DataFrame = pd.DataFrame()
        self._df_priority: pd.DataFrame = pd.DataFrame()
        self._df_insufficient: pd.DataFrame = pd.DataFrame()
        
        self._alert_map: Dict[str, Dict[str, Any]] = {}
        self._evidence_by_alert: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self._actions_by_alert: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self._alerts_by_work: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self._evidence_by_work: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self._actions_by_work: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        
        self._is_loaded: bool = False

    def load_data(self) -> None:
        """Loads and pre-indexes all alert datasets into memory."""
        logger.info("Initializing AlertRepository from disk...")
        
        # 1. Ingest Master Alerts
        df_alerts = pd.read_csv(settings.ALERTS_MASTER_PATH, low_memory=False)
        df_alerts["risk_score"] = pd.to_numeric(df_alerts["risk_score"], errors="coerce").fillna(0.0)
        df_alerts["evidence_coverage"] = pd.to_numeric(df_alerts["evidence_coverage"], errors="coerce").fillna(0.0)
        df_alerts["priority_rank"] = pd.to_numeric(df_alerts["priority_rank"], errors="coerce").fillna(0).astype(int)
        df_alerts["retrospective_flag"] = pd.to_numeric(df_alerts["retrospective_flag"], errors="coerce").fillna(0).astype(int)
        df_alerts["cross_signal_escalation_flag"] = pd.to_numeric(df_alerts["cross_signal_escalation_flag"], errors="coerce").fillna(0).astype(int)
        df_alerts["independent_high_signal_family_count"] = pd.to_numeric(df_alerts["independent_high_signal_family_count"], errors="coerce").fillna(0).astype(int)
        
        # Build search text for alerts with friendly IDs
        def get_short_id(wid):
            s = str(wid).strip()
            if s.startswith("WS/"):
                parts = s.split("/")
                return f"wrk-{parts[-1]} #{parts[-1]}" if len(parts) >= 4 else ""
            elif "SURR_REC_" in s:
                parts = s.split("_")
                return f"prop-{parts[-1]} #{parts[-1]}" if len(parts) >= 3 else ""
            return ""

        df_alerts["_short_id"] = df_alerts["work_id"].apply(get_short_id)
        df_alerts["_search_text"] = (
            df_alerts["_short_id"] + " " +
            df_alerts["alert_id"].astype(str) + " " +
            df_alerts["work_id"].astype(str) + " " +
            df_alerts["alert_summary"].fillna("").astype(str) + " " +
            df_alerts["why_flagged"].fillna("").astype(str) + " " +
            df_alerts["district"].fillna("").astype(str) + " " +
            df_alerts["state"].fillna("").astype(str)
        ).str.lower()
        
        self._df_alerts = df_alerts
        
        # 2. Ingest Itemized Evidence
        df_evidence = pd.read_csv(settings.ALERT_EVIDENCE_PATH, low_memory=False)
        df_evidence["family_normalized_score"] = pd.to_numeric(df_evidence["family_normalized_score"], errors="coerce").fillna(0.0)
        df_evidence["is_high_strength_signal"] = pd.to_numeric(df_evidence["is_high_strength_signal"], errors="coerce").fillna(0).astype(int)
        df_evidence["is_retrospective"] = pd.to_numeric(df_evidence["is_retrospective"], errors="coerce").fillna(0).astype(int)
        if "evidence_id" not in df_evidence.columns:
            df_evidence["evidence_id"] = [f"EVD_{i+1:06d}" for i in range(len(df_evidence))]
        self._df_evidence = df_evidence
        
        # 3. Ingest Itemized Actions
        df_actions = pd.read_csv(settings.ALERT_ACTIONS_PATH, low_memory=False)
        self._df_actions = df_actions
        
        # 4. Ingest Priority Queue
        df_priority = pd.read_csv(settings.PRIORITY_QUEUE_PATH, low_memory=False)
        df_priority["risk_score"] = pd.to_numeric(df_priority["risk_score"], errors="coerce").fillna(0.0)
        df_priority["queue_rank"] = pd.to_numeric(df_priority["queue_rank"], errors="coerce").fillna(0).astype(int)
        df_priority["_search_text"] = (
            df_priority["alert_id"].astype(str) + " " +
            df_priority["work_id"].astype(str) + " " +
            df_priority["alert_summary"].fillna("").astype(str) + " " +
            df_priority["district"].fillna("").astype(str) + " " +
            df_priority["state"].fillna("").astype(str)
        ).str.lower()
        self._df_priority = df_priority
        
        # 5. Ingest Insufficient Evidence Queue
        df_insufficient = pd.read_csv(settings.INSUFFICIENT_QUEUE_PATH, low_memory=False)
        self._df_insufficient = df_insufficient
        
        # 6. Build In-Memory Index Maps
        alert_records = df_alerts.to_dict(orient="records")
        self._alert_map = {r["alert_id"]: r for r in alert_records}
        self._work_alias_map: Dict[str, str] = {}
        
        for r in alert_records:
            wid = str(r["work_id"]).strip()
            self._alerts_by_work[wid].append(r)
            # Register aliases
            if wid.startswith("WS/"):
                parts = wid.split("/")
                if len(parts) >= 4:
                    serial = parts[-1].lower()
                    self._work_alias_map[serial] = wid
                    self._work_alias_map[f"wrk-{serial}"] = wid
            elif "SURR_REC_" in wid:
                surr_parts = wid.split("_")
                if len(surr_parts) >= 3:
                    serial = surr_parts[-1].lower()
                    self._work_alias_map[serial] = wid
                    self._work_alias_map[f"prop-{serial}"] = wid
            
        evidence_records = df_evidence.to_dict(orient="records")
        for r in evidence_records:
            self._evidence_by_alert[r["alert_id"]].append(r)
            self._evidence_by_work[r["work_id"]].append(r)
            
        action_records = df_actions.to_dict(orient="records")
        for r in action_records:
            self._actions_by_alert[r["alert_id"]].append(r)
            self._actions_by_work[r["work_id"]].append(r)
            
        self._is_loaded = True
        logger.info(
            f"AlertRepository loaded: {len(self._df_alerts):,} alerts, "
            f"{len(self._df_evidence):,} evidence records, "
            f"{len(self._df_actions):,} actions, "
            f"{len(self._df_priority):,} priority items, "
            f"{len(self._df_insufficient):,} insufficient records."
        )

    def _resolve_work_id(self, work_id: str) -> str:
        """Resolves alias or friendly ID to canonical work_id."""
        if not work_id:
            return ""
        clean = str(work_id).strip()
        if clean in self._alerts_by_work:
            return clean
        clean_lower = clean.lower().lstrip("#")
        return self._work_alias_map.get(clean_lower, clean)

    def count_alerts(self) -> int:
        return len(self._df_alerts)

    def count_evidence(self) -> int:
        return len(self._df_evidence)

    def count_actions(self) -> int:
        return len(self._df_actions)

    def count_priority(self) -> int:
        return len(self._df_priority)

    def count_insufficient(self) -> int:
        return len(self._df_insufficient)

    def get_alert_by_id(self, alert_id: str) -> Optional[Dict[str, Any]]:
        """O(1) retrieval of an alert record by alert_id."""
        return self._alert_map.get(alert_id)

    def get_evidence_for_alert(self, alert_id: str) -> List[Dict[str, Any]]:
        """O(1) retrieval of itemized evidence items for an alert_id."""
        return self._evidence_by_alert.get(alert_id, [])

    def get_actions_for_alert(self, alert_id: str) -> List[Dict[str, Any]]:
        """O(1) retrieval of itemized administrative actions for an alert_id."""
        return self._actions_by_alert.get(alert_id, [])

    def get_alerts_for_work(self, work_id: str) -> List[Dict[str, Any]]:
        """O(1) retrieval of all alerts associated with a work_id."""
        target = self._resolve_work_id(work_id)
        return self._alerts_by_work.get(target, [])

    def get_evidence_for_work(self, work_id: str) -> List[Dict[str, Any]]:
        """O(1) retrieval of all evidence items associated with a work_id."""
        target = self._resolve_work_id(work_id)
        return self._evidence_by_work.get(target, [])

    def get_actions_for_work(self, work_id: str) -> List[Dict[str, Any]]:
        """O(1) retrieval of all actions associated with a work_id."""
        target = self._resolve_work_id(work_id)
        return self._actions_by_work.get(target, [])

    def list_alerts(
        self,
        page: int = 1,
        page_size: int = 25,
        severity: Optional[str] = None,
        alert_type: Optional[str] = None,
        state: Optional[str] = None,
        district: Optional[str] = None,
        risk_tier: Optional[str] = None,
        multi_signal: Optional[bool] = None,
        retrospective: Optional[bool] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], int]:
        """
        Filters and paginates master alerts.
        Returns (items, total_count).
        """
        if not self._is_loaded:
            return [], 0
            
        df = self._df_alerts
        mask = pd.Series(True, index=df.index)
        
        if severity:
            mask &= (df["alert_severity"] == severity)
        if alert_type:
            mask &= (df["alert_type"] == alert_type)
        if state:
            mask &= (df["state"].str.lower() == state.lower())
        if district:
            mask &= (df["district"].str.lower() == district.lower())
        if risk_tier:
            mask &= (df["risk_tier"] == risk_tier)
        if multi_signal is not None:
            if multi_signal:
                mask &= (df["alert_type"] == "MULTI_SIGNAL_ALERT") | (df["cross_signal_escalation_flag"] == 1)
            else:
                mask &= (df["alert_type"] != "MULTI_SIGNAL_ALERT") & (df["cross_signal_escalation_flag"] == 0)
        if retrospective is not None:
            mask &= (df["retrospective_flag"] == (1 if retrospective else 0))
        if search:
            q = search.strip().lower()
            mask &= df["_search_text"].str.contains(q, regex=False, na=False)
            
        filtered_df = df[mask]
        total = len(filtered_df)
        
        # Sort by priority_rank ascending
        sorted_df = filtered_df.sort_values(by=["priority_rank", "alert_id"], ascending=[True, True])
        
        start = (page - 1) * page_size
        end = start + page_size
        paged_df = sorted_df.iloc[start:end]
        
        items = paged_df.to_dict(orient="records")
        return items, total

    def list_priority_queue(
        self,
        page: int = 1,
        page_size: int = 25,
        severity: Optional[str] = None,
        state: Optional[str] = None,
        district: Optional[str] = None,
        search: Optional[str] = None
    ) -> Tuple[List[Dict[str, Any]], int]:
        """Filters and paginates the top operational priority review queue."""
        if not self._is_loaded:
            return [], 0
            
        df = self._df_priority
        mask = pd.Series(True, index=df.index)
        
        if severity:
            mask &= (df["alert_severity"] == severity)
        if state:
            mask &= (df["state"].str.lower() == state.lower())
        if district:
            mask &= (df["district"].str.lower() == district.lower())
        if search:
            q = search.strip().lower()
            mask &= df["_search_text"].str.contains(q, regex=False, na=False)
            
        filtered_df = df[mask]
        total = len(filtered_df)
        
        sorted_df = filtered_df.sort_values(by=["queue_rank"], ascending=True)
        
        start = (page - 1) * page_size
        end = start + page_size
        paged_df = sorted_df.iloc[start:end]
        
        items = paged_df.to_dict(orient="records")
        return items, total

    def get_top_priority(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Returns the highest priority queue records up to limit."""
        if not self._is_loaded:
            return []
        top_df = self._df_priority.head(min(limit, 100))
        return top_df.to_dict(orient="records")

    def search_alerts(self, query: str, limit: int = 25) -> List[Dict[str, Any]]:
        """Fast keyword search across alert records limited to top results."""
        if not self._is_loaded or not query:
            return []
            
        q = query.strip().lower()
        mask = self._df_alerts["_search_text"].str.contains(q, regex=False, na=False)
        matched = self._df_alerts[mask].sort_values(
            by=["priority_rank"],
            ascending=True
        ).head(limit)
        
        return matched.to_dict(orient="records")
