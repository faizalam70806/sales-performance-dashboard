param([string]$DataFolder = (Join-Path (Split-Path $PSScriptRoot -Parent) 'data'))
$ErrorActionPreference = 'Stop'
$dataPath = (Resolve-Path -LiteralPath $DataFolder).Path
if (-not (Test-Path -LiteralPath (Join-Path $dataPath 'dataset.csv'))) {
    throw "dataset.csv was not found in $dataPath. Extract the entire project ZIP first."
}
$modelFile = Join-Path $PSScriptRoot 'SalesPerformance.SemanticModel/definition/expressions.tmdl'
$modelText = [System.IO.File]::ReadAllText($modelFile)
$mPath = $dataPath.Replace('\','/').Replace('"','""')
$replacement = 'expression DataFolder = "' + $mPath + '" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
$updated = [regex]::Replace($modelText, '(?m)^expression DataFolder = .*$', [System.Text.RegularExpressions.MatchEvaluator]{ param($match) $replacement })
if ($updated -eq $modelText -and -not $modelText.Contains($replacement)) {
    throw 'DataFolder expression was not found; use Manage Parameters in Power BI Desktop.'
}
[System.IO.File]::WriteAllText($modelFile, $updated, (New-Object System.Text.UTF8Encoding($false)))
Write-Host "DataFolder set to: $dataPath"
Write-Host 'Open SalesPerformance.pbip in Power BI Desktop and select Home > Refresh.'
Write-Host 'The project contains definitions only; refresh loads the CSV into the model.'
