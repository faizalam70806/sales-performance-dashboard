import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { Workbook, SpreadsheetFile } from '@oai/artifact-tool';

// Run with the bundled Node runtime after linking node_modules; see README.txt.
const project = process.env.PROJECT_DIR || path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const out = path.join(project, 'dashboard');
const scratch = process.env.EXCEL_WORK_DIR || path.resolve('work/excel');
await fs.mkdir(out, { recursive: true }); await fs.mkdir(scratch, { recursive: true });
const csv = await fs.readFile(path.join(project, 'data/dataset.csv'), 'utf8');
const imported = await Workbook.fromCSV(csv, { sheetName: 'Imported' });
const rows = imported.worksheets.getItem('Imported').getUsedRange().values;
const headers = rows.shift();
const sourceRows = rows.filter(r=>r[0]).map(r=>r.map((v,i)=>i>=5?Number(v):String(v)));
const excelDate = s => Math.round((new Date(`${s}T00:00:00Z`)-new Date('1899-12-30T00:00:00Z'))/86400000);
const dataRows = sourceRows.map(r=>[excelDate(r[0]),...r.slice(1),r[0].slice(0,7)]);
const regions=[...new Set(sourceRows.map(r=>r[1]))].sort();
const categories=[...new Set(sourceRows.map(r=>r[4]))].sort();
const reps=[...new Set(sourceRows.map(r=>r[2]))].sort();
const months=[...new Set(sourceRows.map(r=>r[0].slice(0,7)))].sort();
const minDate=Math.min(...dataRows.map(r=>r[0])),maxDate=Math.max(...dataRows.map(r=>r[0]));
const wb=Workbook.create();
const names=['Dashboard','Analysis','Pivots','Data','START.HERE'];
const sheets=Object.fromEntries(names.map(n=>[n,wb.worksheets.add(n)]));
const theme={dark:'#233B50',light:'#336B87',rule:'#D8E1E8',neutral:'#F2F2F2'};
const fmt='#,##0.00;[Red](#,##0.00);–';
const whole='#,##0;[Red](#,##0);–';
function base(sh,title,end='M',bottom=80){
 sh.showGridLines=false;
 sh.getRange(`A1:${end}${bottom}`).format={font:{name:'Helvetica Neue',size:10,color:'#1F2933'},verticalAlignment:'center',rowHeight:14};
 sh.getRange(`B2:${end}2`).format={font:{size:14,color:theme.dark},borders:{bottom:{style:'thin',color:theme.rule}}};
 sh.getRange('B2').values=[[title]];sh.getRange('B3').values=[[sh.name]];
 sh.getRange('B2').format.rowHeight=22;
 sh.getRange(`B:${end}`).format.columnWidth=15;
 sh.getRange('A:A').format.columnWidth=2.83203125;
 sh.getRange(`B5:${end}${bottom}`).format.rowHeight=14;
}
function header(sh,range){sh.getRange(range).format={fill:theme.neutral,font:{bold:true,color:theme.dark},horizontalAlignment:'center',rowHeight:14};}
function section(sh,row,label,end){sh.getRange(`B${row}`).values=[[label]];sh.getRange(`B${row}:${end}${row}`).format={fill:'#E8EFF3',font:{bold:true,color:theme.dark}};sh.getRange(`A${row}`).values=[['x']];sh.getRange(`A${row}`).format.font={color:'#CBD5DB'};}
function put(sh,cell,value){sh.getRange(cell).values=[[value]];}
function formula(sh,cell,value){sh.getRange(cell).formulas=[[value]];}
const d=sheets.Data,a=sheets.Analysis,dash=sheets.Dashboard,p=sheets.Pivots,guide=sheets['START.HERE'];
base(d,'Cleaned sales data','L',sourceRows.length+7);
put(d,'B5','Source: supplied dataset.csv. Original ten columns retained; Month is derived from date.');
d.getRange('B6:L6').values=[[...headers,'month']];
d.getRange(`B7:L${dataRows.length+6}`).values=dataRows;
d.getRange('B:B').format.columnWidth=13;
d.getRange(`B7:B${dataRows.length+6}`).setNumberFormat('yyyy-mm-dd');
d.getRange(`G7:G${dataRows.length+6}`).setNumberFormat(whole);
d.getRange(`H7:J${dataRows.length+6}`).setNumberFormat(fmt);
d.getRange(`K7:K${dataRows.length+6}`).setNumberFormat('0.0"%"');
d.getRange('C:L').format.columnWidth=16;
const table=d.tables.add(`B6:L${dataRows.length+6}`,true,'SalesData');table.style='TableStyleLight9';
header(d,'B6:L6');d.freezePanes.freezeRows(6);d.freezePanes.freezeColumns(2);

