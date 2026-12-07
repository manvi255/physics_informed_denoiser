# Perona-Malik (1990) variants of pm_edge: exponential diffusivity, histogram K.
# Resumable: finished runs are skipped.
$py = ".venv\Scripts\python.exe"
$common = @("--epochs", "8", "--patches", "4000", "--val-slices", "5", "--lam", "0.2", "--lam2", "3", "--c", "2")
$runs = @(
    @("screen_pm_edge_c2_lam2_3",   "--loss", "pm_edge"),
    @("screen_pm_edge_exp_lam2_3",  "--loss", "pm_edge_exp"),
    @("screen_pm_edge_hist_lam2_3", "--loss", "pm_edge_hist")
)
foreach ($r in $runs) {
    $name = $r[0]; $rest = $r[1..($r.Length - 1)]
    if (Test-Path "runs\$name\test_metrics.json") { Write-Output "===== $name already done - skipping ====="; continue }
    Write-Output "===== $name  $(Get-Date -Format HH:mm) ====="
    & $py scripts\train.py --name $name @common @rest 2>&1 | ForEach-Object { "$_" }
    if ($LASTEXITCODE -ne 0) { Write-Output "TRAINING FAILED for $name (exit $LASTEXITCODE) - stopping"; exit 1 }
    & $py scripts\evaluate.py --run "runs\$name" 2>&1 | ForEach-Object { "$_" }
}
& $py scripts\compare_runs.py "runs\mse_baseline" "runs\screen_pm_edge_c2_lam2_3" "runs\screen_pm_edge_exp_lam2_3" "runs\screen_pm_edge_hist_lam2_3" --out outputs\comparison_paper_screen.md 2>&1 | ForEach-Object { "$_" }
Write-Output "PAPER SCREEN DONE $(Get-Date -Format HH:mm)"
