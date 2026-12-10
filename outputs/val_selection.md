# Loss selection on the validation patients

All 15 screening runs (8 epochs, seed 0) re-scored on 40 validation slices from the 10 validation patients, which are separate from the test patients. Values are means over the 4 doses.

| Run | edge RMSE (HU) | PSNR (dB) | flat RMSE (HU) |
|---|---|---|---|
| screen_pm_edge_c2_lam2_3 | 40.01 | 39.950 | 26.22 |
| screen_pm_edge_exp_lam2_3 | 40.10 | 40.008 | 26.25 |
| screen_edge_c2_lam3 | 40.69 | 39.713 | 28.70 |
| screen_pm_edge_hist_lam2_3 | 42.57 | 40.004 | 26.14 |
| screen_pm_edge_c2 | 43.66 | 39.725 | 26.36 |
| screen_edge_c2 | 43.87 | 39.474 | 28.23 |
| screen_wmse | 43.98 | 38.616 | 37.63 |
| screen_edge_fixed_c2 | 44.40 | 39.436 | 28.48 |
| screen_pm_noise_res_c2 | 46.68 | 39.657 | 24.88 |
| screen_mse | 47.87 | 39.368 | 26.65 |
| screen_pm_fixed | 47.94 | 39.379 | 26.48 |
| screen_tv | 47.98 | 39.385 | 26.47 |
| screen_pm_noise | 48.00 | 39.380 | 26.44 |
| screen_pm_noise_res | 49.23 | 39.485 | 25.18 |
| screen_pm_noise_res_lam05 | 49.41 | 39.584 | 24.95 |

The lowest validation edge error belongs to pm_edge with c = 2, lam = 0.2, lam2 = 3, the same setting used for the full runs, so the test results are unaffected by the selection.