base(a,'Sales calculations','J',82);a.getRange('B:B').format.columnWidth=24;
a.getRange('C:J').format.columnWidth=19;
put(a,'B5','Dashboard controls apply to every calculation below.');
const range=(col)=>`Data!$${col}$7:$${col}$10006`;
formula(a,'H6','=IF(Dashboard!I5="All","*",Dashboard!I5)');
formula(a,'H7','=IF(Dashboard!L5="All","*",Dashboard!L5)');
formula(a,'H8','=Dashboard!I7');formula(a,'H9','=Dashboard!L7');a.getRange('H8:H9').setNumberFormat('yyyy-mm-dd');
a.getRange('G6:G9').values=[['Region criterion'],['Category criterion'],['Start date'],['End date']];
const criteria=()=>`${range('C')},$H$6,${range('F')},$H$7,${range('B')},">="&$H$8,${range('B')},"<="&$H$9`;
const sum=(col,extra='')=>`SUMIFS(${range(col)},${criteria()}${extra})`;
const labels=['Revenue (CU)','Row targets (CU)','Variance (CU)','Target attainment','Units sold','Sales records','Average discount','Revenue per record (CU)','Coverage start','Coverage end'];
a.getRange('B6:B15').values=labels.map(x=>[x]);
const totalForms=[`=${sum('I')}`,`=${sum('J')}`,'=C6-C7','=IFERROR(C6/C7,"n.a.")',`=${sum('G')}`,`=COUNTIFS(${criteria()})`,`=IFERROR(${sum('K')}/C11/100,"n.a.")`,'=IFERROR(C6/C11,"n.a.")',`=MIN(Data!B7:B${dataRows.length+6})`,`=MAX(Data!B7:B${dataRows.length+6})`];
a.getRange('C6:C15').formulas=totalForms.map(x=>[x]);a.getRange('C6:C15').format={numberFormat:fmt,horizontalAlignment:'right'};
a.getRange('C9').setNumberFormat('0.0%');a.getRange('C10:C11').setNumberFormat(whole);a.getRange('C12').setNumberFormat('0.0%');a.getRange('C14:C15').setNumberFormat('yyyy-mm-dd');
const breakdowns=[{title:'Region performance',row:18,keys:regions,field:'C'},{title:'Category mix',row:28,keys:categories,field:'F'},{title:'Monthly performance',row:38,keys:months,field:'L'},{title:'Sales representative performance',row:48,keys:reps,field:'D'}];
for(const spec of breakdowns){
 section(a,spec.row,spec.title,'I');
 const h=spec.row+1,start=spec.row+2;
 a.getRange(`B${h}:I${h}`).values=[['Group','Revenue (CU)','Target (CU)','Variance (CU)','Attainment','Units','Revenue share','Rank']];header(a,`B${h}:I${h}`);
 spec.keys.forEach((key,i)=>{const r=start+i;put(a,`B${r}`,key);formula(a,`C${r}`,`=${sum('I',`,${range(spec.field)},$B${r}`)}`);formula(a,`D${r}`,`=${sum('J',`,${range(spec.field)},$B${r}`)}`);formula(a,`E${r}`,`=C${r}-D${r}`);formula(a,`F${r}`,`=IFERROR(C${r}/D${r},"n.a.")`);formula(a,`G${r}`,`=${sum('G',`,${range(spec.field)},$B${r}`)}`);formula(a,`H${r}`,`=IFERROR(C${r}/$C$6,"n.a.")`);formula(a,`I${r}`,`=RANK(C${r},$C$${start}:$C$${start+spec.keys.length-1},0)+COUNTIFS($C$${start}:C${r},C${r})-1`);});
 const last=start+spec.keys.length-1;
 a.getRange(`C${start}:E${last}`).setNumberFormat(fmt);a.getRange(`F${start}:F${last}`).setNumberFormat('0.0%');a.getRange(`H${start}:H${last}`).setNumberFormat('0.0%');a.getRange(`G${start}:G${last}`).setNumberFormat(whole);a.getRange(`C${start}:I${last}`).format.horizontalAlignment='right';
 a.getRange(`E${start}:E${last}`).conditionalFormats.add('cellIs',{operator:'lessThan',formula:0,format:{font:{color:'#9C2B2B'},fill:'#FCECEC'}});
}
section(a,73,'Reconciliation to supplied source','E');
a.getRange('B74:D74').values=[['Measure','Source total','Filtered result']];header(a,'B74:D74');
a.getRange('B75:B77').values=[['Revenue (CU)'],['Target (CU)'],['Sales records']];
a.getRange('C75:C77').formulas=[[`=SUM(Data!I7:I${dataRows.length+6})`],[`=SUM(Data!J7:J${dataRows.length+6})`],[`=COUNT(Data!B7:B${dataRows.length+6})`]];
a.getRange('D75:D77').formulas=[['=C6'],['=C7'],['=C11']];a.getRange('C75:D76').setNumberFormat(fmt);
put(a,'B79','Filtered values reconcile to the source only when All and the full source date range are selected.');
a.freezePanes.freezeRows(4);a.freezePanes.freezeColumns(2);

