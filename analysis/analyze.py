#!/usr/bin/env python3
"""Rebuild the sales analysis, charts and SQLite database from the source snapshot.
Usage from project root: python analysis/analyze.py
No network, credentials or absolute project path is required.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, sqlite3, sys, time
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
import numpy as np
import pandas as pd
from charting import create_charts

ROOT = Path(__file__).resolve().parents[1]
COLUMNS = ['date','region','sales_rep','product_id','category','units_sold','unit_price','revenue','target','discount_pct']
NUMERIC = ['units_sold','unit_price','revenue','target','discount_pct']
TEXT = ['region','sales_rep','product_id','category']
MONEY = ['unit_price','revenue','target']
ASSUMPTIONS = [
    'CU means unspecified currency units; no currency symbol or exchange-rate conversion is assumed.',
    'Each source row is a sales record, not a proven unique order or invoice; no transaction identifier is supplied.',
    'Targets are treated as additive record-level amounts for the prototype. Confirm allocation and grain with the business owner before operational use.',
    'Reported revenue is the canonical measure. It equals units_sold × unit_price for every supplied record; discount_pct is descriptive and is not applied again.',
    'Product IDs are not mapped to one category and representatives are not mapped to one region. Category and region are record-level attributes.',
    'April 2024 is partial (1–9 April). Do not compare its total directly with a complete month or infer annual performance.',
    'Representatives are supplied as REP codes. Data provenance and whether the records are synthetic are not independently established.'
]

def money_sum(series):
    return float(sum((Decimal(str(x)) for x in series), Decimal('0')).quantize(Decimal('.01')))

def clean_data(raw):
    """Type and validate, retaining all records. Never silently impute or deduplicate."""
    if list(raw.columns) != COLUMNS: raise ValueError('Expected exact source schema/order: '+', '.join(COLUMNS))
    if raw.empty: raise ValueError('Dataset is empty')
    df=raw.copy()
    if df.isna().any().any(): raise ValueError('Missing values require review; no automatic imputation')
    for c in TEXT:
        df[c]=df[c].astype(str).str.strip()
        if df[c].eq('').any(): raise ValueError(f'Blank values in {c}')
    dates=pd.to_datetime(df.date.astype(str).str.strip(),format='%Y-%m-%d',errors='coerce')
    if dates.isna().any(): raise ValueError('Invalid ISO date')
    df['date']=dates.dt.strftime('%Y-%m-%d')
    for c in NUMERIC:
        df[c]=pd.to_numeric(df[c],errors='coerce')
        if df[c].isna().any() or not np.isfinite(df[c]).all(): raise ValueError(f'Invalid numeric values in {c}')
        if (df[c]<0).any(): raise ValueError(f'Negative values in {c}')
    if not (df.units_sold%1==0).all(): raise ValueError('units_sold must contain integers')
    df['units_sold']=df.units_sold.astype(int)
    if (df.discount_pct>100).any(): raise ValueError('discount_pct must be between 0 and 100 percentage points')
    # Do not round imported amounts silently: flag unexpected precision.
    for c in MONEY:
        if any(Decimal(str(v))*100 != (Decimal(str(v))*100).to_integral_value() for v in df[c]):
            raise ValueError(f'{c} contains amounts with more than two decimal places')
    if not df.sales_rep.str.fullmatch(r'REP\d+').all(): raise ValueError('Unrecognised representative labels: anonymise before sharing')
    return df

def summarize(df,key):
    groups=df.groupby(key,sort=True).agg(revenue=('revenue','sum'),target=('target','sum'),units_sold=('units_sold','sum'),records=('date','size'),avg_discount_pct=('discount_pct','mean')).reset_index()
    groups['variance']=groups.revenue-groups.target
    groups['attainment_pct']=np.where(groups.target!=0,100*groups.revenue/groups.target,np.nan)
    groups['revenue_share_pct']=100*groups.revenue/df.revenue.sum() if df.revenue.sum() else np.nan
    groups=groups.sort_values('revenue',ascending=False,kind='stable')
    return json.loads(groups.to_json(orient='records',double_precision=10))

def profile_data(raw,df):
    product_map=df.groupby('product_id').category.nunique(); rep_map=df.groupby('sales_rep').region.nunique()
    err=(df.revenue-df.units_sold*df.unit_price).abs()
    return {
        'source_rows':len(raw),'clean_rows':len(df),'rows_removed':0,'columns':len(df.columns),
        'missing_values':{k:int(v) for k,v in raw.isna().sum().items()},
        'exact_duplicate_rows':int(df.duplicated().sum()),
        'dates':{'min':df.date.min(),'max':df.date.max(),'distinct':int(df.date.nunique()),'complete_calendar_span':int(df.date.nunique())==(pd.to_datetime(df.date.max())-pd.to_datetime(df.date.min())).days+1},
        'unique_values':{c:int(df[c].nunique()) for c in TEXT},
        'revenue_formula_mismatches_tolerance_0_005':int((err>0.005).sum()),
        'max_abs_revenue_formula_error':float(err.max()),
        'products_with_multiple_categories':int((product_map>1).sum()),
        'representatives_with_multiple_regions':int((rep_map>1).sum()),
        'product_category_cardinality':{k:int(v) for k,v in product_map.items()},
        'rep_region_cardinality':{k:int(v) for k,v in rep_map.items()},
        'numeric_summary':json.loads(df[NUMERIC].describe().to_json()),
        'policy':'Trim textual whitespace; parse dates/numbers; validate domains; retain all valid rows. Duplicate-like records are flagged, not deleted without a business key.',
        'assumptions':ASSUMPTIONS
    }

def build_metrics(df):
    rev=money_sum(df.revenue);tar=money_sum(df.target);units=int(df.units_sold.sum())
    return {
        'record_count':len(df),'date_start':df.date.min(),'date_end':df.date.max(),'days':int(df.date.nunique()),
        'regions':int(df.region.nunique()),'sales_reps':int(df.sales_rep.nunique()),'products':int(df.product_id.nunique()),'categories':int(df.category.nunique()),
        'revenue':rev,'target':tar,'variance':round(rev-tar,2),'attainment_pct':100*rev/tar if tar else None,
        'units_sold':units,'average_record_revenue':rev/len(df),'realized_revenue_per_unit':rev/units if units else None,
        'average_discount_pct':float(df.discount_pct.mean()),'revenue_weighted_discount_pct':float((df.revenue*df.discount_pct).sum()/rev) if rev else None,
        'records_at_or_above_target':int((df.revenue>=df.target).sum()),
        'record_hit_rate_pct':100*float((df.revenue>=df.target).mean()),
        'discount_units_pearson_r':float(df.discount_pct.corr(df.units_sold)) if df.discount_pct.nunique()>1 and df.units_sold.nunique()>1 else None,
        'currency':'CU (currency not specified in source)',
        'target_grain':'Assumed additive at source-record level; confirm with mentor/business owner',
        'revenue_definition':'Supplied revenue; equals units_sold * unit_price for every supplied row; discount not reapplied'
    }

def write_dictionary(df,out):
    descriptions={
        'date':('date','YYYY-MM-DD','Calendar date assigned to the sales record.','Valid ISO date; observed 2024-01-01 to 2024-04-09.'),
        'region':('text','label','Sales region of this record.','One of Central, East, North, South, West; not a fixed attribute of a representative.'),
        'sales_rep':('text','anonymised identifier','Supplied representative code (REP01–REP20).','Anonymous code retained; the same rep may appear in several regions.'),
        'product_id':('text','identifier','Supplied product identifier (P001–P050); no product names supplied.','Preserve as text. Most IDs appear in several categories; no one-to-one category map is inferred.'),
        'category':('text','label','Category label attached to the record.','Apparel, Electronics, FMCG, Furniture; record-level category.'),
        'units_sold':('integer','units','Non-negative quantity recorded for the sale.','Integer >= 0; source range 1–66.'),
        'unit_price':('decimal(18,2)','CU per unit','Supplied per-unit amount.','Non-negative; currency and tax/discount treatment unspecified. Revenue equals this amount times quantity.'),
        'revenue':('decimal(18,2)','CU','Canonical supplied sales amount used for all headline KPIs.','Non-negative; equals units_sold × unit_price in all 500 rows. Do not apply discount_pct again.'),
        'target':('decimal(18,2)','CU','Supplied comparison amount; assumed additive at source-record level.','Non-negative. No target schedule or period key supplied; confirm business grain. Zero total target yields undefined attainment.'),
        'discount_pct':('decimal(5,1)','percentage points','Supplied discount descriptor: 15.9 means 15.9%, not 0.159%.','0–100; observed 0–24.9. Relationship to price/revenue not documented; descriptive use only.')}
    with Path(out).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=['column_name','data_type','sample_value_1','sample_value_2','sample_value_3','nullable','description','unit','validation_and_notes']);w.writeheader()
        for c in COLUMNS:
            typ,unit,desc,notes=descriptions[c]
            w.writerow(dict(column_name=c,data_type=typ,sample_value_1=df[c].iloc[0],sample_value_2=df[c].iloc[1],sample_value_3=df[c].iloc[2],nullable='No',description=desc,unit=unit,validation_and_notes=notes))

def write_enriched_dictionary(enriched,root):
    path=root/'data'/'data_dictionary.csv'
    with path.open() as f:
        reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
    extra=[
        ('record_id','integer','identifier','Sequential key assigned from source-row order; not a business order ID.','Stable for unchanged source order only.'),
        ('month','text','YYYY-MM','Calendar month derived from date for chronological grouping.','Substring of the validated ISO date.'),
        ('quarter','text','YYYY-Qn','Calendar year and quarter derived from date.','Calendar quarters, not an assumed fiscal calendar.'),
        ('variance','decimal(18,2)','CU','Record revenue less its supplied target allocation.','Rounded to two decimal places; targets assumed record-level additive.'),
        ('attainment_pct','decimal','percentage points','One-record revenue divided by target, multiplied by 100.','Undefined if target is zero. Do not average this column for grouped attainment.')]
    for col,typ,unit,description,notes in extra:
        rows.append(dict(column_name=col,data_type=typ,nullable='Yes' if col=='attainment_pct' else 'No',description=description,unit=unit,validation_and_notes=notes))
    for row in rows:
        for i in range(1,4): row[f'sample_value_{i}']=enriched[row['column_name']].iloc[min(i-1,len(enriched)-1)]
    rows.sort(key=lambda r:list(enriched.columns).index(r['column_name']))
    with (root/'data'/'enriched_data_dictionary.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)

def build_sqlite(df,root):
    path=root/'sql'/'sales.db'
    # Recreate only this generated database; a source file is never modified.
    if path.exists(): path.unlink()
    with sqlite3.connect(path) as conn:
        conn.executescript((root/'sql'/'schema.sql').read_text())
        conn.executemany('INSERT INTO sales VALUES (?,?,?,?,?,?,?,?,?,?,?)',[(i+1,*tuple(r)) for i,r in enumerate(df.itertuples(index=False,name=None))])
        conn.commit()
        got=conn.execute('SELECT COUNT(*), ROUND(SUM(revenue),2), ROUND(SUM(target),2), SUM(units_sold) FROM sales').fetchone()
        expected=(len(df),money_sum(df.revenue),money_sum(df.target),int(df.units_sold.sum()))
        if got!=expected: raise AssertionError(f'SQL reconciliation failed: {got} != {expected}')
    return {'row_count':got[0],'revenue':got[1],'target':got[2],'units_sold':got[3],'status':'PASS'}

def run(input_path=None,root=ROOT):
    root=Path(root);input_path=Path(input_path or root/'data'/'source_dataset.csv');start=time.perf_counter()
    for p in ['data','analysis','analysis/charts','analysis/summaries','sql']: (root/p).mkdir(parents=True,exist_ok=True)
    raw=pd.read_csv(input_path,dtype={c:'string' for c in TEXT});df=clean_data(raw)
    df.to_csv(root/'data'/'dataset.csv',index=False)
    enriched=df.copy();enriched.insert(0,'record_id',np.arange(1,len(df)+1));enriched['month']=enriched.date.str[:7];enriched['quarter']=pd.to_datetime(enriched.date).dt.year.astype(str)+'-Q'+pd.to_datetime(enriched.date).dt.quarter.astype(str)
    enriched['variance']=(enriched.revenue-enriched.target).round(2);enriched['attainment_pct']=np.where(enriched.target!=0,100*enriched.revenue/enriched.target,np.nan)
    enriched.to_csv(root/'data'/'sales_enriched.csv',index=False)
    write_dictionary(df,root/'data'/'data_dictionary.csv')
    write_enriched_dictionary(enriched,root)
    metrics=build_metrics(df);profile=profile_data(raw,df)
    summaries={k:summarize(df,k) for k in ['region','category','sales_rep','product_id']}
    tmp=df.assign(month=df.date.str[:7]);summaries['monthly']=sorted(summarize(tmp,'month'),key=lambda x:x['month'])
    for r in summaries['monthly']:
        dates=pd.to_datetime(df.loc[df.date.str[:7].eq(r['month']),'date'])
        r['observed_days']=int(dates.nunique());r['calendar_days']=int(dates.iloc[0].days_in_month);r['partial_month']=r['observed_days']!=r['calendar_days'];r['revenue_per_observed_day']=r['revenue']/r['observed_days']
    summaries['daily']=sorted(summarize(df,'date'),key=lambda x:x['date'])
    for key,rows in summaries.items():pd.DataFrame(rows).to_csv(root/'analysis'/'summaries'/f'{key}.csv',index=False)
    create_charts(df,summaries,root/'analysis'/'charts')
    sql=build_sqlite(df,root)
    for name,value in [('metrics',metrics),('profile',profile),('summaries',summaries)]:
        (root/'analysis'/f'{name}.json').write_text(json.dumps(value,indent=2,allow_nan=False)+'\n')
    validation={'dataset_validation':'PASS','sql_reconciliation':sql,'charts_generated':6,'rows_preserved':len(raw)==len(df),'source_sha256':hashlib.sha256(input_path.read_bytes()).hexdigest(),'cleaned_sha256':hashlib.sha256((root/'data'/'dataset.csv').read_bytes()).hexdigest(),'elapsed_seconds':round(time.perf_counter()-start,4),'business_assumptions_require_confirmation':['currency','target grain','revenue/discount treatment','product/category mapping'],'note':'Execution time measures this local rebuild, not a Power BI or Excel refresh benchmark.'}
    (root/'analysis'/'validation_report.json').write_text(json.dumps(validation,indent=2)+'\n')
    print(json.dumps(metrics,indent=2));print('Wrote cleaned data, dictionary, six charts, summaries and SQLite database.');return df,metrics,profile,summaries

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--input',type=Path,default=None);parser.add_argument('--output-root',type=Path,default=ROOT);args=parser.parse_args();run(args.input,args.output_root)
