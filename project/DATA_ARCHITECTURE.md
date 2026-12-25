# Smart India Hackathon (SIH 2026) — Problem Statement SIH26102
## AI-Powered Detection of Anomalies, Fraud and Inefficiencies in MPLAD Scheme Implementation
### Unified Data Lakehouse & Analytical Data Architecture (Phase 1 Verified)

**Document Version:** 1.1 (Phase 1 Verified)  
**Target Storage Engine:** SQLite / DuckDB / PostgreSQL  
**ETL Framework:** Python / Pandas / Polars / SQL  
**Scope:** Architectural blueprint for unifying the 8 MPLADS datasets (45,000 active records) into an analytics-ready warehouse  

---

## 1. Architecture Overview & High-Level Philosophy

The 8 MPLADS datasets represent discrete snapshots of a four-stage public procurement lifecycle:
$$\text{Works Recommended} \longrightarrow \text{Works Sanctioned} \longrightarrow \text{Expenditure Disbursements} \longrightarrow \text{Works Completed}$$

Because the data originates from two distinct parliamentary chambers (Lok Sabha and Rajya Sabha) and exhibits varying degrees of formatting consistency, we adopt a **Multi-Tier Medallion Architecture (Bronze $\to$ Silver $\to$ Gold)**:

```
+---------------------------------------------------------------------------------------------------+
|                                      BRONZE TIER (RAW DATA LAKE)                                  |
|  - 8 Immutable Raw CSV Files in D:\MPLADS_SIH\datasets (45,008 raw rows)                          |
|  - Strips exactly 8 portal footer rows ('Grand Total')                                            |
|  - Preserves exact source schema and strings                                                      |
+---------------------------------------------------------------------------------------------------+
                                                  │
                                                  ▼
+---------------------------------------------------------------------------------------------------+
|                                    SILVER TIER (CLEANED & NORMALIZED)                             |
|  - Exactly 45,000 active records normalized across Lok Sabha and Rajya Sabha                      |
|  - Clean Work ID extracted via regex: WS/MP.../YYYY-YYYY/...                                      |
|  - Currency cleaned: commas stripped, numeric float conversion                                    |
|  - Dates parsed: ISO YYYY-MM-DD standardization                                                   |
|  - Schema harmonization: Rajya Sabha and Lok Sabha aligned                                        |
|  - Implementing District Authority (IDA) split: District + Authority Designation                  |
+---------------------------------------------------------------------------------------------------+
                                                  │
                                                  ▼
+---------------------------------------------------------------------------------------------------+
|                                    GOLD TIER (ENTERPRISE STAR SCHEMA)                             |
|  - FACT_WORKS_MASTER: Unified single row per unique Work ID across all lifecycle stages           |
|  - FACT_EXPENDITURE: Granular vendor disbursement ledger (1:N with Work Master)                   |
|  - DIM_MP: Member of Parliament dimension                                                         |
|  - DIM_IDA: Implementing District Authority & District dimension                                  |
|  - DIM_CATEGORY: Standardized work sectors                                                        |
|  - FACT_AUDIT_FLAGS: Precomputed anomaly, delay, duplicate, and risk indicators                   |
+---------------------------------------------------------------------------------------------------+
```

---

## 2. Entity-Relationship Diagram (ERD)

The Gold Tier conforms to a dimensional Star Schema with two fact tables (`FACT_WORKS_MASTER` for project lifecycle tracking and `FACT_EXPENDITURE` for transaction-level audit):

