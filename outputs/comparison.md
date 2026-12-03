### Dose 125000 (seen in training)

| run | loss | lam | lam2 | c | PSNR | SSIM | RMSE (HU) | edge RMSE (HU) | flat RMSE (HU) |
|---|---|---|---|---|---|---|---|---|---|
| (noisy input) | - | - | - | - | 42.67 | 0.948 | 21.2 | 20.2 | 21.3 |
| mse_baseline | mse | 0 | 0 | - | 44.42 | 0.977 | 16.6 | 22.2 | 13.2 |
| screen_edge_c2 | edge | 1.0 | 0.0 | 2.0 | 41.83 | 0.962 | 22.6 | 32.5 | 17.5 |
| screen_edge_c2_lam3 | edge | 3.0 | 0.0 | 2.0 | 42.43 | 0.963 | 20.9 | 27.8 | 17.2 |
| screen_edge_fixed_c2 | edge_fixed | 1.0 | 0.0 | 2.0 | 41.79 | 0.960 | 22.7 | 33.6 | 17.6 |
| screen_mse | mse | 0.0 | 0 | 1.0 | 41.27 | 0.962 | 23.4 | 38.0 | 16.9 |
| screen_pm_edge_c2 | pm_edge | 0.2 | 1.0 | 2.0 | 42.08 | 0.962 | 21.7 | 31.6 | 16.6 |
| screen_pm_fixed | pm_fixed | 0.5 | 0 | 1.0 | 41.22 | 0.962 | 23.5 | 38.1 | 17.0 |
| screen_pm_noise | pm_noise | 0.5 | 0 | 1.0 | 41.23 | 0.962 | 23.6 | 38.2 | 17.0 |
| screen_pm_noise_res | pm_noise_res | 0.2 | 0 | 1.0 | 41.43 | 0.964 | 22.9 | 38.8 | 15.9 |
| screen_pm_noise_res_c2 | pm_noise_res | 0.2 | 0.0 | 2.0 | 41.57 | 0.965 | 22.5 | 36.6 | 16.2 |
| screen_pm_noise_res_lam05 | pm_noise_res | 0.5 | 0 | 1.0 | 41.56 | 0.966 | 22.7 | 38.8 | 15.9 |
| screen_tv | tv | 0.001 | 0 | 1.0 | 41.22 | 0.962 | 23.6 | 38.3 | 17.1 |
| screen_wmse | wmse | 0.0 | 0 | 1.0 | 41.65 | 0.950 | 23.8 | 29.7 | 20.9 |

### Dose 62500 (UNSEEN in training)

| run | loss | lam | lam2 | c | PSNR | SSIM | RMSE (HU) | edge RMSE (HU) | flat RMSE (HU) |
|---|---|---|---|---|---|---|---|---|---|
| (noisy input) | - | - | - | - | 39.65 | 0.908 | 30.0 | 28.6 | 30.1 |
| mse_baseline | mse | 0 | 0 | - | 42.99 | 0.969 | 19.2 | 26.8 | 15.3 |
| screen_edge_c2 | edge | 1.0 | 0.0 | 2.0 | 40.17 | 0.941 | 26.4 | 37.6 | 21.1 |
| screen_edge_c2_lam3 | edge | 3.0 | 0.0 | 2.0 | 40.53 | 0.941 | 25.3 | 33.5 | 21.3 |
| screen_edge_fixed_c2 | edge_fixed | 1.0 | 0.0 | 2.0 | 40.12 | 0.939 | 26.7 | 38.7 | 21.3 |
| screen_mse | mse | 0.0 | 0 | 1.0 | 39.86 | 0.944 | 26.9 | 42.5 | 20.3 |
| screen_pm_edge_c2 | pm_edge | 0.2 | 1.0 | 2.0 | 40.46 | 0.945 | 25.2 | 36.8 | 19.7 |
| screen_pm_fixed | pm_fixed | 0.5 | 0 | 1.0 | 39.85 | 0.944 | 26.9 | 42.6 | 20.2 |
| screen_pm_noise | pm_noise | 0.5 | 0 | 1.0 | 39.86 | 0.945 | 26.9 | 42.6 | 20.2 |
| screen_pm_noise_res | pm_noise_res | 0.2 | 0 | 1.0 | 40.04 | 0.948 | 26.0 | 43.0 | 18.9 |
| screen_pm_noise_res_c2 | pm_noise_res | 0.2 | 0.0 | 2.0 | 40.20 | 0.950 | 25.5 | 41.0 | 18.9 |
| screen_pm_noise_res_lam05 | pm_noise_res | 0.5 | 0 | 1.0 | 40.15 | 0.950 | 25.8 | 43.0 | 18.9 |
| screen_tv | tv | 0.001 | 0 | 1.0 | 39.86 | 0.945 | 26.9 | 42.7 | 20.2 |
| screen_wmse | wmse | 0.0 | 0 | 1.0 | 39.29 | 0.913 | 31.1 | 36.1 | 28.7 |

