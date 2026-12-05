This builder uses the Codex bundled @oai/artifact-tool JavaScript library.
Use the delivered workbook directly in Excel for normal use.
From the project root, with the library available to Node module resolution:
  node src/excel/build_dashboard.mjs
Set SKIP_RENDER=1 if the authoring renderer is unavailable.
Read dashboard/README.txt for ordinary refresh and category expansion.
Read-only package validation requires openpyxl:
  python -m pip install openpyxl
  python src/excel/validate_dashboard.py
The authoring engine and Excel may render differently; validate the result in Excel.
