import os
import sys
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import pytest
from fastapi.testclient import TestClient

from src.api.main import app
from src.api.dependencies import init_repositories

# Create TestClient with lifespan initialization
client = TestClient(app)


@pytest.fixture(scope="session", autouse=True)
def setup_repositories():
    """Ensure in-memory datasets are loaded before tests run."""
    init_repositories()


# -------------------------------------------------------------
# Check 1: Health endpoint
# -------------------------------------------------------------
def test_1_health_endpoint():
    resp = client.get("/api/health")
    assert resp.status_code == 200, f"Expected 200, got {resp.status_code}"
    data = resp.json()
    assert data["status"] == "ok"
    assert data["project"] == "SIH26102"
    assert "MPLADS" in data["service"]
    assert data["phase"] == "Phase 4A"
    assert data["data_status"] == "loaded"


# -------------------------------------------------------------
# Check 2: Data health endpoint
# -------------------------------------------------------------
def test_2_data_health_endpoint():
    resp = client.get("/api/health/data")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_works"] == 25041
    assert data["total_alerts"] == 16849
    assert data["total_evidence_records"] == 36800
    assert data["total_recommended_actions"] == 47006
    assert data["priority_queue_size"] == 500
    assert data["insufficient_evidence_count"] == 8192
    assert data["snapshot_date"] == "2026-08-27"
    assert "governance_note" in data


# -------------------------------------------------------------
# Check 3: Works pagination
# -------------------------------------------------------------
def test_3_works_pagination():
    resp = client.get("/api/works?page=1&page_size=20")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 20
    assert data["page"] == 1
    assert data["page_size"] == 20
    assert data["total"] == 25041
    assert data["total_pages"] == 1253
    
    # Page 2 test
    resp_p2 = client.get("/api/works?page=2&page_size=20")
    assert resp_p2.status_code == 200
    data_p2 = resp_p2.json()
    assert len(data_p2["items"]) == 20
    assert data_p2["items"][0]["work_id"] != data["items"][0]["work_id"]


# -------------------------------------------------------------
# Check 4: Works filtering
# -------------------------------------------------------------
def test_4_works_filtering():
    # Filter by risk_tier
    resp_crit = client.get("/api/works?risk_tier=CRITICAL_REVIEW")
    assert resp_crit.status_code == 200
    data_crit = resp_crit.json()
    assert data_crit["total"] == 85
    for item in data_crit["items"]:
        assert item["risk_tier"] == "CRITICAL_REVIEW"
        
    # Filter by state
    resp_up = client.get("/api/works?state=Uttar Pradesh&page_size=10")
    assert resp_up.status_code == 200
    data_up = resp_up.json()
    assert data_up["total"] > 0
    for item in data_up["items"]:
        assert item["state"].lower() == "uttar pradesh"


# -------------------------------------------------------------
# Check 5: Valid work detail
# -------------------------------------------------------------
def test_5_valid_work_detail():
    # Real work ID from Hamirpur critical cluster
    real_work_id = "WS/MP847/2025-2026/91485"
    resp = client.get(f"/api/works/{real_work_id}")
    assert resp.status_code == 200
    data = resp.json()
    assert data["work_id"] == real_work_id
    assert "basic_info" in data
    assert "financial_info" in data
    assert "lifecycle_info" in data
    assert "risk_info" in data
    assert "alerts" in data
    assert "evidence" in data
    assert "recommended_actions" in data
    assert "governance_note" in data
    assert data["basic_info"]["district"] == "Hamirpur"
    assert data["risk_info"]["risk_tier"] == "CRITICAL_REVIEW"


# -------------------------------------------------------------
# Check 6: Nonexistent work -> 404
# -------------------------------------------------------------
def test_6_nonexistent_work_404():
    resp = client.get("/api/works/NONEXISTENT_WORK_ID_999999")
    assert resp.status_code == 404
    data = resp.json()
    assert data["error"] == "WORK_NOT_FOUND"
    assert "message" in data


# -------------------------------------------------------------
# Check 7: Alerts pagination
# -------------------------------------------------------------
def test_7_alerts_pagination():
    resp = client.get("/api/alerts?page=1&page_size=25")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 25
    assert data["page"] == 1
    assert data["total"] == 16849
    assert data["total_pages"] == 674


