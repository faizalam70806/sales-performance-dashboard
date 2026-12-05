let
    Source = SalesSource,
    Renamed = Table.RenameColumns(Source, {{"date", "Date"}, {"region", "Region"}, {"sales_rep", "Sales Rep"}, {"product_id", "Product ID"}, {"category", "Category"}, {"units_sold", "Units Sold"}, {"unit_price", "Unit Price"}, {"revenue", "Revenue"}, {"target", "Target"}, {"discount_pct", "Discount Pct"}, {"source_row_id", "Source Row ID"}})
in
    Renamed
