let
    SourceDates = SalesSource[date],
    FirstDate = Date.StartOfYear(List.Min(SourceDates)),
    LastDate = Date.EndOfYear(List.Max(SourceDates)),
    Calendar = Table.FromList(List.Dates(FirstDate, Duration.Days(LastDate-FirstDate)+1, #duration(1,0,0,0)), Splitter.SplitByNothing(), {"Date"}),
    Typed = Table.TransformColumnTypes(Calendar, {{"Date", type date}}),
    AddYear = Table.AddColumn(Typed, "Year", each Date.Year([Date]), Int64.Type),
    AddQuarterNo = Table.AddColumn(AddYear, "Quarter No", each Date.QuarterOfYear([Date]), Int64.Type),
    AddQuarter = Table.AddColumn(AddQuarterNo, "Quarter", each "Q" & Text.From([Quarter No]), type text),
    AddMonthNo = Table.AddColumn(AddQuarter, "Month No", each Date.Month([Date]), Int64.Type),
    AddMonth = Table.AddColumn(AddMonthNo, "Month", each Date.ToText([Date], "MMM", "en-US"), type text),
    AddYearMonth = Table.AddColumn(AddMonth, "Year Month", each Date.ToText([Date], "yyyy-MM", "en-US"), type text),
    AddMonthStart = Table.AddColumn(AddYearMonth, "Month Start", each Date.StartOfMonth([Date]), type date),
    AddYearMonthSort = Table.AddColumn(AddMonthStart, "Year Month Sort", each [Year]*100+[Month No], Int64.Type)
in
    AddYearMonthSort
