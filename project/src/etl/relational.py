"""
Relational Modeling Module for MPLADS Datasets (High-Performance Vectorized & Dict-Indexed)
Constructs normalized relational tables:
- works_recommended (11,000 rows)
- works_sanctioned (10,000 rows)
- works_completed (9,000 rows)
- expenditures (15,000 rows)
- works_master (Consolidated project-level master record: exactly 25,041 unique works)
- Dimension/lookup tables: dim_parliament_member, dim_district_ida, dim_vendor
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, Any
from .transform import (
    clean_str,
    extract_work_id,
    parse_ida,
    parse_mp,
    parse_date,
    parse_amount,
    clean_work_category,
    generate_surrogate_id
)


def is_valid_id(val: Any) -> bool:
    """Helper to verify if an ID string is non-null, non-empty, and not NaN."""
    if pd.isna(val) or val is None:
        return False
    s = str(val).strip()
    return s != '' and s.lower() not in ['nan', 'none', 'null']


def build_works_recommended(raw_dfs: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Builds the unified works_recommended table (11,000 records)."""
    rows = []
    
    for filename in [
        "Works Recommended (Lok Sabha).csv",
        "Works Recommended (Rajya Sabha).csv"
    ]:
        df = raw_dfs[filename]
        chamber = df['chamber'].iloc[0]
        records = df.to_dict(orient='records')
        
        for r in records:
            rec_id = f"REC_{chamber[:2].upper()}_{int(r['source_row_id']):05d}"
            
            w_col = 'WORK' if 'WORK' in r else 'Work'
            raw_work = r.get(w_col)
            clean_id, title, status_code, reason = extract_work_id(raw_work)
            
            raw_ida = r.get('IDA')
            dist, desig = parse_ida(raw_ida)
            
            raw_mp = r.get("Hon'ble Members of Parliament")
            mp_name, tenure = parse_mp(raw_mp)
            
            constituency = clean_str(r.get('Constituency'))
            membership_type = clean_str(r.get('Elected/Nominated'))
            if chamber == 'Lok Sabha' and not membership_type:
                membership_type = 'Elected MP'
                
            cat_col = 'Work category' if 'Work category' in r else 'Work Category'
            category = clean_work_category(r.get(cat_col))
            
            desc_col = 'Work description' if 'Work description' in r else 'Work Description'
            description = clean_str(r.get(desc_col))
            
            rec_date = parse_date(r.get('Recommended date'))
            sanc_date = parse_date(r.get('Sanction Date'))
            
            amt_col = [c for c in r.keys() if 'amount' in c.lower()][0]
            amt = parse_amount(r.get(amt_col))
            
            # Deterministic unique surrogate key for unsanctioned proposals
            surrogate_id = clean_id if clean_id else f"SURR_{rec_id}"
            
            rows.append({
                "rec_record_id": rec_id,
                "work_id": clean_id,
                "work_id_status": status_code,
                "surrogate_work_id": surrogate_id,
                "chamber": chamber,
                "state": clean_str(r.get('State')),
                "raw_ida": clean_str(raw_ida),
                "district": dist,
                "authority_designation": desig,
                "mp_name": mp_name,
                "mp_tenure": tenure,
                "constituency": constituency,
                "membership_type": membership_type,
                "work_category": category,
                "work_title": title,
                "work_description": description,
                "recommended_date": rec_date,
                "sanction_date": sanc_date,
                "recommended_amount": amt,
                "source_dataset": filename,
                "source_row_id": str(r['source_row_id'])
            })
            
    df_rec = pd.DataFrame(rows)
    return df_rec