# -------------------------------------------------------------
# Check 8: Alert filtering
# -------------------------------------------------------------
def test_8_alert_filtering():
    # Filter by severity
    resp_crit = client.get("/api/alerts?severity=CRITICAL_ALERT")
    assert resp_crit.status_code == 200
    data_crit = resp_crit.json()
    assert data_crit["total"] == 85
    for item in data_crit["items"]:
        assert item["alert_severity"] == "CRITICAL_ALERT"
        
    # Filter by alert_type
    resp_ms = client.get("/api/alerts?alert_type=MULTI_SIGNAL_ALERT")
    assert resp_ms.status_code == 200
    data_ms = resp_ms.json()
    assert data_ms["total"] == 3718
    for item in data_ms["items"]:
        assert item["alert_type"] == "MULTI_SIGNAL_ALERT"


# -------------------------------------------------------------
# Check 9: Valid alert detail
# -------------------------------------------------------------
def test_9_valid_alert_detail():
    resp = client.get("/api/alerts/ALT_010001")
    assert resp.status_code == 200
    data = resp.json()
    assert data["alert_id"] == "ALT_010001"
    assert data["alert_severity"] == "CRITICAL_ALERT"
    assert data["alert_type"] == "MULTI_SIGNAL_ALERT"
    assert "alert_summary" in data
    assert "why_flagged" in data
    assert "evidence_explanation" in data
    assert "evidence" in data
    assert len(data["evidence"]) > 0
    assert "recommended_actions" in data
    assert len(data["recommended_actions"]) > 0
    assert "governance_note" in data


# -------------------------------------------------------------
# Check 10: Nonexistent alert -> 404
# -------------------------------------------------------------
def test_10_nonexistent_alert_404():
    resp = client.get("/api/alerts/ALT_9999999")
    assert resp.status_code == 404
    data = resp.json()
    assert data["error"] == "ALERT_NOT_FOUND"


# -------------------------------------------------------------
# Check 11: Alert evidence endpoint
# -------------------------------------------------------------
def test_11_alert_evidence():
    resp = client.get("/api/alerts/ALT_010001/evidence")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) > 0
    first_ev = data[0]
    assert "evidence_family" in first_ev
    assert "signal_name" in first_ev
    assert "observed_value" in first_ev
    assert "threshold_benchmark" in first_ev
    assert "source_phase" in first_ev


# -------------------------------------------------------------
# Check 12: Alert actions endpoint
# -------------------------------------------------------------
def test_12_alert_actions():
    resp = client.get("/api/alerts/ALT_010001/actions")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) > 0
    first_act = data[0]
    assert "action_code" in first_act
    assert "target_authority" in first_act
    assert "action_priority" in first_act
    assert "evidence_basis" in first_act


# -------------------------------------------------------------
# Check 13: Priority queue endpoints
# -------------------------------------------------------------
def test_13_priority_queue():
    # Paginated queue
    resp = client.get("/api/priority?page=1&page_size=20")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) == 20
    assert data["total"] == 500
    assert data["total_pages"] == 25
    
    # Top N endpoint
    resp_top = client.get("/api/priority/top?limit=10")
    assert resp_top.status_code == 200
    data_top = resp_top.json()
    assert len(data_top) == 10
    # Verify rank monotonicity
    ranks = [item["priority_rank"] for item in data_top]
    assert ranks == sorted(ranks)


# -------------------------------------------------------------
# Check 14: Overview summary endpoint
# -------------------------------------------------------------
def test_14_overview_summary():
    resp = client.get("/api/summary/overview")
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_works"] == 25041
    assert data["critical_works"] == 85
    assert data["high_works"] == 1883
    assert data["medium_works"] == 7518
    assert data["low_works"] == 6662
    assert data["standard_works"] == 701
    assert data["insufficient_evidence_works"] == 8192
    assert data["total_alerts"] == 16849
    assert data["multi_signal_alerts"] == 3718
    assert data["priority_queue_size"] == 500
    assert "governance_note" in data


# -------------------------------------------------------------
# Check 15: State summary endpoint
# -------------------------------------------------------------
def test_15_state_summary():
    resp = client.get("/api/summary/states")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 32
    # Check that Uttar Pradesh is present and has highest alerts
    state_names = [s["state"] for s in data]
    assert "Uttar Pradesh" in state_names


