# Full 30-epoch runs of the screening winners, then test evaluation.
# Resumable: evaluated runs are skipped, training resumes from checkpoint.
$py = ".venv\Scripts\python.exe"
$runs = @(
    @("full_pm_edge_c2",        "--loss", "pm_edge",      "--lam", "0.2", "--lam2", "1", "--c", "2"),
    @("full_pm_noise_res_c2",   "--loss", "pm_noise_res", "--lam", "0.2", "--c", "2"),
    @("full_pm_edge_c2_lam2_3", "--loss", "pm_edge",      "--lam", "0.2", "--lam2", "3", "--c", "2")
)
foreach ($r in $runs) {
    $name = $r[0]; $rest = $r[1..($r.Length - 1)]
    if (Test-Path "runs\$name\test_metrics.json") {
        Write-Output "===== $name already finished and evaluated - skipping ====="
        continue
    }
    Write-Output "===== $name  $(Get-Date -Format HH:mm) ====="
    & $py scripts\train.py --name $name @rest 2>&1 | ForEach-Object { "$_" }
    if ($LASTEXITCODE -ne 0) { Write-Output "TRAINING FAILED for $name (exit $LASTEXITCODE) - stopping"; exit 1 }
    & $py scripts\evaluate.py --run "runs\$name" 2>&1 | ForEach-Object { "$_" }
    & $py scripts\compare_runs.py "runs\mse_baseline" "runs\full_*" --out outputs\comparison_full.md 2>&1 | ForEach-Object { "$_" }
}
Write-Output "FULL RUNS DONE $(Get-Date -Format HH:mm)"