```mermaid
erDiagram
    DIM_PARLIAMENT_MEMBER ||--o{ FACT_WORKS_MASTER : recommends
    DIM_DISTRICT_IDA ||--o{ FACT_WORKS_MASTER : administers
    DIM_WORK_CATEGORY ||--o{ FACT_WORKS_MASTER : categorizes
    FACT_WORKS_MASTER ||--o{ FACT_EXPENDITURE : funds
    FACT_WORKS_MASTER ||--o{ FACT_AUDIT_FLAGS : evaluates
    DIM_VENDOR ||--o{ FACT_EXPENDITURE : receives

    DIM_PARLIAMENT_MEMBER {
        string mp_id PK "MP Code or Hash"
        string mp_name "Full MP Name"
        string chamber "Lok Sabha or Rajya Sabha"
        string constituency "Constituency (LS) or NA"
        string state "Represented State"
        string membership_type "Elected or Nominated"
        string tenure_bracket "E.g. 2022-2028"
    }

    DIM_DISTRICT_IDA {
        string ida_id PK "Surrogate IDA Key"
        string district_name "Clean District Name"
        string authority_designation "DM / DC / DPO"
        string state "State / UT"
    }

    DIM_WORK_CATEGORY {
        string category_id PK "Category Code"
        string category_group "Normal / Trust / Repair"
        string sub_category "Standardized Sector Title"
    }

    DIM_VENDOR {
        string vendor_id PK "Surrogate Vendor Key"
        string vendor_name "Clean Vendor Name"
        string vendor_type "Commercial / Panchayat / Govt"
    }

    FACT_WORKS_MASTER {
        string work_id PK "WS/MP.../YYYY-YYYY/..."
        string chamber "Lok Sabha or Rajya Sabha"
        string mp_id FK
        string ida_id FK
        string category_id FK
        string state "State"
        string work_title "Work Category Title"
        string work_description "Detailed Scope Text"
        date recommended_date "Stage 1 Date"
        date sanction_date "Stage 2 Date"
        date completion_date "Stage 3 Date"
        float recommended_amount "₹"
        float sanction_amount "₹"
        float disbursed_amount_at_completion "₹"
        string current_work_status "Sanctioned / Physical Inspection / Completed"
        boolean is_completed "True if in Completed dataset"
        int days_recommend_to_sanction "Computed Delay Metric"
        int days_sanction_to_completion "Computed Duration Metric"
    }

    FACT_EXPENDITURE {
        string transaction_id PK "Surrogate Transaction ID"
        string work_id FK "WS/MP.../YYYY-YYYY/..."
        string vendor_id FK
        string ida_id FK
        date expenditure_date "Transaction Date"
        float fund_disbursed_amount "₹"
        string payment_status "Payment Success / In-Progress"
        string chamber "Lok Sabha or Rajya Sabha"
    }

    FACT_AUDIT_FLAGS {
        string flag_id PK
        string work_id FK
        boolean is_sanction_delayed "Empirical or Rule >75 Days"
        boolean is_extreme_sanction_delayed ">180 Days"
        boolean is_completion_delayed "Above 90th percentile peer duration"
        boolean is_cost_discrepancy "Amount Discrepancy"
        boolean is_potential_similar_work "Text Cosine Similarity > 0.85"
        boolean is_vendor_monopoly "Vendor Concentration Outlier"
        boolean is_trust_society_flag "Requires Annual Ceiling Review"
        float composite_risk_score "0.00 to 100.00 Risk Index"
        string triage_priority "LOW / MEDIUM / HIGH / CRITICAL"
    }
```

---

## 3. Relational Database Schema (SQL DDL Specification)

