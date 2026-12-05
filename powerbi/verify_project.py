"""Offline binding, model-layout and source-data checks; Python standard library only.
Does not run Power BI, Power Query or the DAX engine.
"""
from pathlib import Path
import csv, json, re
from decimal import Decimal

base = Path(__file__).resolve().parent
model = base / 'SalesPerformance.SemanticModel' / 'definition'
report = base / 'SalesPerformance.Report' / 'definition'
checks = []
def check(name, ok, detail):
    checks.append({'check': name, 'status': 'PASS' if ok else 'FAIL', 'detail': detail})
def unquote(v):
    return v[1:-1].replace("''", "'") if v.startswith("'") else v

tables = {}
for p in (model / 'tables').glob('*.tmdl'):
    text = p.read_text(encoding='utf-8-sig')
    table_name = unquote(re.search(r'^table (.+)$', text, re.M)[1].strip())
    tables[table_name] = {
        'Column': {unquote(x.strip()) for x in re.findall(r'^\tcolumn (.+)$', text, re.M)},
        'Measure': {unquote(x.strip()) for x in re.findall(r'^\tmeasure (.+?)\s*=', text, re.M)},
    }
binding_errors = []
binding_count = 0
def walk(value, file):
    global binding_count
    if isinstance(value, dict):
        for kind in ('Column','Measure'):
            if kind in value:
                ref = value[kind]
                entity = ref.get('Expression',{}).get('SourceRef',{}).get('Entity')
                prop = ref.get('Property')
                if entity:
                    binding_count += 1
                    if entity not in tables or prop not in tables[entity][kind]:
                        binding_errors.append(f'{file}: {entity}.{prop} ({kind})')
        for v in value.values(): walk(v, file)
    elif isinstance(value,list):
        for v in value: walk(v,file)

page_order = json.loads((report/'pages/pages.json').read_text())['pageOrder']
visual_count = 0
overflow = []
for page_id in page_order:
    page_dir = report/'pages'/page_id
    page = json.loads((page_dir/'page.json').read_text())
    for f in (page_dir/'visuals').glob('*/visual.json'):
        obj = json.loads(f.read_text()); visual_count += 1
        p = obj['position']
        if p['x']<0 or p['y']<0 or p['x']+p['width']>page['width'] or p['y']+p['height']>page['height']:
            overflow.append(str(f.relative_to(base)))
        walk(obj,str(f.relative_to(base)))
check('Field bindings resolve against delivered TMDL',not binding_errors,{'references_checked':binding_count,'errors':binding_errors})
check('Visuals fit page canvas',not overflow,{'pages':len(page_order),'visuals':visual_count,'overflow':overflow})
check('Six tables and 19 explicit measures',len(tables)==6 and sum(len(t['Measure']) for t in tables.values())==19,{'table_count':len(tables),'measure_count':sum(len(t['Measure']) for t in tables.values())})

with (base.parent/'data/dataset.csv').open(newline='',encoding='utf-8-sig') as f:
    rows = list(csv.DictReader(f))
revenue = sum(Decimal(r['revenue']) for r in rows)
target = sum(Decimal(r['target']) for r in rows)
units = sum(int(r['units_sold']) for r in rows)
check('Source baseline reconciles',len(rows)==500 and revenue==Decimal('112403305.67') and target==Decimal('112509362.47') and units==14570,{'records':len(rows),'revenue':str(revenue),'target':str(target),'units':units})
check('Revenue equals units times price per row',all(Decimal(r['revenue']) == int(r['units_sold'])*Decimal(r['unit_price']) for r in rows),'Discount is intentionally not deducted again.')
check('Rep IDs are already anonymized',all(re.fullmatch(r'REP\d{2}',r['sales_rep']) for r in rows),'No personal rep names in supplied data.')
dim_sizes={k:len({r[k] for r in rows}) for k in ('date','region','sales_rep','product_id','category')}
check('Independent dimensions have valid nonblank keys',all(all(r[k] for r in rows) for k in dim_sizes),dim_sizes)
out={'status':'PASS' if all(c['status']=='PASS' for c in checks) else 'FAIL','scope':'Offline structural checks and source reconciliation; not Power BI runtime validation','checks':checks,'native_power_bi_desktop':'NOT RUN - Windows desktop is unavailable in the build environment'}
(base/'project_validation.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
raise SystemExit(0 if out['status']=='PASS' else 1)
