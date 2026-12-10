# RED-CNN (Chen et al. 2017) with MSE vs with my loss. Resumable.
$py = ".venv\Scripts\python.exe"
function Step($msg) { Write-Output "===== $msg  $(Get-Date -Format 'MM-dd HH:mm') =====" }
function Run { & $py @args 2>&1 | ForEach-Object { "$_" }; if ($LASTEXITCODE -ne 0) { Write-Output "FAILED: $args"; exit 1 } }
$runs = @(
    @("redcnn_mse",     "--loss", "mse"),
    @("redcnn_pm_edge", "--loss", "pm_edge", "--lam", "0.2", "--lam2", "3", "--c", "2")
)
foreach ($r in $runs) {
    Step "train $($r[0])"
    Run scripts\train.py --name $r[0] --arch redcnn --channels 48 --lr 2e-4 @($r[1..($r.Length - 1)])
}
Step "score RED-CNN models on all test slices"
Run scripts\eval_test_all.py runs\redcnn_mse runs\redcnn_pm_edge
Run scripts\seed_report.py --base "RED-CNN + MSE=runs\redcnn_mse" --comp "RED-CNN + my loss=runs\redcnn_pm_edge" `
    --comp "DnCNN + MSE=runs\mse_baseline,runs\full_mse_s1,runs\full_mse_s2" `
    --comp "DnCNN + my loss=runs\full_pm_edge_c2_lam2_3,runs\full_pm_edge_c2_lam2_3_s1,runs\full_pm_edge_c2_lam2_3_s2" --out outputs\redcnn_report.md
Step "nodule test for RED-CNN"
Run scripts\nodule_test.py --base "RED-CNN + MSE=runs\redcnn_mse" --comp "RED-CNN + my loss=runs\redcnn_pm_edge" --out outputs\nodule_report_redcnn.md
Write-Output "REDCNN PIPELINE DONE $(Get-Date -Format 'MM-dd HH:mm')"
