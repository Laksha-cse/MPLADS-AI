"""
Smoke Test Script for Phase 4A Backend API
SIH26102 — Problem Statement SIH26102

Verifies all required endpoints from Step 23 against real dataset IDs.
"""

import sys
import time
from pathlib import Path
from fastapi.testclient import TestClient

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.api.main import app
from src.api.dependencies import init_repositories

def run_smoke_tests():
    print("=" * 80)
    print("STARTING PHASE 4A API SMOKE TESTS")
    print("=" * 80)
    
    t_start = time.time()
    init_repositories()
    client = TestClient(app)
    
    real_work_id = "WS/MP847/2025-2026/91485"
    real_alert_id = "ALT_010001"
    
    test_endpoints = [
        ("GET", "/api/health", None),
        ("GET", "/api/health/data", None),
        ("GET", "/api/summary/overview", None),
        ("GET", "/api/summary/states", None),
        ("GET", "/api/summary/districts", None),
        ("GET", "/api/summary/alert-types", None),
        ("GET", "/api/works?page=1&page_size=5", None),
        ("GET", f"/api/works/{real_work_id}", None),
        ("GET", "/api/alerts?page=1&page_size=5", None),
        ("GET", f"/api/alerts/{real_alert_id}", None),
        ("GET", f"/api/alerts/{real_alert_id}/evidence", None),
        ("GET", f"/api/alerts/{real_alert_id}/actions", None),
        ("GET", "/api/priority?page=1&page_size=5", None),
        ("GET", "/api/priority/top?limit=5", None),
        ("GET", "/api/search?q=Hamirpur&limit=5", None),
        ("GET", "/docs", None),
        ("GET", "/openapi.json", None)
    ]
    
    all_passed = True
    print(f"{'Method':<6} {'Endpoint':<45} {'Status':<8} {'Latency':<10} {'Result'}")
    print("-" * 80)
    
    for method, ep, params in test_endpoints:
        t0 = time.time()
        resp = client.get(ep, params=params)
        lat_ms = (time.time() - t0) * 1000
        
        status_ok = resp.status_code == 200
        res_str = "PASS" if status_ok else f"FAIL ({resp.status_code})"
        if not status_ok:
            all_passed = False
            
        print(f"{method:<6} {ep:<45} {resp.status_code:<8} {lat_ms:>6.1f}ms   {res_str}")
        
    print("-" * 80)
    t_total = time.time() - t_start
    print(f"Total Smoke Test Execution Time: {t_total:.2f}s")
    if all_passed:
        print("[SUCCESS] All 17 endpoints passed smoke testing successfully!")
    else:
        print("[FAILED] One or more endpoints failed smoke testing.")
        sys.exit(1)

if __name__ == "__main__":
    run_smoke_tests()
