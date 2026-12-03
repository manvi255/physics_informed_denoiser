### Dose 125000 (seen in training)

| run | loss | lam | lam2 | c | PSNR | SSIM | RMSE (HU) | edge RMSE (HU) | flat RMSE (HU) |
|---|---|---|---|---|---|---|---|---|---|
| (noisy input) | - | - | - | - | 42.67 | 0.948 | 21.2 | 20.2 | 21.3 |
| mse_baseline | mse | 0 | 0 | - | 44.42 | 0.977 | 16.6 | 22.2 | 13.2 |
| full_pm_edge_c2 | pm_edge | 0.2 | 1.0 | 2.0 | 44.63 | 0.977 | 16.3 | 20.7 | 13.1 |
| full_pm_edge_c2_lam2_3 | pm_edge | 0.2 | 3.0 | 2.0 | 44.97 | 0.978 | 15.7 | 19.5 | 13.0 |
| full_pm_noise_res_c2 | pm_noise_res | 0.2 | 0.0 | 2.0 | 44.09 | 0.976 | 17.3 | 23.5 | 13.3 |

### Dose 62500 (UNSEEN in training)

| run | loss | lam | lam2 | c | PSNR | SSIM | RMSE (HU) | edge RMSE (HU) | flat RMSE (HU) |
|---|---|---|---|---|---|---|---|---|---|
| (noisy input) | - | - | - | - | 39.65 | 0.908 | 30.0 | 28.6 | 30.1 |
| mse_baseline | mse | 0 | 0 | - | 42.99 | 0.969 | 19.2 | 26.8 | 15.3 |
| full_pm_edge_c2 | pm_edge | 0.2 | 1.0 | 2.0 | 43.19 | 0.969 | 18.9 | 25.3 | 15.2 |
| full_pm_edge_c2_lam2_3 | pm_edge | 0.2 | 3.0 | 2.0 | 43.36 | 0.970 | 18.4 | 24.4 | 15.2 |
| full_pm_noise_res_c2 | pm_noise_res | 0.2 | 0.0 | 2.0 | 42.86 | 0.969 | 19.6 | 27.7 | 15.1 |

### Dose 31250 (seen in training)

| run | loss | lam | lam2 | c | PSNR | SSIM | RMSE (HU) | edge RMSE (HU) | flat RMSE (HU) |
|---|---|---|---|---|---|---|---|---|---|
| (noisy input) | - | - | - | - | 36.63 | 0.846 | 42.5 | 40.3 | 42.7 |
| mse_baseline | mse | 0 | 0 | - | 41.10 | 0.954 | 23.5 | 34.0 | 18.7 |
| full_pm_edge_c2 | pm_edge | 0.2 | 1.0 | 2.0 | 41.28 | 0.954 | 23.1 | 32.3 | 18.7 |
| full_pm_edge_c2_lam2_3 | pm_edge | 0.2 | 3.0 | 2.0 | 41.30 | 0.953 | 22.9 | 31.7 | 18.8 |
| full_pm_noise_res_c2 | pm_noise_res | 0.2 | 0.0 | 2.0 | 41.16 | 0.956 | 23.4 | 34.3 | 18.1 |

### Dose 15625 (UNSEEN in training)

| run | loss | lam | lam2 | c | PSNR | SSIM | RMSE (HU) | edge RMSE (HU) | flat RMSE (HU) |
|---|---|---|---|---|---|---|---|---|---|
| (noisy input) | - | - | - | - | 33.57 | 0.758 | 60.5 | 57.3 | 60.9 |
| mse_baseline | mse | 0 | 0 | - | 38.64 | 0.923 | 30.9 | 45.5 | 24.9 |
| full_pm_edge_c2 | pm_edge | 0.2 | 1.0 | 2.0 | 38.79 | 0.923 | 30.5 | 43.8 | 25.0 |
| full_pm_edge_c2_lam2_3 | pm_edge | 0.2 | 3.0 | 2.0 | 38.67 | 0.919 | 30.9 | 43.5 | 25.5 |
| full_pm_noise_res_c2 | pm_noise_res | 0.2 | 0.0 | 2.0 | 38.89 | 0.929 | 30.1 | 45.1 | 23.7 |

