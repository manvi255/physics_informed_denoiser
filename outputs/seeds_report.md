# Seeds report: is the gain real?

Test set: 687 slices from 10 test patients (never used in training), each at 4 doses (* = dose never seen in training). Each method was trained with several random seeds; values are mean +- std over seeds of the per-seed test mean.

## PSNR (dB)

| Method (seeds) | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 42.87 | 39.85 | 36.83 | 33.78 |
| MSE (3) | 44.5 +- 0.21 | 43.1 +- 0.15 | 41.23 +- 0.11 | 38.85 +- 0.093 |
| Ours (PM + 3x edge) (3) | 44.95 +- 0.1 | 43.43 +- 0.096 | 41.44 +- 0.11 | 38.92 +- 0.14 |
| Ours (PM + 1x edge) (1) | 44.48 +- 0 | 43.14 +- 0 | 41.3 +- 0 | 38.89 +- 0 |
| PDE only (1) | 43.93 +- 0 | 42.79 +- 0 | 41.17 +- 0 | 38.99 +- 0 |

**Ours (PM + 3x edge) minus MSE** (positive = Ours (PM + 3x edge) better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.4494 | [+0.38, +0.505] (significant) | +1.0% | 3/3 |
| 62500* | +0.3317 | [+0.292, +0.37] (significant) | +0.8% | 3/3 |
| 31250 | +0.2064 | [+0.177, +0.243] (significant) | +0.5% | 3/3 |
| 15625* | +0.06783 | [+0.0404, +0.103] (significant) | +0.2% | 3/3 |

**Ours (PM + 1x edge) minus MSE** (positive = Ours (PM + 1x edge) better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -0.02516 | [-0.102, +0.0603] | -0.1% | 1/1 |
| 62500* | +0.04338 | [-0.00837, +0.0957] | +0.1% | 1/1 |
| 31250 | +0.07227 | [+0.0407, +0.101] (significant) | +0.2% | 1/1 |
| 15625* | +0.0453 | [+0.0253, +0.065] (significant) | +0.1% | 1/1 |

**PDE only minus MSE** (positive = PDE only better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -0.5737 | [-0.686, -0.464] (significant) | -1.3% | 0/1 |
| 62500* | -0.3058 | [-0.423, -0.204] (significant) | -0.7% | 0/1 |
| 31250 | -0.06058 | [-0.167, +0.0247] | -0.1% | 1/1 |
| 15625* | +0.1359 | [+0.0531, +0.199] (significant) | +0.3% | 1/1 |

## SSIM

| Method (seeds) | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 0.9521 | 0.9135 | 0.8534 | 0.7681 |
| MSE (3) | 0.9755 +- 0.00042 | 0.9675 +- 0.00029 | 0.9531 +- 0.00034 | 0.9244 +- 0.00086 |
| Ours (PM + 3x edge) (3) | 0.9761 +- 0.00026 | 0.968 +- 0.00026 | 0.9531 +- 0.00058 | 0.9224 +- 0.0025 |
| Ours (PM + 1x edge) (1) | 0.9751 +- 0 | 0.9676 +- 0 | 0.9533 +- 0 | 0.9237 +- 0 |
| PDE only (1) | 0.9737 +- 0 | 0.9672 +- 0 | 0.9548 +- 0 | 0.9294 +- 0 |

**Ours (PM + 3x edge) minus MSE** (positive = Ours (PM + 3x edge) better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.0006671 | [+0.00041, +0.00102] (significant) | +0.1% | 3/3 |
| 62500* | +0.0004893 | [+7.27e-05, +0.001] (significant) | +0.1% | 3/3 |
| 31250 | -7.627e-05 | [-0.000737, +0.000652] | -0.0% | 1/3 |
| 15625* | -0.002049 | [-0.00293, -0.0012] (significant) | -0.2% | 1/3 |

**Ours (PM + 1x edge) minus MSE** (positive = Ours (PM + 1x edge) better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -0.0003557 | [-0.000636, -0.000116] (significant) | -0.0% | 1/1 |
| 62500* | +8.618e-05 | [-0.000148, +0.000356] | +0.0% | 1/1 |
| 31250 | +0.000193 | [-0.000314, +0.00081] | +0.0% | 1/1 |
| 15625* | -0.0006805 | [-0.0013, +1.46e-05] | -0.1% | 1/1 |

**PDE only minus MSE** (positive = PDE only better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -0.00175 | [-0.00276, -0.000889] (significant) | -0.2% | 0/1 |
| 62500* | -0.0003405 | [-0.00112, +0.000305] | -0.0% | 0/1 |
| 31250 | +0.001661 | [+0.000932, +0.00222] (significant) | +0.2% | 1/1 |
| 15625* | +0.004948 | [+0.00404, +0.00562] (significant) | +0.5% | 1/1 |

## RMSE (HU)

| Method (seeds) | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 21.05 | 29.81 | 42.26 | 60.09 |
| MSE (3) | 16.81 +- 0.54 | 19.43 +- 0.48 | 23.65 +- 0.46 | 30.73 +- 0.58 |
| Ours (PM + 3x edge) (3) | 16.1 +- 0.28 | 18.8 +- 0.26 | 23.19 +- 0.31 | 30.68 +- 0.59 |
| Ours (PM + 1x edge) (1) | 17.17 +- 0 | 19.59 +- 0 | 23.7 +- 0 | 30.88 +- 0 |
| PDE only (1) | 18.21 +- 0 | 20.36 +- 0 | 24.06 +- 0 | 30.57 +- 0 |

**Ours (PM + 3x edge) minus MSE** (positive = Ours (PM + 3x edge) better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.7158 | [+0.617, +0.818] (significant) | +4.3% | 3/3 |
| 62500* | +0.6318 | [+0.55, +0.739] (significant) | +3.3% | 3/3 |
| 31250 | +0.4605 | [+0.365, +0.582] (significant) | +1.9% | 3/3 |
| 15625* | +0.04408 | [-0.0776, +0.188] | +0.1% | 2/3 |

**Ours (PM + 1x edge) minus MSE** (positive = Ours (PM + 1x edge) better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -0.3526 | [-0.492, -0.208] (significant) | -2.1% | 1/1 |
| 62500* | -0.1628 | [-0.269, -0.068] (significant) | -0.8% | 1/1 |
| 31250 | -0.04478 | [-0.12, +0.0141] | -0.2% | 1/1 |
| 15625* | -0.1517 | [-0.206, -0.11] (significant) | -0.5% | 1/1 |

**PDE only minus MSE** (positive = PDE only better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -1.394 | [-1.76, -1.07] (significant) | -8.3% | 0/1 |
| 62500* | -0.9298 | [-1.27, -0.653] (significant) | -4.8% | 0/1 |
| 31250 | -0.4116 | [-0.717, -0.183] (significant) | -1.7% | 1/1 |
| 15625* | +0.159 | [-0.0995, +0.34] | +0.5% | 1/1 |

## Edge RMSE (HU)

| Method (seeds) | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 20.04 | 28.38 | 40.24 | 57.25 |
| MSE (3) | 21.42 +- 1.1 | 25.93 +- 0.98 | 33.13 +- 0.91 | 44.47 +- 0.97 |
| Ours (PM + 3x edge) (3) | 19.2 +- 0.51 | 23.73 +- 0.59 | 30.91 +- 0.78 | 42.2 +- 1.1 |
| Ours (PM + 1x edge) (1) | 21.09 +- 0 | 25.39 +- 0 | 32.41 +- 0 | 43.65 +- 0 |
| PDE only (1) | 23.86 +- 0 | 27.78 +- 0 | 34.33 +- 0 | 44.99 +- 0 |

**Ours (PM + 3x edge) minus MSE** (positive = Ours (PM + 3x edge) better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +2.214 | [+2.01, +2.41] (significant) | +10.3% | 3/3 |
| 62500* | +2.2 | [+2.01, +2.37] (significant) | +8.5% | 3/3 |
| 31250 | +2.228 | [+2.02, +2.41] (significant) | +6.7% | 3/3 |
| 15625* | +2.269 | [+2.02, +2.48] (significant) | +5.1% | 3/3 |

**Ours (PM + 1x edge) minus MSE** (positive = Ours (PM + 1x edge) better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.3291 | [+0.0259, +0.633] (significant) | +1.5% | 1/1 |
| 62500* | +0.5402 | [+0.284, +0.787] (significant) | +2.1% | 1/1 |
| 31250 | +0.7202 | [+0.496, +0.922] (significant) | +2.2% | 1/1 |
| 15625* | +0.8181 | [+0.593, +0.994] (significant) | +1.8% | 1/1 |

**PDE only minus MSE** (positive = PDE only better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -2.443 | [-3.03, -1.97] (significant) | -11.4% | 0/1 |
| 62500* | -1.852 | [-2.39, -1.43] (significant) | -7.1% | 0/1 |
| 31250 | -1.2 | [-1.67, -0.842] (significant) | -3.6% | 0/1 |
| 15625* | -0.5225 | [-0.903, -0.236] (significant) | -1.2% | 1/1 |

## Flat RMSE (HU)

| Method (seeds) | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 21.11 | 29.89 | 42.39 | 60.25 |
| MSE (3) | 13.76 +- 0.25 | 15.87 +- 0.18 | 19.25 +- 0.2 | 25.06 +- 0.36 |
| Ours (PM + 3x edge) (3) | 13.68 +- 0.096 | 15.92 +- 0.074 | 19.51 +- 0.039 | 25.83 +- 0.39 |
| Ours (PM + 1x edge) (1) | 13.94 +- 0 | 15.98 +- 0 | 19.38 +- 0 | 25.46 +- 0 |
| PDE only (1) | 14.18 +- 0 | 15.93 +- 0 | 18.92 +- 0 | 24.3 +- 0 |

**Ours (PM + 3x edge) minus MSE** (positive = Ours (PM + 3x edge) better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.07665 | [+0.011, +0.152] (significant) | +0.6% | 2/3 |
| 62500* | -0.04834 | [-0.157, +0.0675] | -0.3% | 1/3 |
| 31250 | -0.2673 | [-0.432, -0.101] (significant) | -1.4% | 0/3 |
| 15625* | -0.7681 | [-0.967, -0.582] (significant) | -3.1% | 0/3 |

**Ours (PM + 1x edge) minus MSE** (positive = Ours (PM + 1x edge) better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -0.1774 | [-0.244, -0.124] (significant) | -1.3% | 1/1 |
| 62500* | -0.1096 | [-0.16, -0.059] (significant) | -0.7% | 1/1 |
| 31250 | -0.1339 | [-0.225, -0.0374] (significant) | -0.7% | 1/1 |
| 15625* | -0.3919 | [-0.479, -0.301] (significant) | -1.6% | 0/1 |

**PDE only minus MSE** (positive = PDE only better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -0.4181 | [-0.609, -0.247] (significant) | -3.0% | 0/1 |
| 62500* | -0.06761 | [-0.217, +0.0585] | -0.4% | 1/1 |
| 31250 | +0.3266 | [+0.214, +0.42] (significant) | +1.7% | 1/1 |
| 15625* | +0.7685 | [+0.659, +0.865] (significant) | +3.1% | 1/1 |

