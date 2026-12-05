let
    Source = Table.SelectColumns(SalesSource, {"sales_rep"}),
    Unique = Table.Distinct(Source),
    Renamed = Table.RenameColumns(Unique, {{"sales_rep", "Sales Rep"}}),
    Sorted = Table.Sort(Renamed, {{"Sales Rep", Order.Ascending}})
in
    Sorted
