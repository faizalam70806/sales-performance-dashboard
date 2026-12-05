let
    Source = Table.SelectColumns(SalesSource, {"region"}),
    Unique = Table.Distinct(Source),
    Renamed = Table.RenameColumns(Unique, {{"region", "Region"}}),
    Sorted = Table.Sort(Renamed, {{"Region", Order.Ascending}})
in
    Sorted