base(dash,'Sales performance dashboard','N',56);dash.tabColor=theme.dark;
dash.getRange('B:B').format.columnWidth=26;dash.getRange('C:C').format.columnWidth=19;dash.getRange('D:D').format.columnWidth=3;
dash.getRange('E:M').format.columnWidth=14;
dash.getRange('B5:B12').values=labels.slice(0,8).map(x=>[x]);
dash.getRange('C5:C12').formulas=Array.from({length:8},(_,i)=>[`=Analysis!C${i+6}`]);
dash.getRange('C5:C12').format={numberFormat:fmt,horizontalAlignment:'right'};dash.getRange('C8').setNumberFormat('0.0%');dash.getRange('C9:C10').setNumberFormat(whole);dash.getRange('C11').setNumberFormat('0.0%');dash.getRange('B5:C8').format.font={bold:true};
dash.getRange('C7').conditionalFormats.add('cellIs',{operator:'lessThan',formula:0,format:{font:{color:'#9C2B2B'},fill:'#FCECEC'}});
put(dash,'H5','Region');put(dash,'K5','Category');put(dash,'I5','All');put(dash,'L5','All');
dash.getRange('I5').dataValidation={rule:{type:'list',values:['All',...regions]}};dash.getRange('L5').dataValidation={rule:{type:'list',values:['All',...categories]}};
put(dash,'H7','Start date');put(dash,'K7','End date');put(dash,'I7',minDate);put(dash,'L7',maxDate);dash.getRange('I7').setNumberFormat('yyyy-mm-dd');dash.getRange('L7').setNumberFormat('yyyy-mm-dd');
for(const cell of ['I5','L5','I7','L7'])dash.getRange(cell).format={fill:'#FFF3CC',horizontalAlignment:'center'};
put(dash,'E9','CU = currency units. Currency was not supplied.');
put(dash,'E10','Targets are summed per source record, pending mentor confirmation.');
put(dash,'E11','Revenue is used as supplied. Discount is not deducted again.');
put(dash,'E12','January–April 2024. April includes 1–9 April only.');
put(dash,'B14','Change the filters above. Native PivotTables and drill-down are on the Pivots tab.');
dash.getRange('B14:M14').format.font={italic:true,color:'#52616D'};
function chart(title,type,ranges,position){const c=dash.charts.add(type,ranges.length===1?ranges[0]:ranges);c.title=title;c.setPosition(...position);c.apply({titleTextStyle:{fontSize:12,typeface:'Helvetica Neue'},legend:{position:'top',textStyle:{typeface:'Helvetica Neue',fontSize:10}},xAxis:{axisType:'textAxis',textStyle:{typeface:'Helvetica Neue',fontSize:10},majorGridlines:{visible:false}},yAxis:{numberFormatCode:'0.0,,"M"',numberFormatSourceLinked:false,textStyle:{typeface:'Helvetica Neue',fontSize:10},majorGridlines:{visible:true,line:{fill:'#EDEDED',width:1}}}});c.series.items.forEach((s,i)=>{s.fill=i?theme.light:theme.dark;if(type==='line')s.line={fill:i?theme.light:theme.dark,style:i?'dashed':'solid',width:2};});return c;}
chart('Revenue and target by region (CU millions)','bar',[a.getRange('B19:D24')],['B16','G32']);
const cm=chart('Revenue mix by category (CU millions)','bar',[a.getRange('B29:C33')],['H16','N32']);cm.hasLegend=false;
chart('Monthly revenue and target (CU millions)','line',[a.getRange('B39:D43')],['B35','G51']);
// Ranked chart helpers link the owning analysis and change with the filters.
dash.getRange('P5:R5').values=[['Rep','Revenue (CU)','Rank']];
for(let i=0;i<10;i++){let r=6+i;put(dash,`R${r}`,i+1);formula(dash,`P${r}`,`=INDEX(Analysis!$B$50:$B$69,MATCH(R${r},Analysis!$I$50:$I$69,0))`);formula(dash,`Q${r}`,`=INDEX(Analysis!$C$50:$C$69,MATCH(R${r},Analysis!$I$50:$I$69,0))`);}
const repchart=chart('Top 10 reps by revenue (CU millions)','bar',[dash.getRange('P5:Q15')],['H35','N51']);repchart.hasLegend=false;
dash.getRange('P:R').format.columnWidth=16;dash.getRange('P5:R15').format.font={name:'Helvetica Neue',size:10};dash.getRange('Q6:Q15').setNumberFormat(fmt);header(dash,'P5:R5');
put(dash,'B53','A source row is a sales observation, not a confirmed order or customer. No profit measure is inferred.');

