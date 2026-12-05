let
    Source = Table.SelectColumns(SalesSource, {"product_id"}),
    Unique = Table.Distinct(Source),
    Renamed = Table.RenameColumns(Unique, {{"product_id", "Product ID"}}),
    Sorted = Table.Sort(Renamed, {{"Product ID", Order.Ascending}})
in
    Sorted
