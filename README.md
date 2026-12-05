<p align="center">
  <img src="assets/project-title.svg" width="100%" alt="Sales Performance — Excel, Power BI, Python and SQL" />
</p>

<p align="center"><b>A complete sales analytics project by Faiz Alam</b><br>
<sub>HCLTech Career Shaper assignment · ABESEC · Fourth Year</sub></p>

<p align="center">
  <a href="dashboard/Sales_Performance_Dashboard.xlsx"><b>Excel dashboard</b></a> &nbsp; · &nbsp;
  <a href="powerbi/README.md"><b>Power BI setup</b></a> &nbsp; · &nbsp;
  <a href="documentation/Project_Report_Faiz_Alam_2300321540081.pdf"><b>Project report</b></a> &nbsp; · &nbsp;
  <a href="demo/Project_Demo_90_seconds.mp4"><b>90-second demo</b></a>
</p>

Turn 500 sales records into a clear view of revenue, targets, regional performance and product mix. This repository includes the dashboards, reproducible analysis, source data, SQL database and academic submission documents.

<a href="dashboard/Sales_Performance_Dashboard.xlsx"><img src="dashboard/Dashboard_Preview.png" width="100%" alt="Excel dashboard preview with revenue and target KPIs, filters, monthly trends, regional performance and category breakdown" /></a>

<p align="center"><sub>Preview rendered from the delivered Excel workbook.</sub></p>

## Start here