def build_works_sanctioned(raw_dfs: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Builds the unified works_sanctioned table (10,000 records)."""
    rows = []
    
    for filename in [
        "Works Sanctioned (Lok Sabha).csv",
        "Works Sanctioned (Rajya Sabha).csv"
    ]:
        df = raw_dfs[filename]
        chamber = df['chamber'].iloc[0]
        records = df.to_dict(orient='records')
        
        for r in records:
            sanc_id = f"SANC_{chamber[:2].upper()}_{int(r['source_row_id']):05d}"
            
            raw_work = r.get('Work')
            clean_id, title, status_code, reason = extract_work_id(raw_work)
            
            raw_ida = r.get('IDA')
            dist, desig = parse_ida(raw_ida)
            
            raw_mp = r.get("Hon'ble Members of Parliament")
            mp_name, tenure = parse_mp(raw_mp)
            
            constituency = clean_str(r.get('Constituency'))
            membership_type = clean_str(r.get('Elected/Nominated'))
            if chamber == 'Lok Sabha' and not membership_type:
                membership_type = 'Elected MP'
                
            cat_col = 'Work category' if 'Work category' in r else 'Work Category'
            category = clean_work_category(r.get(cat_col))
            
            desc_col = 'Work description' if 'Work description' in r else 'Work Description'
            description = clean_str(r.get(desc_col))
            
            rec_date = parse_date(r.get('Recommended date'))
            sanc_date = parse_date(r.get('Sanction Date'))
            
            amt = parse_amount(r.get('Sanction Amount ( ₹ )'))
            status = clean_str(r.get('Work Status'))
            
            days_to_sanc = None
            if rec_date and sanc_date:
                try:
                    d_rec = pd.to_datetime(rec_date)
                    d_sanc = pd.to_datetime(sanc_date)
                    days_to_sanc = int((d_sanc - d_rec).days)
                except Exception:
                    pass
                    
            rows.append({
                "sanc_record_id": sanc_id,
                "work_id": clean_id,
                "chamber": chamber,
                "state": clean_str(r.get('State')),
                "raw_ida": clean_str(raw_ida),
                "district": dist,
                "authority_designation": desig,
                "mp_name": mp_name,
                "mp_tenure": tenure,
                "constituency": constituency,
                "membership_type": membership_type,
                "work_category": category,
                "work_title": title,
                "work_description": description,
                "recommended_date": rec_date,
                "sanction_date": sanc_date,
                "sanction_amount": amt,
                "work_status": status,
                "days_to_sanction": days_to_sanc,
                "source_dataset": filename,
                "source_row_id": str(r['source_row_id'])
            })
            
    df_sanc = pd.DataFrame(rows)
    return df_sanc


def build_works_completed(raw_dfs: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Builds the unified works_completed table (9,000 records)."""
    rows = []
    
    for filename in [
        "Works Completed (Lok Sabha).csv",
        "Works Completed (Rajya Sabha).csv"
    ]:
        df = raw_dfs[filename]
        chamber = df['chamber'].iloc[0]
        records = df.to_dict(orient='records')
        
        for r in records:
            comp_id = f"COMP_{chamber[:2].upper()}_{int(r['source_row_id']):05d}"
            
            raw_work = r.get('Work')
            clean_id, title, status_code, reason = extract_work_id(raw_work)
            
            raw_ida = r.get('IDA')
            dist, desig = parse_ida(raw_ida)
            
            raw_mp = r.get("Hon'ble Members of Parliament")
            mp_name, tenure = parse_mp(raw_mp)
            
            constituency = clean_str(r.get('Constituency'))
            membership_type = clean_str(r.get('Elected/Nominated'))
            if chamber == 'Lok Sabha' and not membership_type:
                membership_type = 'Elected MP'
                
            category = clean_work_category(r.get('Work Category'))
            description = clean_str(r.get('Work Description'))
            
            comp_date = parse_date(r.get('Completion Date'))
            amt = parse_amount(r.get('Amount Disbursed ( ₹ )'))
            
            has_image = False
            raw_img = clean_str(r.get('Image'))
            if raw_img and 'image' in raw_img.lower():
                has_image = True
                
            rows.append({
                "comp_record_id": comp_id,
                "work_id": clean_id,
                "chamber": chamber,
                "state": clean_str(r.get('State')),
                "raw_ida": clean_str(raw_ida),
                "district": dist,
                "authority_designation": desig,
                "mp_name": mp_name,
                "mp_tenure": tenure,
                "constituency": constituency,
                "membership_type": membership_type,
                "work_category": category,
                "work_title": title,
                "work_description": description,
                "completion_date": comp_date,
                "amount_disbursed": amt,
                "has_image_recorded": has_image,
                "source_dataset": filename,
                "source_row_id": str(r['source_row_id'])
            })
            
    df_comp = pd.DataFrame(rows)
    return df_comp


def build_expenditures(raw_dfs: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Builds the unified expenditures table (15,000 records)."""
    rows = []
    
    for filename in [
        "Expenditure on Completed and On-going Works as on Date (Lok Sabha).csv",
        "Expenditure on Completed and On-going Works as on Date (Rajya Sabha).csv"
    ]:
        df = raw_dfs[filename]
        chamber = df['chamber'].iloc[0]
        records = df.to_dict(orient='records')
        
        for r in records:
            exp_id = f"EXP_{chamber[:2].upper()}_{int(r['source_row_id']):05d}"
            
            raw_id = r.get('Work ID')
            clean_id = clean_str(raw_id)
            if clean_id:
                clean_id = clean_id.replace(' ', '').upper()
                
            raw_ida = r.get('IDA')
            dist, desig = parse_ida(raw_ida)
            
            raw_mp = r.get("Hon'ble Members of Parliament")
            mp_name, tenure = parse_mp(raw_mp)
            
            constituency = clean_str(r.get('Constituency'))
            membership_type = clean_str(r.get('Elected/Nominated'))
            if chamber == 'Lok Sabha' and not membership_type:
                membership_type = 'Elected MP'
                
            work_title = clean_str(r.get('Work'))
            exp_date = parse_date(r.get('Expenditure Date'))
            
            vendor = clean_str(r.get('Vendor Name'))
            if vendor:
                vendor = vendor.upper()
                
            pay_status = clean_str(r.get('Payment Status'))
            amt = parse_amount(r.get('Fund Disbursed Amount ( ₹ )'))
            
            rows.append({
                "expenditure_id": exp_id,
                "work_id": clean_id,
                "chamber": chamber,
                "state": clean_str(r.get('State')),
                "raw_ida": clean_str(raw_ida),
                "district": dist,
                "authority_designation": desig,
                "mp_name": mp_name,
                "mp_tenure": tenure,
                "constituency": constituency,
                "membership_type": membership_type,
                "work_title": work_title,
                "expenditure_date": exp_date,
                "vendor_name": vendor,
                "payment_status": pay_status,
                "fund_disbursed_amount": amt,
                "source_dataset": filename,
                "source_row_id": str(r['source_row_id'])
            })
            
    df_exp = pd.DataFrame(rows)
    return df_exp


def build_works_master(
    df_rec: pd.DataFrame,
    df_sanc: pd.DataFrame,
    df_comp: pd.DataFrame,
    df_exp: pd.DataFrame
) -> pd.DataFrame:
    """
    Builds the master works lifecycle table with high performance.
    Consolidates every unique Work ID across Recommended, Sanctioned, Completed,
    and Expenditure datasets, plus unsanctioned proposals with deterministic surrogate keys.
    Total records = exactly 25,041.
    """
    # 1. Aggregate expenditure at work_id level
    exp_summary = df_exp.groupby('work_id').agg(
        total_expenditure_disbursed=('fund_disbursed_amount', 'sum'),
        expenditure_transaction_count=('fund_disbursed_amount', 'count'),
        latest_expenditure_date=('expenditure_date', 'max'),
        primary_vendor=('vendor_name', lambda x: x.mode().iloc[0] if not x.empty and x.mode().size > 0 else None)
    ).to_dict(orient='index')
    
    # Pre-index expenditure first records and sources for fast lookup
    exp_first_records = df_exp.drop_duplicates('work_id').set_index('work_id').to_dict(orient='index')
    exp_sources_by_id = df_exp.groupby('work_id')['source_dataset'].unique().to_dict()
    
    master_records = {}
    
    # 2. Ingest Recommended
    rec_records = df_rec.to_dict(orient='records')
    for r in rec_records:
        valid_id = is_valid_id(r.get('work_id'))
        wid = r['work_id'] if valid_id else r['surrogate_work_id']
        
        if wid not in master_records:
            master_records[wid] = {
                "work_id": r['work_id'] if valid_id else None,
                "surrogate_work_id": r['surrogate_work_id'],
                "work_id_status": r['work_id_status'],
                "chamber": r['chamber'],
                "state": r['state'],
                "district": r['district'],
                "raw_ida": r['raw_ida'],
                "authority_designation": r['authority_designation'],
                "mp_name": r['mp_name'],
                "mp_tenure": r['mp_tenure'],
                "constituency": r['constituency'],
                "membership_type": r['membership_type'],
                "work_category": r['work_category'],
                "work_title": r['work_title'],
                "work_description": r['work_description'],
                "recommended_date": r['recommended_date'],
                "sanction_date": r['sanction_date'],
                "completion_date": None,
                "recommended_amount": r['recommended_amount'],
                "sanction_amount": None,
                "disbursed_at_completion": None,
                "current_work_status": "Sanctioned" if r['sanction_date'] else "Recommended",
                "is_recommended": True,
                "is_sanctioned": bool(r['sanction_date']),
                "is_completed": False,
                "has_expenditure": False,
                "sources": [r['source_dataset']]
            }
        else:
            rec = master_records[wid]
            rec["is_recommended"] = True
            if r['source_dataset'] not in rec["sources"]:
                rec["sources"].append(r['source_dataset'])
                
    # 3. Ingest Sanctioned
    sanc_records = df_sanc.to_dict(orient='records')
    for r in sanc_records:
        wid = r['work_id']
        if wid not in master_records:
            master_records[wid] = {
                "work_id": wid,
                "surrogate_work_id": wid,
                "work_id_status": "VALID_EXTRACTED",
                "chamber": r['chamber'],
                "state": r['state'],
                "district": r['district'],
                "raw_ida": r['raw_ida'],
                "authority_designation": r['authority_designation'],
                "mp_name": r['mp_name'],
                "mp_tenure": r['mp_tenure'],
                "constituency": r['constituency'],
                "membership_type": r['membership_type'],
                "work_category": r['work_category'],
                "work_title": r['work_title'],
                "work_description": r['work_description'],
                "recommended_date": r['recommended_date'],
                "sanction_date": r['sanction_date'],
                "completion_date": None,
                "recommended_amount": None,
                "sanction_amount": r['sanction_amount'],
                "disbursed_at_completion": None,
                "current_work_status": r['work_status'],
                "is_recommended": False,
                "is_sanctioned": True,
                "is_completed": False,
                "has_expenditure": False,
                "sources": [r['source_dataset']]
            }
        else:
            rec = master_records[wid]
            rec["is_sanctioned"] = True
            rec["sanction_date"] = r['sanction_date'] or rec["sanction_date"]
            rec["sanction_amount"] = r['sanction_amount'] or rec["sanction_amount"]
            rec["current_work_status"] = r['work_status'] or rec["current_work_status"]
            if not rec["work_description"] and r['work_description']:
                rec["work_description"] = r['work_description']
            if r['source_dataset'] not in rec["sources"]:
                rec["sources"].append(r['source_dataset'])
                
    # 4. Ingest Completed
    comp_records = df_comp.to_dict(orient='records')
    for r in comp_records:
        wid = r['work_id']
        if wid not in master_records:
            master_records[wid] = {
                "work_id": wid,
                "surrogate_work_id": wid,
                "work_id_status": "VALID_EXTRACTED",
                "chamber": r['chamber'],
                "state": r['state'],
                "district": r['district'],
                "raw_ida": r['raw_ida'],
                "authority_designation": r['authority_designation'],
                "mp_name": r['mp_name'],
                "mp_tenure": r['mp_tenure'],
                "constituency": r['constituency'],
                "membership_type": r['membership_type'],
                "work_category": r['work_category'],
                "work_title": r['work_title'],
                "work_description": r['work_description'],
                "recommended_date": None,
                "sanction_date": None,
                "completion_date": r['completion_date'],
                "recommended_amount": None,
                "sanction_amount": None,
                "disbursed_at_completion": r['amount_disbursed'],
                "current_work_status": "Work Completed",
                "is_recommended": False,
                "is_sanctioned": False,
                "is_completed": True,
                "has_expenditure": False,
                "sources": [r['source_dataset']]
            }
        else:
            rec = master_records[wid]
            rec["is_completed"] = True
            rec["completion_date"] = r['completion_date']
            rec["disbursed_at_completion"] = r['amount_disbursed']
            rec["current_work_status"] = "Work Completed"
            if not rec["work_description"] and r['work_description']:
                rec["work_description"] = r['work_description']
            if r['source_dataset'] not in rec["sources"]:
                rec["sources"].append(r['source_dataset'])
                
    # 5. Attach Expenditure summary & Ingest Expenditure-only works via fast dict lookup
    for wid, exp_info in exp_summary.items():
        if wid in master_records:
            rec = master_records[wid]
            rec["has_expenditure"] = True
            rec["total_expenditure_disbursed"] = exp_info["total_expenditure_disbursed"]
            rec["expenditure_transaction_count"] = exp_info["expenditure_transaction_count"]
            rec["primary_vendor"] = exp_info["primary_vendor"]
            for s in exp_sources_by_id.get(wid, []):
                if s not in rec["sources"]:
                    rec["sources"].append(s)
        else:
            first_r = exp_first_records.get(wid, {})
            master_records[wid] = {
                "work_id": wid,
                "surrogate_work_id": wid,
                "work_id_status": "VALID_EXTRACTED",
                "chamber": first_r.get('chamber'),
                "state": first_r.get('state'),
                "district": first_r.get('district'),
                "raw_ida": first_r.get('raw_ida'),
                "authority_designation": first_r.get('authority_designation'),
                "mp_name": first_r.get('mp_name'),
                "mp_tenure": first_r.get('mp_tenure'),
                "constituency": first_r.get('constituency'),
                "membership_type": first_r.get('membership_type'),
                "work_category": None,
                "work_title": first_r.get('work_title'),
                "work_description": None,
                "recommended_date": None,
                "sanction_date": None,
                "completion_date": None,
                "recommended_amount": None,
                "sanction_amount": None,
                "disbursed_at_completion": None,
                "current_work_status": first_r.get('payment_status'),
                "is_recommended": False,
                "is_sanctioned": False,
                "is_completed": False,
                "has_expenditure": True,
                "total_expenditure_disbursed": exp_info["total_expenditure_disbursed"],
                "expenditure_transaction_count": exp_info["expenditure_transaction_count"],
                "primary_vendor": exp_info["primary_vendor"],
                "sources": list(exp_sources_by_id.get(wid, []))
            }
            
    # 6. Build Master Records
    master_rows = []
    for wid, data in master_records.items():
        if data.get("is_completed"):
            stage = "COMPLETED"
        elif data.get("is_sanctioned"):
            stage = "SANCTIONED"
        elif data.get("is_recommended"):
            stage = "RECOMMENDED"
        elif data.get("has_expenditure"):
            stage = "EXPENDITURE_DISBURSEMENT"
        else:
            stage = "UNKNOWN"
            
        days_sanc = None
        if data.get("recommended_date") and data.get("sanction_date"):
            try:
                days_sanc = int((pd.to_datetime(data["sanction_date"]) - pd.to_datetime(data["recommended_date"])).days)
            except Exception:
                pass
                
        days_comp = None
        if data.get("sanction_date") and data.get("completion_date"):
            try:
                days_comp = int((pd.to_datetime(data["completion_date"]) - pd.to_datetime(data["sanction_date"])).days)
            except Exception:
                pass
                
        data["current_lifecycle_stage"] = stage
        data["days_to_sanction"] = days_sanc
        data["days_to_completion"] = days_comp
        data["total_expenditure_disbursed"] = data.get("total_expenditure_disbursed", 0.0)
        data["expenditure_transaction_count"] = data.get("expenditure_transaction_count", 0)
        data["primary_vendor"] = data.get("primary_vendor", None)
        data["source_datasets"] = "; ".join(data.get("sources", []))
        del data["sources"]
        
        master_rows.append(data)
        
    df_master = pd.DataFrame(master_rows)
    return df_master


def build_dimension_tables(
    df_master: pd.DataFrame,
    df_exp: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Constructs clean dimension/lookup tables:
    - dim_parliament_member
    - dim_district_ida
    - dim_vendor
    """
    # 1. Member of Parliament Dimension
    mp_group = df_master.groupby(['chamber', 'mp_name']).agg(
        state=('state', lambda x: x.mode().iloc[0] if not x.empty and x.mode().size > 0 else None),
        constituency=('constituency', lambda x: x.mode().iloc[0] if not x.empty and x.mode().size > 0 else None),
        membership_type=('membership_type', lambda x: x.mode().iloc[0] if not x.empty and x.mode().size > 0 else None),
        tenure_bracket=('mp_tenure', lambda x: x.dropna().iloc[0] if not x.dropna().empty else None),
        total_works=('surrogate_work_id', 'count'),
        completed_works=('is_completed', 'sum')
    ).reset_index()
    mp_group['mp_id'] = [f"MP_{r['chamber'][:2].upper()}_{i+1:04d}" for i, r in mp_group.iterrows()]
    df_dim_mp = mp_group[['mp_id', 'chamber', 'mp_name', 'state', 'constituency', 'membership_type', 'tenure_bracket', 'total_works', 'completed_works']]
    
    # 2. District IDA Dimension
    ida_group = df_master.groupby(['state', 'district', 'authority_designation']).agg(
        raw_ida=('raw_ida', lambda x: x.mode().iloc[0] if not x.empty and x.mode().size > 0 else None),
        total_works=('surrogate_work_id', 'count')
    ).reset_index()
    ida_group['ida_id'] = [f"IDA_{i+1:04d}" for i in range(len(ida_group))]
    df_dim_ida = ida_group[['ida_id', 'state', 'district', 'authority_designation', 'raw_ida', 'total_works']]
    
    # 3. Vendor Dimension (from expenditures)
    vendor_group = df_exp.groupby('vendor_name').agg(
        total_disbursed_amount=('fund_disbursed_amount', 'sum'),
        transaction_count=('fund_disbursed_amount', 'count'),
        primary_state=('state', lambda x: x.mode().iloc[0] if not x.empty and x.mode().size > 0 else None),
        primary_district=('district', lambda x: x.mode().iloc[0] if not x.empty and x.mode().size > 0 else None)
    ).reset_index()
    vendor_group['vendor_id'] = [f"VEND_{i+1:05d}" for i in range(len(vendor_group))]
    df_dim_vendor = vendor_group[['vendor_id', 'vendor_name', 'primary_state', 'primary_district', 'total_disbursed_amount', 'transaction_count']]
    
    return df_dim_mp, df_dim_ida, df_dim_vendor


def build_relational_tables(raw_dfs: Dict[str, pd.DataFrame]) -> Dict[str, pd.DataFrame]:
    """
    Main orchestration function to transform raw dataframes into all relational tables.
    """
    df_rec = build_works_recommended(raw_dfs)
    df_sanc = build_works_sanctioned(raw_dfs)
    df_comp = build_works_completed(raw_dfs)
    df_exp = build_expenditures(raw_dfs)
    
    df_master = build_works_master(df_rec, df_sanc, df_comp, df_exp)
    df_dim_mp, df_dim_ida, df_dim_vendor = build_dimension_tables(df_master, df_exp)
    
    return {
        "works_master": df_master,
        "works_recommended": df_rec,
        "works_sanctioned": df_sanc,
        "works_completed": df_comp,
        "expenditures": df_exp,
        "dim_parliament_member": df_dim_mp,
        "dim_district_ida": df_dim_ida,
        "dim_vendor": df_dim_vendor
    }
