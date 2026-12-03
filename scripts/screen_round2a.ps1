# Phase 4 screening round 2a: two more settings of the ORIGINAL idea (PM, PDE-residual form),
# same short schedule as round 1, so nobody can say I only tried one setting.
# Run from D:\pinn:   powershell -ExecutionPolicy Bypass -File scripts\screen_round2a.ps1
$py = ".venv\Scripts\python.exe"
$common = @("--epochs", "8", "--patches", "4000", "--val-slices", "5")
$runs = @(
    @("screen_pm_noise_res_lam05", "--loss", "pm_noise_res", "--lam", "0.5", "--c", "1"),
    @("screen_pm_noise_res_c2",    "--loss", "pm_noise_res", "--lam", "0.2", "--c", "2")
)
foreach ($r in $runs) {
    $name = $r[0]; $rest = $r[1..($r.Length - 1)]
    Write-Output "===== $name  $(Get-Date -Format HH:mm) ====="
    & $py scripts\train.py --name $name @common @rest 2>&1 | ForEach-Object { "$_" }
    & $py scripts\evaluate.py --run "runs\$name" 2>&1 | ForEach-Object { "$_" }
}
Write-Output "ROUND 2A DONE $(Get-Date -Format HH:mm)"