### Dose 31250 (seen in training)

| run | loss | lam | lam2 | c | PSNR | SSIM | RMSE (HU) | edge RMSE (HU) | flat RMSE (HU) |
|---|---|---|---|---|---|---|---|---|---|
| (noisy input) | - | - | - | - | 36.63 | 0.846 | 42.5 | 40.3 | 42.7 |
| mse_baseline | mse | 0 | 0 | - | 41.10 | 0.954 | 23.5 | 34.0 | 18.7 |
| screen_edge_c2 | edge | 1.0 | 0.0 | 2.0 | 37.98 | 0.902 | 33.2 | 45.9 | 27.4 |
| screen_edge_c2_lam3 | edge | 3.0 | 0.0 | 2.0 | 38.16 | 0.901 | 32.6 | 42.4 | 28.3 |
| screen_edge_fixed_c2 | edge_fixed | 1.0 | 0.0 | 2.0 | 37.94 | 0.900 | 33.5 | 46.9 | 27.7 |
| screen_mse | mse | 0.0 | 0 | 1.0 | 37.92 | 0.910 | 33.0 | 49.9 | 26.1 |
| screen_pm_edge_c2 | pm_edge | 0.2 | 1.0 | 2.0 | 38.34 | 0.912 | 31.3 | 45.1 | 25.1 |
| screen_pm_fixed | pm_fixed | 0.5 | 0 | 1.0 | 37.96 | 0.911 | 32.9 | 50.0 | 25.8 |
| screen_pm_noise | pm_noise | 0.5 | 0 | 1.0 | 37.97 | 0.911 | 32.8 | 50.0 | 25.7 |
| screen_pm_noise_res | pm_noise_res | 0.2 | 0 | 1.0 | 38.13 | 0.916 | 31.6 | 50.1 | 24.1 |
| screen_pm_noise_res_c2 | pm_noise_res | 0.2 | 0.0 | 2.0 | 38.30 | 0.920 | 30.8 | 48.2 | 23.6 |
| screen_pm_noise_res_lam05 | pm_noise_res | 0.5 | 0 | 1.0 | 38.22 | 0.920 | 31.3 | 50.0 | 23.9 |
| screen_tv | tv | 0.001 | 0 | 1.0 | 37.98 | 0.911 | 32.8 | 50.1 | 25.8 |
| screen_wmse | wmse | 0.0 | 0 | 1.0 | 36.65 | 0.855 | 42.0 | 45.8 | 40.1 |

### Dose 15625 (UNSEEN in training)

| run | loss | lam | lam2 | c | PSNR | SSIM | RMSE (HU) | edge RMSE (HU) | flat RMSE (HU) |
|---|---|---|---|---|---|---|---|---|---|
| (noisy input) | - | - | - | - | 33.57 | 0.758 | 60.5 | 57.3 | 60.9 |
| mse_baseline | mse | 0 | 0 | - | 38.64 | 0.923 | 30.9 | 45.5 | 24.9 |
| screen_edge_c2 | edge | 1.0 | 0.0 | 2.0 | 35.31 | 0.834 | 44.8 | 59.4 | 38.5 |
| screen_edge_c2_lam3 | edge | 3.0 | 0.0 | 2.0 | 35.37 | 0.832 | 44.8 | 56.4 | 39.8 |
| screen_edge_fixed_c2 | edge_fixed | 1.0 | 0.0 | 2.0 | 35.26 | 0.832 | 45.4 | 60.2 | 39.1 |
| screen_mse | mse | 0.0 | 0 | 1.0 | 35.43 | 0.846 | 43.9 | 62.4 | 36.5 |
| screen_pm_edge_c2 | pm_edge | 0.2 | 1.0 | 2.0 | 35.69 | 0.850 | 42.0 | 58.5 | 35.0 |
| screen_pm_fixed | pm_fixed | 0.5 | 0 | 1.0 | 35.50 | 0.849 | 43.5 | 62.4 | 35.9 |
| screen_pm_noise | pm_noise | 0.5 | 0 | 1.0 | 35.50 | 0.850 | 43.4 | 62.4 | 35.7 |
| screen_pm_noise_res | pm_noise_res | 0.2 | 0 | 1.0 | 35.65 | 0.857 | 41.6 | 62.2 | 33.6 |
| screen_pm_noise_res_c2 | pm_noise_res | 0.2 | 0.0 | 2.0 | 35.81 | 0.863 | 40.6 | 60.4 | 32.7 |
| screen_pm_noise_res_lam05 | pm_noise_res | 0.5 | 0 | 1.0 | 35.74 | 0.862 | 41.0 | 61.9 | 33.1 |
| screen_tv | tv | 0.001 | 0 | 1.0 | 35.52 | 0.850 | 43.4 | 62.5 | 35.8 |
| screen_wmse | wmse | 0.0 | 0 | 1.0 | 33.77 | 0.770 | 58.6 | 61.0 | 57.1 |

