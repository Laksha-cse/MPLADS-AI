# MPLADS AI Monitoring & Risk Intelligence Dashboard

**Project ID:** SIH26102 — *AI-Powered Detection of Anomalies, Fraud and Inefficiencies in MPLAD Scheme Implementation*  
**Phase:** Phase 4B — Interactive Frontend / Monitoring Dashboard  
**Framework:** React 18 / Vite 5 / Recharts 2 / Lucide-React / JavaScript  
**Backend:** FastAPI (Local Windows Service at `http://127.0.0.1:8000`)  

---

## Statutory Governance & Legal Disclaimer

> [!IMPORTANT]
> **STATUTORY DECISION-SUPPORT NOTICE:**  
> This frontend application serves strictly as an **administrative decision-support system**. All scores, signals, and alerts presented represent **risk indicators requiring human verification**, **not proof of fraud, corruption, financial misuse, or individual guilt**.  
> The system strictly adheres to non-accusatory terminology:
> - Terms such as `fraud`, `corrupt`, or `guilty` are **strictly prohibited** in all UI displays and data models.
> - Indicators are classified as `risk tier`, `review priority`, `potential irregularity`, or `requires administrative verification`.
> - Field verification, documentary inspection, and competent administrative review under official MPLADS Guidelines must precede any audit finding.

---

## Overview

The MPLADS AI Monitoring & Risk Intelligence portal provides an interactive, real-time presentation layer over the 25,041 MPLADS development works and 16,849 explainable decision-support alerts analyzed in Phases 1 through 3G and served via the Phase 4A FastAPI backend.

It is designed for Ministry of Statistics and Programme Implementation (MoSPI) officials, State Nodal Authorities, District Magistrates, and administrative audit teams to rapidly triage high-risk works and inspect underlying empirical evidence.

---

## Prerequisites

- **Node.js:** Node.js v18+ or v20+ LTS (Tested on Node.js v20.18.0)
- **npm:** npm v9+ or v10+ (Tested on npm 10.8.2)
- **Python:** Python 3.10+ (for running the Phase 4A backend API)
- **FastAPI Backend Running:** The frontend requires the Phase 4A API running at `http://127.0.0.1:8000`.

---

## Installation & Setup

1. Open PowerShell and navigate to the `frontend` directory:
   ```powershell
   cd d:\MPLADS_SIH\project\frontend
   ```

2. Install Node dependencies:
   ```powershell
   npm install
   ```

---

## Running the Application

### 1. Ensure Backend is Running
In one terminal window, ensure the FastAPI backend is active:
```powershell
cd d:\MPLADS_SIH\project
python run_api.py
```
*Expected: Backend runs on `http://127.0.0.1:8000` with Swagger docs at `http://127.0.0.1:8000/docs`.*

### 2. Start the Frontend Development Server
In a second terminal window:
```powershell
cd d:\MPLADS_SIH\project\frontend
npm run dev
```
*Expected: Vite server starts at `http://localhost:5173` or `http://127.0.0.1:5173`.*

### 3. Production Build
To create a production-optimized build:
```powershell
npm run build
```
The compiled bundle will be output to `frontend/dist/`.

---

## Environment Configuration

The frontend connects to the backend using the environment variable `VITE_API_BASE_URL`.

Create a `.env` file in `frontend/` if you wish to override the default:
```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```
If omitted, the centralized API client automatically defaults to `http://127.0.0.1:8000`.

---

## Dashboard Pages & Features

| Page Route / Tab | Component | Core Functionality |
| :--- | :--- | :--- |
| **Executive Dashboard** | `Dashboard.jsx` | Macro KPIs (25,041 works, 16,849 alerts, 85 critical), Risk Tier Donut Chart, Top States Alert Volume Chart, Top 5 Priority Review Queue. |
| **Risk Monitoring** | `RiskMonitoring.jsx` | Full multi-dimensional filterable works ledger with server-side pagination, State/District dropdowns, Risk Tier filters, and click-through to dossier. |
| **Alert Center** | `AlertCenter.jsx` | Master alert explorer across 17 archetypes with slide-over review drawer featuring itemized empirical evidence (`EvidencePanel`) and sequenced action directives (`ActionPanel`). |
| **Work Investigation** | `WorkInvestigation.jsx` | 360-degree comprehensive dossier for any Work ID (preloads `WS/MP847/2025-2026/91485`), featuring visual milestone timeline (`WorkTimeline`), budget vs expenditure ledger, and risk driver profile. |
| **Geographic Analysis** | `GeographicAnalysis.jsx` | State-level comparisons across all 32 States/UTs and interactive district drill-down for 576 districts with mean risk scores and alert concentrations. |
| **Global Search** | `SearchResults.jsx` | Bounded cross-entity keyword search across works and alerts with instant navigation. |
| **Audit Methodology** | `Methodology.jsx` | Transparent description of the 5 analytical pipelines (Delay, Financial, Duplicate, General, Composite Risk) and governance guidelines. |

---

## Testing & Quality Assurance

Run the automated end-to-end integration test suite:
```powershell
node test_frontend_integration.js
```
This script validates:
- Production bundle integrity in `dist/`
- Live connectivity to all backend summary, works, alerts, evidence, and actions APIs
- Real work ID lookup (`WS/MP847/2025-2026/91485`)
- Real alert ID lookup (`ALT_010001`)
- Error state and empty state formatting
- 100% absence of forbidden accusatory strings across all source code files

---

## Troubleshooting

1. **"Cannot connect to backend server" message:**
   - Ensure the FastAPI server is running: `python run_api.py`.
   - Verify `http://127.0.0.1:8000/api/health` returns `{"status": "healthy"}`.
2. **Work ID with forward slashes not loading:**
   - The backend route `/api/works/{work_id:path}` natively supports unencoded slashes (e.g., `WS/MP847/2025-2026/91485`). Ensure you use the exact work ID as formatted in the portal.
3. **Node/npm command not found:**
   - Ensure Node.js is added to PATH in PowerShell:
     `$env:Path = "C:\Users\admin\AppData\Local\Programs\nodejs;$env:Path"`.
