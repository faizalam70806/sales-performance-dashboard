SALES PERFORMANCE ANALYSIS — PROJECT 36

Quick start (from the Sales_Performance_Project folder)
1. Install Python 3.11+ if needed.
2. Install the pinned analysis dependencies:
   python -m pip install -r analysis/requirements.txt
3. Rebuild all data, charts, summaries and SQLite database:
   python analysis/analyze.py
4. Execute the notebook cells and save their recorded outputs:
   python analysis/build_notebook.py
5. Run the independent acceptance checks:
   python tests/run_tests.py

No internet connection is used during these five project scripts after package
installation. SQLite and unittest are part of Python. Jupyter is optional for
interactive notebook viewing; it is not required for the supplied build runner.

Inputs and outputs
- data/source_dataset.csv: unchanged snapshot of the supplied dataset; provenance
  is documented in data/PROVENANCE.txt.
- data/dataset.csv: cleaned data with the ten original columns and all 500 rows.
- data/data_dictionary.csv: completed descriptions, types, units and validation
  notes for every original column.
- data/sales_enriched.csv: optional derived fields; use the original-column clean
  CSV for the Excel/Power BI import. Its complete dictionary is alongside it.
- analysis/analyze.py: deterministic core cleaning and analysis program.
- analysis/charting.py: six reproducible high-resolution PNG visualisations.
- analysis/Sales_EDA.ipynb: standard notebook with six code cells executed using
  the supplied Python runner and six embedded chart attachments. Not claimed to
  have been executed by a Jupyter kernel.
- analysis/metrics.json, profile.json, summaries.json: machine-readable results.
- analysis/summaries/: directly inspectable CSV aggregation tables.
- analysis/validation_report.json: data/SQL reconciliation and local pipeline time.
- sql/schema.sql, queries.sql, sales.db: working SQLite schema, analytics and data.
- tests/test_results.json and .txt: recorded results of the 15 acceptance tests.

Method and interpretation
1. Trim text fields, parse dates and numbers, reject incomplete/invalid input and
   preserve every valid record. No records are fabricated, imputed or deleted.
2. Do not treat an identical row as a proven duplicate order without a business
   key. There are zero exact duplicate rows in the supplied snapshot.
3. Report revenue as supplied. All source records satisfy quantity x unit price
   = revenue to the cent. Discount percentage is descriptive, so it is not
   reapplied to revenue. Price tax/discount treatment is not documented.
4. Sum targets only under the stated prototype assumption that each row carries
   an additive target allocation. Confirm this grain with the mentor/owner.
5. Compute attainment after aggregation: 100 x sum(revenue) / sum(target).
   Zero aggregate target is undefined. Never average record attainment ratios.
6. Currency is unspecified; CU is a neutral label, not a claim about INR/USD.
7. Category and region belong to individual records. Forty-nine product IDs
   span categories, and all twenty reps span regions; do not invent fixed maps.
8. The supplied period is 1 January–9 April 2024. April contains nine days.
   The notebook conclusions describe this snapshot, not a forecast or future
   refresh. Source provenance does not prove whether the data is synthetic.
9. Discounts versus quantity have Pearson r approximately 0.007; that is a
   sample association, with no causal or statistical-significance claim.

Refresh and reproducibility
The default pipeline uses the included source snapshot. For a reviewed update:
   python analysis/analyze.py --input path/to/new.csv
The new file must retain the exact ten-column source schema. Preserve a copy of
the original snapshot. Review chart scales, business assumptions and notebook
narrative after changing data. The golden acceptance values intentionally lock
the supplied assignment data; do not weaken them just to accept changed data.
Tests and reports concerning native Excel/Power BI rendering or refresh must be
completed in those applications separately. Python checks do not certify them.
