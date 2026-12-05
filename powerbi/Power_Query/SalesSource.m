let
    Source = Csv.Document(File.Contents(DataFolder & "/dataset.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Required = {"date", "region", "sales_rep", "product_id", "category", "units_sold", "unit_price", "revenue", "target", "discount_pct"},
    CheckedHeaders = if List.Sort(Table.ColumnNames(Headers)) <> List.Sort(Required) then error "The source must have exactly the 10 documented columns." else Headers,
    Trimmed = Table.TransformColumns(CheckedHeaders, {{"region", Text.Trim, type text}, {"sales_rep", Text.Trim, type text}, {"product_id", Text.Trim, type text}, {"category", Text.Trim, type text}}),
    Dates = Table.TransformColumns(Trimmed, {{"date", each Date.FromText(_, [Format="yyyy-MM-dd", Culture="en-US"]), type date}}),
    Typed = Table.TransformColumnTypes(Dates, {{"units_sold", Int64.Type}, {"unit_price", Currency.Type}, {"revenue", Currency.Type}, {"target", Currency.Type}, {"discount_pct", type number}}, "en-US"),
    NonEmpty = if Table.RowCount(Typed)=0 then error "Source dataset is empty." else Typed,
    Invalid = Table.SelectRows(NonEmpty, each List.Contains(Record.FieldValues(_), null) or [region]="" or [sales_rep]="" or [product_id]="" or [category]="" or [units_sold]<0 or [unit_price]<0 or [revenue]<0 or [target]<0 or [discount_pct]<0 or [discount_pct]>100),
    Checked = if Table.RowCount(Invalid)>0 then error "Invalid or missing values in source; run analysis pipeline and inspect quality report." else NonEmpty,
    Indexed = Table.AddIndexColumn(Checked, "source_row_id", 1, 1, Int64.Type)
in
    Indexed
