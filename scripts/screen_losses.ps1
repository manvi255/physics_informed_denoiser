# Phase 4 screening: train every loss with the SAME short schedule, then evaluate and compare.
# Short schedule (8 epochs x 4000 patches, ~25-30 min per run on the laptop CPU) to rank the
# losses quickly; the winners get the full 30-epoch schedule afterwards (ideally on Kaggle).
# Run from D:\pinn:   powershell -ExecutionPolicy Bypass -File scripts\screen_losses.ps1
$ErrorActionPreference = "Continue"
$py = ".venv\Scripts\python.exe"
$common = @("--epochs", "8", "--patches", "4000", "--val-slices", "5")
$runs = @(
    @("screen_mse",          "--loss", "mse"),
    @("screen_pm_noise",     "--loss", "pm_noise",     "--lam", "0.5",   "--c", "1"),
    @("screen_pm_fixed",     "--loss", "pm_fixed",     "--lam", "0.5",   "--c", "1"),
    @("screen_tv",           "--loss", "tv",           "--lam", "0.001"),
    @("screen_wmse",         "--loss", "wmse"),
    @("screen_pm_noise_res", "--loss", "pm_noise_res", "--lam", "0.2",   "--c", "1")
)
foreach ($r in $runs) {
    $name = $r[0]; $rest = $r[1..($r.Length - 1)]
    Write-Output "===== $name  $(Get-Date -Format HH:mm) ====="
    & $py scripts\train.py --name $name @common @rest 2>&1 | ForEach-Object { "$_" }
    & $py scripts\evaluate.py --run "runs\$name" 2>&1 | ForEach-Object { "$_" }
}
& $py scripts\compare_runs.py "runs\mse_baseline" "runs\screen_*" 2>&1 | ForEach-Object { "$_" }
Write-Output "SCREENING DONE $(Get-Date -Format HH:mm)"
