# Real-noise fixes: 1) lower training doses, 2) fine-tune on Mayo, 3) 1x edge weight.
# Resumable: finished steps are skipped, training resumes.
$py = ".venv\Scripts\python.exe"
function Step($msg) { Write-Output "===== $msg  $(Get-Date -Format 'MM-dd HH:mm') =====" }
function Run { & $py @args 2>&1 | ForEach-Object { "$_" }; if ($LASTEXITCODE -ne 0) { Write-Output "FAILED: $args"; exit 1 } }

Step "download 9 more Mayo patients"
& "C:\Program Files\Git\bin\bash.exe" scripts/download_mayo.sh 2>&1 | ForEach-Object { "$_" }
Run scripts\extract_mayo.py

Step "simulate low doses 8000 + 4000"
Run scripts\simulate_low_doses.py

$ld = @(
    @("lowdose_mse",           "--loss", "mse"),
    @("lowdose_pm_edge_lam2_3", "--loss", "pm_edge", "--lam", "0.2", "--lam2", "3", "--c", "2"),
    @("lowdose_pm_edge_lam2_1", "--loss", "pm_edge", "--lam", "0.2", "--lam2", "1", "--c", "2")
)
foreach ($r in $ld) {
    Step "train $($r[0]) (fix 1$(if ($r[0] -like '*lam2_1') {' + 3'}))"
    Run scripts\train.py --name $r[0] --sim-dir sim_low @($r[1..($r.Length - 1)])
    Write-Output "TRAINED $($r[0]) $(Get-Date -Format 'MM-dd HH:mm')"
}

Step "score low-dose models on simulated test set (check normal doses did not get worse)"
Run scripts\eval_test_all.py runs\lowdose_mse runs\lowdose_pm_edge_lam2_3 runs\lowdose_pm_edge_lam2_1
Run scripts\seed_report.py --base "MSE (original)=runs\mse_baseline,runs\full_mse_s1,runs\full_mse_s2" `
    --comp "Ours 3x (original)=runs\full_pm_edge_c2_lam2_3,runs\full_pm_edge_c2_lam2_3_s1,runs\full_pm_edge_c2_lam2_3_s2" `
    --comp "Low-dose MSE=runs\lowdose_mse" --comp "Low-dose ours 3x=runs\lowdose_pm_edge_lam2_3" `
    --comp "Low-dose ours 1x=runs\lowdose_pm_edge_lam2_1" --out outputs\lowdose_sim_report.md

foreach ($r in $ld) {
    Step "fine-tune $($r[0]) on Mayo (fix 2)"
    Run scripts\finetune_mayo.py --init "runs\$($r[0])" --name "ft_$($r[0])"
}

Step "Mayo real-noise test, 6 test patients"
Run scripts\mayo_eval.py --base "MSE (original)=runs\mse_baseline,runs\full_mse_s1,runs\full_mse_s2" `
    --comp "Ours 3x (original)=runs\full_pm_edge_c2_lam2_3,runs\full_pm_edge_c2_lam2_3_s1,runs\full_pm_edge_c2_lam2_3_s2" `
    --comp "Ours 1x (original)=runs\full_pm_edge_c2" --comp "PDE only (original)=runs\full_pm_noise_res_c2" `
    --comp "Low-dose MSE=runs\lowdose_mse" --comp "Low-dose ours 3x=runs\lowdose_pm_edge_lam2_3" --comp "Low-dose ours 1x=runs\lowdose_pm_edge_lam2_1" `
    --comp "Fine-tuned MSE=runs\ft_lowdose_mse" --comp "Fine-tuned ours 3x=runs\ft_lowdose_pm_edge_lam2_3" --comp "Fine-tuned ours 1x=runs\ft_lowdose_pm_edge_lam2_1" `
    --out outputs\mayo_report.md
Run scripts\mayo_eval.py --base "Low-dose MSE=runs\lowdose_mse" --comp "Low-dose ours 3x=runs\lowdose_pm_edge_lam2_3" `
    --comp "Low-dose ours 1x=runs\lowdose_pm_edge_lam2_1" --out outputs\mayo_report_lowdose.md
Run scripts\mayo_eval.py --base "Fine-tuned MSE=runs\ft_lowdose_mse" --comp "Fine-tuned ours 3x=runs\ft_lowdose_pm_edge_lam2_3" `
    --comp "Fine-tuned ours 1x=runs\ft_lowdose_pm_edge_lam2_1" --out outputs\mayo_report_finetuned.md
Write-Output "FIXES PIPELINE DONE $(Get-Date -Format 'MM-dd HH:mm')"
