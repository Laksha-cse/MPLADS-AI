"""
Configuration Settings for Phase 4A Backend API
SIH26102 — AI-Powered Detection of Anomalies, Fraud and Inefficiencies in MPLAD Scheme Implementation
"""

import os
from pathlib import Path
from pydantic import BaseModel

# Base project directory
BASE_DIR = Path(r"D:\MPLADS_SIH\project")
DATA_DIR = BASE_DIR / "data"

class Settings(BaseModel):
    # App Metadata
    PROJECT_ID: str = "SIH26102"
    APP_TITLE: str = "MPLADS AI Monitoring Decision-Support API"
    APP_DESCRIPTION: str = (
        "AI-assisted risk-based monitoring and administrative decision-support API "
        "for the Members of Parliament Local Area Development Scheme (MPLADS). "
        "Transforms validated machine learning and analytical indicators into explainable, "
        "prioritized review alerts for district administrative authorities."
    )
    APP_VERSION: str = "1.0.0"
    PHASE: str = "Phase 4A"
    SNAPSHOT_DATE: str = "2026-08-27"
    
    # Governance Statement
    GOVERNANCE_NOTE: str = (
        "This information is decision-support output. Alerts are not findings of "
        "fraud, corruption, misconduct, or financial wrongdoing. AI-generated alerts "
        "must be validated using official records, documentary evidence, physical "
        "inspection where appropriate, and due administrative process."
    )
    
    # Dataset File Paths (Read-Only Source of Truth)
    CLEAN_WORKS_PATH: Path = DATA_DIR / "clean" / "works_master.csv"
    RISK_SCORED_WORKS_PATH: Path = DATA_DIR / "risk_scoring" / "risk_scored_works.csv"
    ALERTS_MASTER_PATH: Path = DATA_DIR / "alerts" / "alerts_master.csv"
    ALERT_EVIDENCE_PATH: Path = DATA_DIR / "alerts" / "alert_evidence.csv"
    ALERT_ACTIONS_PATH: Path = DATA_DIR / "alerts" / "alert_actions.csv"
    PRIORITY_QUEUE_PATH: Path = DATA_DIR / "alerts" / "priority_alert_queue.csv"
    INSUFFICIENT_QUEUE_PATH: Path = DATA_DIR / "alerts" / "insufficient_evidence_queue.csv"
    ALERT_SUMMARY_PATH: Path = DATA_DIR / "alerts" / "alert_summary.csv"
    ALERT_STATE_SUMMARY_PATH: Path = DATA_DIR / "alerts" / "alert_state_summary.csv"
    ALERT_DISTRICT_SUMMARY_PATH: Path = DATA_DIR / "alerts" / "alert_district_summary.csv"
    ALERT_TIER_SUMMARY_PATH: Path = DATA_DIR / "alerts" / "alert_tier_summary.csv"
    
    # Server Defaults
    HOST: str = "127.0.0.1"
    PORT: int = 8000
    DEFAULT_PAGE: int = 1
    DEFAULT_PAGE_SIZE: int = 25
    MAX_PAGE_SIZE: int = 100

settings = Settings()
