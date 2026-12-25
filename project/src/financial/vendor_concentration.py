"""
Vendor Procurement & Concentration Analysis Module
SIH26102 — Phase 3C Financial Anomaly Analytics Layer

Computes economic concentration metrics:
- Vendor district market share
- Herfindahl-Hirschman Index (HHI) for Districts and Implementing Agencies (IDAs)
- Vendor dominance indicators (>= 30% and >= 70%)
- Integration with work-level and transaction-level matrices

GOVERNANCE NOTE:
High vendor concentration is an analytical signal of market structure, NOT proof
of collusion, corruption, or fraud. Many districts have limited local vendor ecosystems
or use framework contracts.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from .constants import (
    HIGH_VENDOR_MARKET_SHARE,
    EXTREME_VENDOR_MARKET_SHARE,
    MIN_DISTRICT_TRANSACTIONS_FOR_SHARE,
    HIGH_IDA_HHI_THRESHOLD,
    EXTREME_IDA_HHI_THRESHOLD
)


def compute_vendor_concentration(
    df_tx: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """
    Computes district and IDA vendor concentration metrics, HHI, and assigns flags.
    
    Args:
        df_tx: Transaction-level DataFrame (15,000 rows)
        
    Returns:
        df_tx_enriched: Transactions with mapped HHI and concentration flags
        df_dist_hhi: District-level concentration summary table
        df_ida_hhi: IDA-level concentration summary table
        summary: Concentration census dictionary
    """
    tx = df_tx.copy()
    
    # 1. District-Level Vendor Aggregations
    dist_stats = []
    for (st, dt), grp in tx.groupby(["state", "district"]):
        tot_amt = grp["fund_disbursed_amount"].sum()
        n_tx = len(grp)
        n_vendors = grp["vendor_name"].nunique()
        
        if tot_amt <= 0:
            continue
            
        v_sums = grp.groupby("vendor_name")["fund_disbursed_amount"].sum()
        v_shares = v_sums / tot_amt
        hhi = float((v_shares * 100.0).pow(2).sum())
        top_v = str(v_shares.idxmax())
        top_share = float(v_shares.max())
        
        # Categorize HHI (Antitrust DOJ / public procurement standards)
        if n_tx < MIN_DISTRICT_TRANSACTIONS_FOR_SHARE:
            hhi_cat = "INSUFFICIENT_SAMPLE (<10 tx)"
        elif hhi < 1500.0:
            hhi_cat = "UNCONCENTRATED"
        elif hhi < 2500.0:
            hhi_cat = "MODERATELY_CONCENTRATED"
        elif hhi < 5000.0:
            hhi_cat = "HIGHLY_CONCENTRATED"
        else:
            hhi_cat = "EXTREMELY_CONCENTRATED"
            
        dist_stats.append({
            "state": st,
            "district": dt,
            "district_tx_count": n_tx,
            "district_unique_vendors": n_vendors,
            "district_total_expenditure": round(tot_amt, 2),
            "district_vendor_hhi": round(hhi, 2),
            "district_hhi_category": hhi_cat,
            "district_top_vendor_name": top_v,
            "district_top_vendor_share": round(top_share, 4)
        })
        
    df_dist_hhi = pd.DataFrame(dist_stats)
    
    # 2. IDA-Level Vendor Concentration
    ida_stats = []
    for (st, dt, ida), grp in tx.groupby(["state", "district", "authority_designation"]):
        tot_amt = grp["fund_disbursed_amount"].sum()
        n_tx = len(grp)
        n_vendors = grp["vendor_name"].nunique()
        
        if tot_amt <= 0:
            continue
            
        v_sums = grp.groupby("vendor_name")["fund_disbursed_amount"].sum()
        v_shares = v_sums / tot_amt
        hhi = float((v_shares * 100.0).pow(2).sum())
        top_v = str(v_shares.idxmax())
        top_share = float(v_shares.max())
        
        if n_tx < MIN_DISTRICT_TRANSACTIONS_FOR_SHARE:
            hhi_cat = "INSUFFICIENT_SAMPLE (<10 tx)"
        elif hhi < 2500.0:
            hhi_cat = "MODERATELY_CONCENTRATED"
        else:
            hhi_cat = "HIGHLY_CONCENTRATED"
            
        ida_stats.append({
            "state": st,
            "district": dt,
            "authority_designation": ida,
            "ida_tx_count": n_tx,
            "ida_unique_vendors": n_vendors,
            "ida_total_expenditure": round(tot_amt, 2),
            "ida_vendor_hhi": round(hhi, 2),
            "ida_hhi_category": hhi_cat,
            "ida_top_vendor_name": top_v,
            "ida_top_vendor_share": round(top_share, 4)
        })
        
    df_ida_hhi = pd.DataFrame(ida_stats)
    
    # 3. Enrich Transactions with District HHI & Vendor Dominance
    tx = tx.merge(
        df_dist_hhi[[
            "state", "district", "district_tx_count",
            "district_vendor_hhi", "district_hhi_category"
        ]],
        on=["state", "district"],
        how="left"
    )
    
    # Calculate each vendor's actual district expenditure share
    # (recomputing exactly to ensure zero drift)
    tx_grp = tx.groupby(["state", "district", "vendor_name"])["fund_disbursed_amount"].transform("sum")
    dist_tot = tx.groupby(["state", "district"])["fund_disbursed_amount"].transform("sum")
    tx["vendor_district_share_calc"] = np.where(
        dist_tot > 0,
        (tx_grp / dist_tot).round(4),
        0.0
    )
    
    # Use recomputed share or existing feature
    share_col = tx["vendor_district_share_calc"]
    has_sample = tx["district_tx_count"] >= MIN_DISTRICT_TRANSACTIONS_FOR_SHARE
    
    tx["is_high_vendor_district_share"] = (
        has_sample & (share_col >= HIGH_VENDOR_MARKET_SHARE)
    ).astype(int)
    
    tx["is_extreme_vendor_district_share"] = (
        has_sample & (share_col >= EXTREME_VENDOR_MARKET_SHARE)
    ).astype(int)
    
    # 4. Summary Census
    summary = {
        "districts_analyzed": len(df_dist_hhi),
        "districts_with_adequate_sample": int((df_dist_hhi["district_tx_count"] >= MIN_DISTRICT_TRANSACTIONS_FOR_SHARE).sum()),
        "districts_highly_concentrated_hhi_2500": int(
            ((df_dist_hhi["district_tx_count"] >= MIN_DISTRICT_TRANSACTIONS_FOR_SHARE) &
             (df_dist_hhi["district_vendor_hhi"] >= 2500.0)).sum()
        ),
        "districts_extremely_concentrated_hhi_5000": int(
            ((df_dist_hhi["district_tx_count"] >= MIN_DISTRICT_TRANSACTIONS_FOR_SHARE) &
             (df_dist_hhi["district_vendor_hhi"] >= 5000.0)).sum()
        ),
        "transactions_with_high_vendor_share": int(tx["is_high_vendor_district_share"].sum()),
        "transactions_with_extreme_vendor_share": int(tx["is_extreme_vendor_district_share"].sum()),
        "idas_analyzed": len(df_ida_hhi)
    }
    
    return tx, df_dist_hhi, df_ida_hhi, summary