```sql
-- 1. Member of Parliament Dimension
CREATE TABLE dim_parliament_member (
    mp_id VARCHAR(64) PRIMARY KEY,
    mp_name VARCHAR(255) NOT NULL,
    chamber VARCHAR(32) NOT NULL, -- 'Lok Sabha' or 'Rajya Sabha'
    constituency VARCHAR(255),    -- NULL for Rajya Sabha
    state VARCHAR(128) NOT NULL,
    membership_type VARCHAR(64),  -- 'Elected MP' or 'Nominated MP'
    tenure_bracket VARCHAR(64)    -- Extracted e.g. '2022-2028'
);

-- 2. Implementing District Authority (IDA) Dimension
CREATE TABLE dim_district_ida (
    ida_id VARCHAR(64) PRIMARY KEY,
    raw_ida_text VARCHAR(512) NOT NULL,
    district_name VARCHAR(255) NOT NULL,
    authority_designation VARCHAR(255) NOT NULL,
    state VARCHAR(128) NOT NULL
);

-- 3. Work Category Dimension
CREATE TABLE dim_work_category (
    category_id VARCHAR(64) PRIMARY KEY,
    work_category VARCHAR(128) NOT NULL, -- 'Normal/Others', 'Trust and Society', etc.
    work_sector_name VARCHAR(512) NOT NULL -- Standardized Sector Name
);

-- 4. Vendor Dimension
CREATE TABLE dim_vendor (
    vendor_id VARCHAR(64) PRIMARY KEY,
    vendor_name VARCHAR(512) NOT NULL,
    state VARCHAR(128)
);

-- 5. Master Work Lifecycle Fact Table (One record per unique project)
CREATE TABLE fact_works_master (
    work_id VARCHAR(128) PRIMARY KEY, -- Cleaned 'WS/MP.../YYYY-YYYY/...'
    chamber VARCHAR(32) NOT NULL,
    mp_id VARCHAR(64) NOT NULL REFERENCES dim_parliament_member(mp_id),
    ida_id VARCHAR(64) NOT NULL REFERENCES dim_district_ida(ida_id),
    category_id VARCHAR(64) REFERENCES dim_work_category(category_id),
    state VARCHAR(128) NOT NULL,
    constituency VARCHAR(255),
    work_title VARCHAR(512),
    work_description TEXT,
    
    -- Project Lifecycle Dates
    recommended_date DATE,
    sanction_date DATE,
    completion_date DATE,
    
    -- Project Financials (in ₹)
    recommended_amount NUMERIC(15, 2),
    sanction_amount NUMERIC(15, 2),
    disbursed_at_completion NUMERIC(15, 2),
    
    -- Workflow Status
    work_status VARCHAR(128),
    is_completed BOOLEAN DEFAULT FALSE,
    has_image_recorded BOOLEAN DEFAULT FALSE,
    
    -- Calculated Metrics
    days_to_sanction INTEGER,
    days_to_completion INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 6. Granular Expenditure Disbursements Fact Table (1:N with Works Master)
CREATE TABLE fact_expenditure_disbursements (
    transaction_id VARCHAR(64) PRIMARY KEY,
    work_id VARCHAR(128) NOT NULL REFERENCES fact_works_master(work_id),
    vendor_id VARCHAR(64) NOT NULL REFERENCES dim_vendor(vendor_id),
    ida_id VARCHAR(64) NOT NULL REFERENCES dim_district_ida(ida_id),
    expenditure_date DATE NOT NULL,
    fund_disbursed_amount NUMERIC(15, 2) NOT NULL,
    payment_status VARCHAR(64) NOT NULL, -- 'Payment Success' or 'Payment In-Progress'
    chamber VARCHAR(32) NOT NULL,
    source_row_number INTEGER
);

-- 7. Precomputed Forensic Audit Flags & Triage Scores
CREATE TABLE fact_audit_risk_flags (
    work_id VARCHAR(128) PRIMARY KEY REFERENCES fact_works_master(work_id),
    flag_sanction_delayed BOOLEAN DEFAULT FALSE,    -- Sanction > 75 days (MoSPI benchmark)
    flag_extreme_sanction_delay BOOLEAN DEFAULT FALSE, -- Sanction > 180 days
    flag_duration_outlier BOOLEAN DEFAULT FALSE,    -- Completion > 90th percentile peer duration
    flag_cost_discrepancy VARCHAR(32),              -- 'None', 'Sanction Cut', 'Discrepancy'
    cost_deviation_amount NUMERIC(15, 2),
    flag_potential_similar_work BOOLEAN DEFAULT FALSE, -- Text similarity > 0.85 in same district
    duplicate_cluster_id VARCHAR(64),
    duplicate_similarity_score NUMERIC(5, 4),
    flag_high_vendor_concentration BOOLEAN DEFAULT FALSE,
    flag_stalled_in_progress BOOLEAN DEFAULT FALSE, -- In physical inspection with high time lag
    flag_trust_society_review BOOLEAN DEFAULT FALSE, -- Flagged for verifying annual MP ceiling
    composite_risk_score NUMERIC(5, 2) NOT NULL,    -- 0.00 to 100.00
    triage_priority VARCHAR(16) NOT NULL            -- 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'
);
```

---

## 4. End-to-End ETL / Data Pipeline Architecture

