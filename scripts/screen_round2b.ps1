# Phase 4 screening round 2b: the noise-calibrated EDGE-FIDELITY term, its fixed-threshold
# control, and the full combination (PM residual + edge term). Same short schedule as before.
# Run from D:\pinn:   powershell -ExecutionPolicy Bypass -File scripts\screen_round2b.ps1
$py = ".venv\Scripts\python.exe"
$common = @("--epochs", "8", "--patches", "4000", "--val-slices", "5")
$runs = @(
    @("screen_edge_c2",       "--loss", "edge",       "--lam", "1", "--c", "2"),
    @("screen_edge_fixed_c2", "--loss", "edge_fixed", "--lam", "1", "--c", "2"),
    @("screen_edge_c2_lam3",  "--loss", "edge",       "--lam", "3", "--c", "2"),
    @("screen_pm_edge_c2",    "--loss", "pm_edge",    "--lam", "0.2", "--lam2", "1", "--c", "2")
)
foreach ($r in $runs) {
    $name = $r[0]; $rest = $r[1..($r.Length - 1)]
    Write-Output "===== $name  $(Get-Date -Format HH:mm) ====="
    & $py scripts\train.py --name $name @common @rest 2>&1 | ForEach-Object { "$_" }
    & $py scripts\evaluate.py --run "runs\$name" 2>&1 | ForEach-Object { "$_" }
}
& $py scripts\compare_runs.py "runs\mse_baseline" "runs\screen_*" 2>&1 | ForEach-Object { "$_" }
Write-Output "ROUND 2B DONE $(Get-Date -Format HH:mm)"
