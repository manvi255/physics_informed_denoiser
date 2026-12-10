# Mayo download, unzip and real-noise test. Resumable.
$py = ".venv\Scripts\python.exe"
Write-Output "===== download  $(Get-Date -Format HH:mm) ====="
& "C:\Program Files\Git\bin\bash.exe" scripts/download_mayo.sh 2>&1 | ForEach-Object { "$_" }
Write-Output "===== unzip  $(Get-Date -Format HH:mm) ====="
& $py scripts\extract_mayo.py 2>&1 | ForEach-Object { "$_" }
if ($LASTEXITCODE -ne 0) { Write-Output "UNZIP FAILED"; exit 1 }
Write-Output "===== real-noise test  $(Get-Date -Format HH:mm) ====="
& $py scripts\mayo_eval.py --base "MSE=runs\mse_baseline,runs\full_mse_s1,runs\full_mse_s2" `
    --comp "Ours (PM + 3x edge)=runs\full_pm_edge_c2_lam2_3,runs\full_pm_edge_c2_lam2_3_s1,runs\full_pm_edge_c2_lam2_3_s2" `
    --comp "Ours (PM + 1x edge)=runs\full_pm_edge_c2" --comp "PDE only=runs\full_pm_noise_res_c2" 2>&1 | ForEach-Object { "$_" }
if ($LASTEXITCODE -ne 0) { Write-Output "MAYO TEST FAILED"; exit 1 }
Write-Output "MAYO TEST DONE $(Get-Date -Format HH:mm)"
