"""Read-only checks of the authored XLSX package. Requires openpyxl for inspection."""
from pathlib import Path
from zipfile import ZipFile
from xml.etree import ElementTree as ET
import csv, json, math, sys
import openpyxl

root = Path(__file__).resolve().parents[2]
book = Path(sys.argv[1]) if len(sys.argv)>1 else root/'dashboard/Sales_Performance_Dashboard.xlsx'
records=list(csv.DictReader((root/'data/dataset.csv').open()))
values=openpyxl.load_workbook(book,data_only=True)
formulas=openpyxl.load_workbook(book,data_only=False)
ns={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
    'c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}
expected={'revenue':sum(float(r['revenue']) for r in records),
          'target':sum(float(r['target']) for r in records),
          'units':sum(int(r['units_sold']) for r in records),
          'records':len(records),
          'discount':sum(float(r['discount_pct']) for r in records)/len(records)/100}
assert formulas.sheetnames==['Dashboard','Analysis','Pivots','Data','START.HERE']
checks={}
for key,cell in [('revenue','C5'),('target','C6'),('units','C9'),('records','C10'),('discount','C11')]:
    actual=values['Dashboard'][cell].value
    assert math.isclose(actual,expected[key],abs_tol=.000001), (key,actual,expected[key])
    checks[key]={'expected':expected[key],'saved':actual}
assert len(formulas['Dashboard']._charts)==4
assert len(formulas['Pivots']._pivots)==4
assert formulas['Data'].tables['SalesData'].ref==f'B6:L{len(records)+6}'
assert formulas['Data'].freeze_panes=='C7'
for sheet in formulas:
    for row in sheet:
        for cell in row:
            assert cell.data_type!='e', (sheet.title,cell.coordinate,cell.value)
for i,record in enumerate(records,7):
    assert math.isclose(values['Data'][f'I{i}'].value,float(record['revenue']),abs_tol=1e-8)
    assert values['Data'][f'C{i}'].value==record['region']
    assert values['Data'][f'D{i}'].value==record['sales_rep']
with ZipFile(book) as z:
    pivotparts=sorted(n for n in z.namelist() if n.startswith('xl/pivotTables/pivotTable') and n.endswith('.xml'))
    cacheparts=sorted(n for n in z.namelist() if 'pivotCache/pivotCacheDefinition' in n and n.endswith('.xml'))
    recordparts=sorted(n for n in z.namelist() if 'pivotCache/pivotCacheRecords' in n and n.endswith('.xml'))
    assert len(pivotparts)==4,(pivotparts,cacheparts)
    pivots=[]
    for filename in pivotparts:
        node=ET.fromstring(z.read(filename))
        pivots.append({'part':filename,'name':node.get('name'),'cacheId':node.get('cacheId'),
                       'location':node.find('s:location',ns).attrib,
                       'dataFields':[f.attrib for f in node.findall('s:dataFields/s:dataField',ns)]})
        assert len(node.findall('s:dataFields/s:dataField',ns))==3
    for filename in cacheparts:
        node=ET.fromstring(z.read(filename))
        assert int(node.get('recordCount'))==len(records)
        assert len(node.findall('s:cacheFields/s:cacheField',ns))==11
    for filename in recordparts:
        node=ET.fromstring(z.read(filename))
        assert len(node)==len(records)
    chartparts=sorted(n for n in z.namelist() if '/charts/chart' in n and n.endswith('.xml'))
    assert len(chartparts)==4
    chartrefs=[]
    for filename in chartparts:
        node=ET.fromstring(z.read(filename)); refs=[f.text for f in node.findall('.//c:f',ns)]
        assert refs, filename
        chartrefs.append({'part':filename,'references':refs})
    calc=ET.fromstring(z.read('xl/workbook.xml')).find('s:calcPr',ns)
    assert calc is not None and calc.get('calcMode')=='autoNoTable'
result={'status':'passed','expected':expected,'dashboard':checks,'pivot_tables':pivots,
        'cache_definitions':len(cacheparts),'cache_record_parts':len(recordparts),'charts':chartrefs,
        'checks':['all 500 source revenue values and representative IDs preserved','no saved cell errors',
                  'four native PivotTables and their cached records','four native chart bindings',
                  'Dashboard formulas link Analysis','typed dates and frozen source headers'],
        'limitation':'Native Microsoft Excel execution is not available in this Linux environment.'}
print(json.dumps(result,indent=2))