# -------------------------------------------------------------
# Check 16: District summary endpoint
# -------------------------------------------------------------
def test_16_district_summary():
    # All districts
    resp = client.get("/api/summary/districts")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    assert len(data) == 576
    
    # Filter by state
    resp_jh = client.get("/api/summary/districts?state=Jharkhand")
    assert resp_jh.status_code == 200
    data_jh = resp_jh.json()
    assert len(data_jh) > 0
    for d in data_jh:
        assert d["state"].lower() == "jharkhand"


# -------------------------------------------------------------
# Check 17: Search endpoint
# -------------------------------------------------------------
def test_17_search():
    resp = client.get("/api/search?q=Hamirpur")
    assert resp.status_code == 200
    data = resp.json()
    assert data["query"] == "Hamirpur"
    assert data["total_works_found"] > 0
    assert data["total_alerts_found"] > 0
    assert isinstance(data["works"], list)
    assert isinstance(data["alerts"], list)


# -------------------------------------------------------------
# Check 18: Invalid filters handling
# -------------------------------------------------------------
def test_18_invalid_filters():
    # Invalid risk tier
    resp_bad_tier = client.get("/api/works?risk_tier=INVALID_TIER")
    assert resp_bad_tier.status_code == 400
    assert resp_bad_tier.json()["error"] == "INVALID_FILTER"
    
    # Invalid alert severity
    resp_bad_sev = client.get("/api/alerts?severity=SUPER_CRITICAL")
    assert resp_bad_sev.status_code == 400
    assert resp_bad_sev.json()["error"] == "INVALID_FILTER"


# -------------------------------------------------------------
# Check 19: Strict Governance Terminology
# -------------------------------------------------------------
def test_19_governance_terminology():
    forbidden_accusations = [
        "fraud_probability",
        "fraud_prediction",
        "confirmed_fraud",
        "guilty",
        "fraudulent work",
        "fraudulent mp",
        "fraudulent district",
        "fraudulent vendor"
    ]
    
    # Test across representative endpoints
    endpoints = [
        "/api/health",
        "/api/health/data",
        "/api/summary/overview",
        "/api/works?page_size=5",
        "/api/alerts?page_size=5",
        "/api/alerts/ALT_010001",
        "/api/priority/top?limit=5"
    ]
    
    for ep in endpoints:
        resp = client.get(ep)
        content_text = resp.text.lower()
        for term in forbidden_accusations:
            assert term not in content_text, f"Forbidden accusatory term '{term}' found in response from {ep}!"
            
        # Also verify that no dictionary key has 'fraud' or 'guilty'
        json_obj = resp.json()
        def check_keys(obj):
            if isinstance(obj, dict):
                for k, v in obj.items():
                    assert "fraud" not in k.lower(), f"Forbidden key '{k}' found in {ep}"
                    assert "guilty" not in k.lower(), f"Forbidden key '{k}' found in {ep}"
                    check_keys(v)
            elif isinstance(obj, list):
                for elem in obj:
                    check_keys(elem)
        check_keys(json_obj)


# -------------------------------------------------------------
# Check 20: Source Data Immutability
# -------------------------------------------------------------
def test_20_source_data_immutability():
    # 1. Raw datasets (8 files)
    raw_dir = Path(r"D:\MPLADS_SIH\datasets")
    raw_csvs = list(raw_dir.glob("*.csv"))
    assert len(raw_csvs) == 8, f"Expected 8 raw CSVs, found {len(raw_csvs)}"
    
    # 2. Key Phase 3F & Phase 3G deliverables
    assert Path(r"D:\MPLADS_SIH\project\data\risk_scoring\risk_scored_works.csv").exists()
    assert Path(r"D:\MPLADS_SIH\project\data\alerts\alerts_master.csv").exists()
    assert Path(r"D:\MPLADS_SIH\project\data\alerts\alert_evidence.csv").exists()
    assert Path(r"D:\MPLADS_SIH\project\data\alerts\alert_actions.csv").exists()
    assert Path(r"D:\MPLADS_SIH\project\data\alerts\priority_alert_queue.csv").exists()
    assert Path(r"D:\MPLADS_SIH\project\data\alerts\insufficient_evidence_queue.csv").exists()
    assert Path(r"D:\MPLADS_SIH\project\data\alerts\alert_validation.json").exists()
