EXCEL DASHBOARD GUIDE
Open Sales_Performance_Dashboard.xlsx in desktop Excel. No macros are used.
Dashboard: I5 Region, L5 Category, I7 start date, L7 end date. Yellow cells
are inputs. Select All and 2024-01-01 through 2024-04-09 for baseline totals.
All four charts and KPI formulas use these controls. Analysis exposes the
calculations; Data contains a typed table; START.HERE contains workflow notes.
Pivots provides separate region, category, month and rep PivotTables. Their
filters are independent of Dashboard. Double-click a numeric value to show
contributing rows. Use the PivotTable field list to rearrange fields.

REFRESH
For same-sized data, replace values in Data while preserving types/headers.
Month is a helper field: set it to YYYY-MM from date. Choose Data > Refresh All.
For appended rows, resize SalesData and change each pivot source to that table
before refreshing. Formulas cover Data rows 7-10006 (10,000 observations).
New regions/categories/months/reps must be added to Analysis labels, dropdown
lists and chart ranges. Start/end date controls must cover the new dates.
This is a beginner project prototype, not a fully automatic refresh service.

TEST FILTER
Set Region to East and leave Category All/full dates: revenue 21,187,319.46,
target 21,453,939.39, attainment 98.757244881%. Restore All afterwards.

REBUILD SOURCE
src/excel/build_dashboard.mjs uses @oai/artifact-tool from the Codex bundled
authoring runtime. The package is not a plain npm-install prerequisite for
using the workbook. Normal use only needs Excel; manual refresh is above.
src/excel/validate_dashboard.py performs read-only saved-file checks.
Workbook structure/formulas and LibreOffice rendered views were checked.
Microsoft Excel itself was not available here; test native drill-down/refresh.