base(p,'Native Excel PivotTables','L',51);p.getRange('B:L').format.columnWidth=19;
put(p,'B5','Click a pivot cell to show its field list. Double-click a numeric value to open its contributing records.');
put(p,'B6','Pivot filters are independent of Dashboard filters. Data > Refresh All updates the pivot cache.');
const pivotSpecs=[['ByRegion','region','B9','B8'],['ByCategory','category','H9','H8'],['ByMonth','month','B23','B22'],['ByRep','sales_rep','H23','H22']];
for(const [name,field,anchor,label] of pivotSpecs){
 put(p,label,`Sales by ${field.replace('_',' ')}`);p.getRange(label).format.font={bold:true,color:theme.dark};
 const pivot=p.pivotTables.add(name,d.getRange(`B6:L${dataRows.length+6}`),p.getRange(anchor));
 pivot.rowHierarchies.add(pivot.hierarchies.getItem(field));
 for(const [fieldName,title,numberFormat]of [['revenue','Revenue (CU)',fmt],['target','Target (CU)',fmt],['units_sold','Units',whole]]){const measure=pivot.dataHierarchies.add(pivot.hierarchies.getItem(fieldName));measure.summarizeBy='Sum';measure.name=title;measure.numberFormat=numberFormat;}
 pivot.layout.layoutType='Tabular';pivot.layout.subtotalLocation='Off';pivot.layout.showRowGrandTotals=true;pivot.layout.showColumnGrandTotals=true;pivot.styleName='PivotStyleLight16';pivot.refresh();
}
p.getRange('B9:L46').format.font={name:'Helvetica Neue',size:10};
put(p,'B49','Targets are additive row targets. Revenue, targets and units are sums. Ratios use sums on Analysis.');

