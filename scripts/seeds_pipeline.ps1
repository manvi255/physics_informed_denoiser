# Is the gain real or luck?  (1) simulate ALL 687 test slices, (2) score the existing models on
# them, (3) train MSE and my best loss with 2 more random seeds each, scoring each new model,
# (4) after every step, rebuild outputs\seeds_report.md (means, seed spread, 95% CIs).
# Run from D:\pinn:   powershell -ExecutionPolicy Bypass -File scripts\seeds_pipeline.ps1
# SAFE TO STOP: rerun it. Finished chunks / scores are skipped, training resumes from checkpoint.
$py = ".venv\Scripts\python.exe"
function Report {
    $mse  = (@("runs\mse_baseline") + (Get-ChildItem runs -Directory -Filter "full_mse_s*" | Where-Object { Test-Path "$($_.FullName)\test_all_per_slice.csv" } | ForEach-Object { "runs\$($_.Name)" })) -join ","
    $ours = (@("runs\full_pm_edge_c2_lam2_3") + (Get-ChildItem runs -Directory -Filter "full_pm_edge_c2_lam2_3_s*" | Where-Object { Test-Path "$($_.FullName)\test_all_per_slice.csv" } | ForEach-Object { "runs\$($_.Name)" })) -join ","
    & $py scripts\seed_report.py --base "MSE=$mse" --comp "Ours (PM + 3x edge)=$ours" --comp "Ours (PM + 1x edge)=runs\full_pm_edge_c2" --comp "PDE only=runs\full_pm_noise_res_c2" 2>&1 | Select-Object -Last 1 | ForEach-Object { "$_" }
}

Write-Output "===== simulate all test slices  $(Get-Date -Format HH:mm) ====="
& $py scripts\simulate_test_all.py --workers 2 2>&1 | ForEach-Object { "$_" }
if ($LASTEXITCODE -ne 0) { Write-Output "SIMULATION FAILED - stopping"; exit 1 }

Write-Output "===== score existing models on all test slices  $(Get-Date -Format HH:mm) ====="
& $py scripts\eval_test_all.py runs\mse_baseline runs\full_pm_edge_c2_lam2_3 runs\full_pm_edge_c2 runs\full_pm_noise_res_c2 2>&1 | ForEach-Object { "$_" }
if ($LASTEXITCODE -ne 0) { Write-Output "SCORING FAILED - stopping"; exit 1 }
Report
Write-Output "STAGE 1 DONE (seed 0 on all test slices) $(Get-Date -Format HH:mm)"

$runs = @(
    @("full_pm_edge_c2_lam2_3_s1", "--seed", "1", "--loss", "pm_edge", "--lam", "0.2", "--lam2", "3", "--c", "2"),
    @("full_mse_s1",               "--seed", "1", "--loss", "mse"),
    @("full_pm_edge_c2_lam2_3_s2", "--seed", "2", "--loss", "pm_edge", "--lam", "0.2", "--lam2", "3", "--c", "2"),
    @("full_mse_s2",               "--seed", "2", "--loss", "mse")
)
foreach ($r in $runs) {
    $name = $r[0]; $rest = $r[1..($r.Length - 1)]
    if (Test-Path "runs\$name\test_all_per_slice.csv") { Write-Output "===== $name already trained and scored - skipping ====="; continue }
    Write-Output "===== train $name  $(Get-Date -Format HH:mm) ====="
    & $py scripts\train.py --name $name @rest 2>&1 | ForEach-Object { "$_" }
    if ($LASTEXITCODE -ne 0) { Write-Output "TRAINING FAILED for $name - stopping"; exit 1 }
    & $py scripts\eval_test_all.py "runs\$name" 2>&1 | ForEach-Object { "$_" }
    if ($LASTEXITCODE -ne 0) { Write-Output "SCORING FAILED for $name - stopping"; exit 1 }
    Report
    Write-Output "RUN DONE $name $(Get-Date -Format HH:mm)"
}
Write-Output "SEEDS PIPELINE DONE $(Get-Date -Format HH:mm)"
