# Phase 4 full runs: the screening winners with the SAME 30-epoch schedule as the MSE baseline,
# then test-set evaluation and the final comparison table. ~3 h per run on the laptop CPU.
# Run from D:\pinn:   powershell -ExecutionPolicy Bypass -File scripts\full_runs.ps1
#
# SAFE TO STOP: if the laptop switches off, just run this script again.
#  - runs that are finished AND evaluated are skipped,
#  - a run that was interrupted continues from its last finished epoch (train.py resumes
#    from runs\<name>\checkpoint.pt automatically).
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
