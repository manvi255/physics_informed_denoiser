# Waits for the seeds pipeline to finish, then runs the synthetic-nodule test on all models.
# SAFE TO STOP: rerun it. The nodule set and each model's scores are cached and skipped.
$py = ".venv\Scripts\python.exe"
Write-Output "===== waiting for seeds pipeline  $(Get-Date -Format HH:mm) ====="
while (-not (Select-String -Path outputs\seeds_log.txt -Pattern "SEEDS PIPELINE DONE" -Quiet)) {
    if (Select-String -Path outputs\seeds_log.txt -Pattern "FAILED|Traceback" -Quiet) { Write-Output "SEEDS PIPELINE FAILED - nodule test not started"; exit 1 }
    Start-Sleep -Seconds 60
}
Write-Output "===== nodule test  $(Get-Date -Format HH:mm) ====="
& $py scripts\nodule_test.py --base "MSE=runs\mse_baseline,runs\full_mse_s1,runs\full_mse_s2" `
    --comp "Ours (PM + 3x edge)=runs\full_pm_edge_c2_lam2_3,runs\full_pm_edge_c2_lam2_3_s1,runs\full_pm_edge_c2_lam2_3_s2" `
    --comp "Ours (PM + 1x edge)=runs\full_pm_edge_c2" --comp "PDE only=runs\full_pm_noise_res_c2" --workers 2 2>&1 | ForEach-Object { "$_" }
if ($LASTEXITCODE -ne 0) { Write-Output "NODULE TEST FAILED"; exit 1 }
Write-Output "NODULE TEST DONE $(Get-Date -Format HH:mm)"
