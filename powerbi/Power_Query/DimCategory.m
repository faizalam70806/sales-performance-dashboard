let
    Source = Table.SelectColumns(SalesSource, {"category"}),
    Unique = Table.Distinct(Source),
    Renamed = Table.RenameColumns(Unique, {{"category", "Category"}}),
    Sorted = Table.Sort(Renamed, {{"Category", Order.Ascending}})
in
    Sorted