base(guide,'Workbook guide','J',41);guide.tabColor='#87999E';guide.getRange('B:B').format.columnWidth=22;guide.getRange('C:J').format.columnWidth=16;
const instructions=[
['Open','Start on Dashboard. Select Region, Category and dates. All values and four charts recalculate.'],
['Drill down','On Pivots, double-click a numeric amount to see its source rows in Excel. Use the field list to rearrange.'],
['Pivot filters','Pivot filters are independent from Dashboard controls. Use PivotTable Analyze > Insert Slicer if desired.'],
['Source','Data contains SalesData with the ten supplied fields and a derived month field. Representative IDs are anonymous.'],
['Refresh same rows','Replace Data values, preserve headers and types, update month as YYYY-MM, then Data > Refresh All.'],
['Append records','Paste within SalesData or resize the table. Change each pivot source to the resized table, then Refresh All.'],
['Formula capacity','Dashboard formulas include Data rows 7–10006. Add any new region, category, month or rep to Analysis and charts.'],
['Rebuild option','For new category values or more than 10,000 observations, rerun the included builder after replacing dataset.csv.'],
['Verify','Clear filters and use the complete date range. Compare Analysis source totals with filtered results in rows 75–77.'],
['Expected total','Original data: 500 records, revenue 112,403,305.67 CU, target 112,509,362.47 CU, units 14,570.'],
['Target definition','Target grain is unspecified. This project treats each row target as additive. Ask the mentor to validate this rule.'],
['Revenue definition','Revenue equals units × unit price in all supplied rows. Do not apply discount_pct again.'],
['Discount','The displayed discount is the simple mean of source percentage points divided by 100. It is not a margin.'],
['Time coverage','1 January–9 April 2024. April is partial, so monthly sums are not directly comparable as full months.'],
['Category and region','Product IDs span categories and reps span regions. Aggregate facts directly; do not create fixed mappings.'],
['Validation','Formulas, totals, chart bindings and pivot package structure are checked. Validate refresh in your installed Excel.'],
['Compatibility','Use desktop Excel for the full PivotTable field list and double-click drill-down. No macros or network access needed.'],
];
for(let i=0;i<instructions.length;i++){let r=6+i*2;put(guide,`B${r}`,instructions[i][0]);put(guide,`C${r}`,instructions[i][1]);guide.getRange(`B${r}`).format.font={bold:true,color:theme.dark};guide.getRange(`C${r}:J${r}`).merge();guide.getRange(`C${r}`).format.wrapText=true;guide.getRange(`B${r}:J${r}`).format.rowHeight=30;}

wb.recalculate();
const original=d.getRange('I7').values[0][0],initial=dash.getRange('C5').values[0][0];
d.getRange('I7').values=[[original+100]];wb.recalculate();
const changed=dash.getRange('C5').values[0][0];
if(Math.abs(changed-initial-100)>.001)throw new Error(`Input propagation failed: ${initial} to ${changed}`);
d.getRange('I7').values=[[original]];wb.recalculate();
dash.getRange('I5').values=[['East']];wb.recalculate();
const eastExpected=sourceRows.filter(r=>r[1]==='East').reduce((t,r)=>t+r[7],0);
if(Math.abs(dash.getRange('C5').values[0][0]-eastExpected)>.001)throw new Error('Region filter failed');
dash.getRange('I5').values=[['All']];wb.recalculate();
const inspections={totals:(await wb.inspect({kind:'table',range:'Analysis!B6:C15',include:'values,formulas',tableMaxRows:10,tableMaxCols:2})).ndjson,errors:(await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:100}})).ndjson};
await fs.writeFile(path.join(scratch,'inspection.json'),JSON.stringify(inspections,null,2));
const xlsx=await SpreadsheetFile.exportXlsx(wb);await xlsx.save(path.join(out,'Sales_Performance_Dashboard.xlsx'));
console.log('Workbook exported.');
if(process.env.SKIP_RENDER!=='1')for(const [sheetName,range]of [['Dashboard','A1:N54'],['Analysis','A1:J44'],['Analysis','A48:J80'],['Pivots','A1:L50'],['Data','A1:L20'],['START.HERE','A1:J40']]){
 console.log(`Rendering ${sheetName} ${range}`);
 const img=await wb.render({sheetName,range,scale:1.5,format:'png'});await fs.writeFile(path.join(scratch,`${sheetName.replace('.','_')}_${range.replace(':','-')}.png`),new Uint8Array(await img.arrayBuffer()));
}
await fs.writeFile(path.join(scratch,'metadata.json'),JSON.stringify({sourceCount:dataRows.length,minDate,maxDate,regions,categories,reps,months,pivots:pivotSpecs,expected:{revenue:sourceRows.reduce((s,r)=>s+r[7],0),target:sourceRows.reduce((s,r)=>s+r[8],0),units:sourceRows.reduce((s,r)=>s+r[5],0)},charts:dash.charts.items.map(c=>({title:c.title.text,series:c.series.items.map(s=>({values:s.formula,categories:s.categoryFormula}))}))},null,2));
console.log(`Exported ${path.join(out,'Sales_Performance_Dashboard.xlsx')}`);