| I want to… | Open this |
| :--- | :--- |
| Download everything | **[Download the complete repository ZIP](https://github.com/faizalam70806/sales-performance-dashboard/archive/refs/heads/main.zip)**, then extract it |
| Explore the Excel dashboard | [Sales_Performance_Dashboard.xlsx](dashboard/Sales_Performance_Dashboard.xlsx) → use GitHub's **Download raw file** button |
| Open the Power BI project | [Windows setup guide](powerbi/README.md) → configure the data folder, open the PBIP and refresh |
| Read the findings | [Report PDF](documentation/Project_Report_Faiz_Alam_2300321540081.pdf) or [EDA notebook](analysis/Sales_EDA.ipynb) |
| Watch the walkthrough | [Captioned MP4](demo/Project_Demo_90_seconds.mp4) · [Live demo script](demo/Demo_Script.txt) |
| Review the submission | [Synopsis](documentation/Project_Synopsis_Faiz_Alam_2300321540081.pdf) · [Poster](documentation/Project_Poster_Faiz_Alam.pdf) · [Native app checklist](Native_App_Checklist.txt) |

Download the **whole repository** for Power BI; its `.pbip` file needs the companion report, model and data folders. GitHub previews and raw-file downloads do not run Excel or Power BI.

## The result in numbers

| Revenue | Target | Attainment | Units sold |
| :--- | :--- | :--- | :--- |
| **112,403,305.67 CU** | **112,509,362.47 CU** | **99.91%** | **14,570** |

**Coverage:** 1 January–9 April 2024 · 500 records · 5 regions · 4 categories · 20 sales reps · 50 product IDs.

- Total revenue falls **106,056.80 CU** below the summed target.
- **South** contributes the most revenue: **25,944,819.77 CU**.
- **East** has the largest regional shortfall: **266,619.93 CU**.
- April covers **only nine days**; comparing its total with a full month would be misleading.

*CU means currency units: the source does not identify a currency. Targets are assumed additive per record. These are findings from the supplied assignment snapshot, not production or forecast results.*

## What is inside

| Component | Delivered |
| :--- | :--- |
| **Excel** | Five sheets, four charts, four native PivotTables, region/category/date controls and drill-through guidance |
| **Power BI** | Four report pages, 53 visual objects, six model tables, five relationships, 19 DAX measures and Power Query definitions |
| **Python** | Cleaning and analysis scripts, executed notebook outputs, six charts and CSV summaries |
| **SQL** | SQLite database, schema, views and reusable analytical queries |
| **Quality checks** | 15 acceptance tests, data reconciliation, workbook checks and Power BI source validation evidence |
| **Submission** | Report, completed synopsis, unsigned ethics declaration, A3 poster, 90-second captioned demo and viva preparation |

## Run the analysis

Use **Python 3.12**. From the downloaded repository folder:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS / Linux: source .venv/bin/activate
python -m pip install -r analysis/requirements.txt
python analysis/analyze.py
python analysis/build_notebook.py
python tests/run_tests.py
```

The scripts rebuild the cleaned data, summaries, charts, notebook outputs and SQLite database. They do not refresh the Excel workbook or Power BI project automatically. See the [analysis guide](analysis/README.txt), [Excel guide](dashboard/README.txt) and [Power BI guide](powerbi/README.md) for each workflow.

The notebook's supplied cells were executed by the included Python runner; a Jupyter kernel is optional for interactive exploration. The Excel build source uses a bundled artifact authoring library; the supplied workbook opens independently of that library. See [Excel authoring requirements](src/excel/README.txt).

## Design and data flow

<img src="assets/Architecture_DFD_and_Blocks.png" width="100%" alt="Architecture and data flow from the supplied CSV through cleaning, analysis and storage into Excel, Power BI and reporting" />

```text
data/source_dataset.csv
        ↓ validation & cleaning
data/dataset.csv  →  Excel dashboard / Power BI model
        ↓
Python summaries + charts + SQLite
        ↓
Notebook / report / poster / demo
```

Revenue is preserved as supplied: every record satisfies `units_sold × unit_price = revenue`. The recorded discount is descriptive and is **not deducted again**. Product/category and rep/region mappings vary by record, so the model keeps independent dimensions instead of inventing fixed relationships.

## Validation and remaining native checks

**Passed:** all 15 analysis acceptance tests; CSV/SQLite reconciliation; workbook structure and formula checks; Power BI report schema validation with zero errors/warnings; TMDL metadata round-trip validation.

**Still required on desktop:** Excel interaction checks and Power BI Desktop refresh, DAX/M execution, rendering and drill interactions. The Linux build environment could not run these native applications. A `.pbip` source project is supplied; a `.pbix` can be saved after successful Desktop validation.

The demo is a **90-second captioned snapshot walkthrough**, without audio. It is not a recording of a live Power BI Desktop session.

<details>
<summary><b>Browse the complete folder map</b></summary>

```text
analysis/        Python, notebook, metrics, charts and summaries
assets/          Architecture diagram and repository artwork
dashboard/       Excel dashboard, preview and validation evidence
data/            Original snapshot, cleaned data and dictionaries
demo/            Video, live-demo script and viva questions
documentation/   Report, synopsis, ethics declaration and poster
original_files/  Supplied brief, template and original dictionary
powerbi/         PBIP, PBIR, TMDL, DAX, M and setup instructions
sql/             SQLite database, schema and analytical queries
src/excel/       Workbook authoring and validation source
tests/           Acceptance tests and recorded results
```

[START_HERE.txt](START_HERE.txt) gives the original submission checklist. [MANIFEST.json](MANIFEST.json) records the submission files and their SHA-256 checksums; [REPOSITORY_MANIFEST.json](REPOSITORY_MANIFEST.json) additionally covers the repository presentation files.

</details>

## Academic context

Prepared for **Faiz Alam**, roll **2300321540081**, **ABESEC**, **Fourth Year**. The requested submission date is **5 December 2027**. The supplied template's 2025–26 academic-year label remains documented for mentor confirmation.

Before submission, add the mentor's name, complete the native app checklist and personally review and sign the [ethical compliance declaration](documentation/Ethical_Compliance_Declaration_Faiz_Alam.pdf). AI assistance is disclosed in the report and synopsis.

This is a student assignment project; the repository does not imply company endorsement. Original source materials and artwork retain their respective rights; see [usage and provenance](USAGE.md).

---

<p align="center"><a href="https://github.com/faizalam70806"><b>Faiz Alam</b></a><br><sub>Data · Code · Curiosity</sub></p>