```
[8 Raw CSV Datasets - 45,008 Rows] 
         │
         ▼
[Step 1: Ingestion & Validation]
  ├── Strip exactly 8 'Grand Total' footer rows
  ├── Verify active data row count == 45,000
  └── Strip BOM, null bytes, non-breaking spaces ( )
         │
         ▼
[Step 2: Identifier Sanitization Engine]
  ├── Regex Work ID Extractor: WS/MP.../YYYY-YYYY/...
  ├── Whitespace and internal tab stripper: WS/	 MP... -> WS/MP...
  └── Assign surrogate UUID for unsanctioned works (prefix NA-)
         │
         ▼
[Step 3: Dimensional Decomposition]
  ├── Parse IDA: "DISTRICT(DESIGNATION_IDA)" -> district, designation
  ├── Parse MP: Name, tenure brackets e.g. "(2022-2028)"
  └── Normalize Work Categories & Clean Currency Strings
         │
         ▼
[Step 4: Lifecycle Consolidation (Full Outer Join)]
  ├── Works Recommended (Stage 1)
  ├── FULL OUTER JOIN Works Sanctioned (Stage 2) ON clean_work_id
  ├── FULL OUTER JOIN Works Completed (Stage 3) ON clean_work_id
  └── LEFT JOIN Aggregated Expenditure Totals ON clean_work_id
         │
         ▼
[Step 5: Feature Engineering & Forensic Scoring]
  ├── Calculate duration metrics (days_to_sanction, days_to_completion)
  ├── Compute TF-IDF / Embedding similarity matrix on Work Descriptions
  ├── Calculate IDA vendor concentration HHI (Herfindahl-Hirschman Index)
  └── Multi-factor Weighted Risk Score Computation (0-100)
         │
         ▼
[Step 6: Loading into Star Schema Database]
  └── Ingest into SQLite / DuckDB / PostgreSQL
```

---

## 5. Analytical Feature Store & Forensic Analytics

To support SIH26102 forensic analytics and executive dashboard visualizations, the pipeline computes the following derived metrics:

| Feature Name | Computation Formula | Target Forensic Task | Governance Classification |
|---|---|---|---|
| `sanction_lag_days` | `sanction_date - recommended_date` | Delay Bottleneck Detection | Data-derived metric |
| `statutory_delay_ratio` | `sanction_lag_days / 75.0` | Administrative Guideline Monitoring | MoSPI benchmark rule |
| `completion_lag_days` | `completion_date - sanction_date` | Execution Velocity Modeling | Data-derived metric |
| `peer_duration_percentile` | Percentile within `(Category, State)` peer group | Non-Parametric Delay Benchmark | Data-derived statistical model |
| `disbursed_to_sanction_ratio`| `disbursed_at_completion / sanction_amount` | Budget Utilization Profile | Data-derived financial metric |
| `text_cosine_similarity` | Max cosine similarity against peer works in same IDA | Potential Duplicate / Similar Work Flag | NLP triage indicator |
| `vendor_market_share` | $\frac{\text{Vendor Disbursements in IDA}}{\text{Total IDA Disbursements}}$ | Vendor Concentration Monitoring | Statistical market share |
| `status_staleness_days` | Current Date - `sanction_date` for non-completed works | Stalled Project Alerting | Operational monitoring |
| `composite_risk_score` | Weighted sum of normalized risk components | Executive Triage & Priority Audit | Composite decision support index |

---

## 6. Implementation Readiness & Transition Plan

This data architecture directly solves the real data limitations identified in our profiling:
1. **Handles Missing Work IDs:** Provides deterministic surrogate keys for `NA-` unsanctioned proposals.
2. **Handles Disjoint Cohorts:** The dimensional model cleanly links multi-year expenditure installments without requiring every historical work to be in the completed snapshot.
3. **Harmonizes House Divergence:** Reconciles the Lok Sabha `Constituency` column and Rajya Sabha `Elected/Nominated` column cleanly into `dim_parliament_member`.
4. **Isolates Clean Data from Raw:** Guarantees zero alteration to the 8 original CSV files while building a clean, enterprise-grade data warehouse.
