# Re-score every screening run on the validation patients (selection without test data).
$py = ".venv\Scripts\python.exe"
Get-ChildItem runs -Directory -Filter "screen_*" | ForEach-Object {
    if (-not (Test-Path "$($_.FullName)\val_metrics.json")) {
        & $py scripts\evaluate.py --run "runs\$($_.Name)" --split val 2>&1 | Select-Object -Last 1 | ForEach-Object { "$($_)" }
    }
}
Write-Output "VAL SELECT DONE"
