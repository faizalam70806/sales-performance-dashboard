# Power BI Sales Performance Dashboard

This folder contains an editable Power BI Project (`SalesPerformance.pbip`), a TMDL semantic model and a four-page PBIR report. It contains 19 DAX measures, 53 visual objects (including slicers and text), six tables and five active relationships. The data source is `../data/dataset.csv` in the full submission package.

The report definition and model metadata have passed source validation. **Power BI Desktop refresh, DAX execution, interaction testing and page rendering have not been run in the Linux build environment.** Complete the short Windows acceptance checklist below before demonstrating or submitting a `.pbix`. No `.pbix` is fabricated or supplied.

## Open on Windows

1. Extract the entire `Sales_Performance_Project` folder. Keep its `data` and `powerbi` folders together.
2. Use a current release of [Power BI Desktop](https://learn.microsoft.com/en-us/power-bi/fundamentals/desktop-get-the-desktop). The project uses PBIP, TMDL and PBIR. If your Desktop version lists the Power BI project/enhanced report options under **File → Options and settings → Options → Preview features**, enable the relevant options and restart.
3. Close this project if it is already open. In PowerShell, run `./Set-DataFolder.ps1` from this `powerbi` folder. It replaces only the local `DataFolder` parameter with the extracted package's actual `data` directory. It does not upload data or change machine policy.
4. If PowerShell scripts are blocked, use the manual alternative: open `SalesPerformance.SemanticModel/definition/expressions.tmdl` in a text editor and change the first line's `C:/Sales_Performance_Project/data` to the absolute folder containing `dataset.csv`, using forward slashes. Save the file. Do not change the rest of the line.
5. Open `SalesPerformance.pbip` in Power BI Desktop. You can also open `SalesPerformance.Report/definition.pbir` if `.pbip` has no file association.
6. Select **Home → Refresh**. The delivered project includes definitions and no local cached data. For file-source permissions, use a suitable local privacy level for the supplied data. It does not require a cloud account or a service connection for local viewing.
7. Confirm the totals below, explore all four report tabs, and save. If the mentor requires a single binary file, use **File → Save as → Power BI file (`.pbix`)** after the successful refresh and checks.

After the first successful open, `DataFolder` can also be changed through **Transform data → Manage parameters**. Run the configuration step again if you move the project. Never copy only the `.pbip`; keep its companion `.Report` and `.SemanticModel` folders.

## Report pages and interactions

| Page | What to demonstrate |
|---|---|
| 01 Executive Overview | Revenue, target, attainment, variance; monthly revenue versus target; regional comparisons. Use chart drill controls to go from month to date. |
| 02 Region and Rep | Drill a region into its reps; expand the matrix; compare target attainment and record-level hit rate. |
| 03 Product and Discount | Drill category into product; inspect revenue mix and recorded discount means. Expand the category/product matrix. |
| 04 Record Explorer | Inspect the source records, date coverage, count and reconciliation difference. |

Every page has Month, Region, Category and Sales Rep slicers. Slicer choices are local to each page; clear them before comparing the baseline totals. Chart selections use normal Power BI cross-filtering/highlighting. For drill-down, select the chart, enable its drill-down arrow and select a category, or use **Expand all down one level**; use the up arrow to return. Region → Rep and Category → Product are **contextual drill paths**, not assertions that a rep has one region or a product has one category.

## Measures and interpretation

| Baseline measure (all filters clear) | Expected value |
|---|---:|
| Sales Records | 500 |
| Total Revenue | 112,403,305.67 CU |
| Total Target | 112,509,362.47 CU |
| Revenue Variance | −106,056.80 CU |
| Target Attainment | 99.905735% (99.91% displayed) |
| Units Sold | 14,570 |
| Average Discount | 12.1378% |
| Revenue Weighted Discount | 12.062924% |
| First / Last Sale Date | 01 Jan / 09 Apr 2024 |
| Revenue Reconciliation Difference | 0.00 |

CU means unspecified currency units; the source does not identify a currency. `revenue` equals `units_sold × unit_price` in every supplied row. Preserve the supplied revenue and do not apply the recorded discount a second time. `discount_pct` is stored in percentage points; the percentage measures divide by 100 before formatting.

The target is assumed additive per source row because its business grain is undocumented. Ask the mentor to confirm this assumption before treating attainment as a production KPI. April contains only 1–9 April and must not be compared with complete months as if it were complete. The source has no invoice/order ID; record counts are not order counts. Product IDs span categories and rep IDs span regions, so independent dimensions preserve the actual records without false lookup mappings.

## Model and refresh logic

`FactSales` is the source at record grain plus a sequential `Source Row ID`. `DimDate`, `DimRegion`, `DimRep`, `DimProduct` and `DimCategory` filter it through separate one-to-many, single-direction relationships. The date table is a continuous full-year calendar. The first/last-sale measures use fact dates to make the actual coverage visible.

Power Query uses one required `DataFolder` parameter; reads UTF-8 CSV; checks the expected ten columns; trims text; converts ISO dates and numeric types; rejects missing/invalid values; adds a source row number; and derives dimension keys. It preserves the supplied measures and rows. The pipeline's cleaned CSV remains the authoritative input. Currency values use fixed decimal model types; discount uses decimal-number type.

`DAX_Measures.dax` contains the formulas already installed in the semantic model. `Power_Query/` contains standalone reference copies of the M expressions. Editing these reference copies alone does not update the model: the executable definitions are in `SalesPerformance.SemanticModel/definition/`. `model_inventory.json` documents the delivered field and relationship inventory.

## Validation evidence and Windows acceptance

Completed in the build environment:

- Microsoft's `@microsoft/powerbi-report-authoring-cli` 0.5.0: report structure, visual roles/formatting and official PBIR JSON schemas passed with 0 errors and 0 warnings (`PBIR_validation.json`).
- Microsoft Analysis Services 19.118.3: model metadata deserialization, TMDL serialization and TMDL deserialization passed (`TMDL_validation.json`). This validates metadata, not DAX or M execution.
- Semantic model manifest JSON schema validation passed (`PBISM_validation.json`).
- `python verify_project.py`: delivered TMDL field bindings, page bounds, source totals, revenue reconciliation and anonymized IDs checked (`project_validation.json`). It uses Python's standard library and can run offline.

Required on a Windows computer with Power BI Desktop:

- Refresh completes without errors; all six tables load; model view shows five active, single-direction one-to-many relationships.
- Clear slicers and confirm every baseline KPI above. Money cards use millions on the first overview cards; inspect the exact values through the model or tables if needed.
- Select one region and one month, then reconcile the filtered totals to the Excel workbook or EDA aggregates.
- Test the three drill paths: Month → Date, Region → Rep, Category → Product. Test matrix expansion and record filtering.
- Inspect every page for clipping, blank visuals and formatting issues. Capture actual Desktop screenshots for the final submission if requested.
- Record observed refresh time and interaction time on the test computer; do not report assumed speed as measured performance.

To rerun Microsoft's report validator after installing it with Node.js: `npx @microsoft/powerbi-report-authoring-cli validate SalesPerformance.pbip --format json`. Network access is needed to fetch the official schemas. This is a developer check, not a requirement to view the project in Desktop.

## Official format references

- [Power BI Desktop projects](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview)
- [PBIR report folders and public JSON schemas](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report)
- [Semantic model project folders and TMDL](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-dataset)
- [TMDL serialization API](https://learn.microsoft.com/en-us/analysis-services/tmdl/tmdl-overview)
- [Microsoft Power BI authoring tooling references](https://github.com/microsoft/skills-for-fabric/tree/main/skills/powerbi-report-cli)
