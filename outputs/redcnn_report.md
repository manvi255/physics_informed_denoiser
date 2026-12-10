# Seeds report: is the gain real?

Test set: 687 slices from 10 test patients (never used in training), each at 4 doses (* = dose never seen in training). Each method was trained with several random seeds; values are mean +- std over seeds of the per-seed test mean.

## PSNR (dB)

| Method (seeds) | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 42.87 | 39.85 | 36.83 | 33.78 |
| RED-CNN + MSE (1) | 44.62 +- 0 | 43.33 +- 0 | 41.49 +- 0 | 39.01 +- 0 |
| RED-CNN + my loss (1) | 44.88 +- 0 | 43.48 +- 0 | 41.49 +- 0 | 38.8 +- 0 |
| DnCNN + MSE (3) | 44.5 +- 0.21 | 43.1 +- 0.15 | 41.23 +- 0.11 | 38.85 +- 0.093 |
| DnCNN + my loss (3) | 44.95 +- 0.1 | 43.43 +- 0.096 | 41.44 +- 0.11 | 38.92 +- 0.14 |

**RED-CNN + my loss minus RED-CNN + MSE** (positive = RED-CNN + my loss better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.2593 | [+0.199, +0.314] (significant) | +0.6% | 1/1 |
| 62500* | +0.1538 | [+0.115, +0.2] (significant) | +0.4% | 1/1 |
| 31250 | -0.003412 | [-0.035, +0.0372] | -0.0% | 0/1 |
| 15625* | -0.2029 | [-0.228, -0.169] (significant) | -0.5% | 0/1 |

**DnCNN + MSE minus RED-CNN + MSE** (positive = DnCNN + MSE better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -0.1228 | [-0.247, -0.0196] (significant) | -0.3% | 0/1 |
| 62500* | -0.2316 | [-0.315, -0.159] (significant) | -0.5% | 0/1 |
| 31250 | -0.2602 | [-0.309, -0.212] (significant) | -0.6% | 0/1 |
| 15625* | -0.1562 | [-0.193, -0.116] (significant) | -0.4% | 0/1 |

**DnCNN + my loss minus RED-CNN + MSE** (positive = DnCNN + my loss better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.3265 | [+0.234, +0.407] (significant) | +0.7% | 1/1 |
| 62500* | +0.1001 | [+0.018, +0.175] (significant) | +0.2% | 0/1 |
| 31250 | -0.05385 | [-0.119, +0.0119] | -0.1% | 0/1 |
| 15625* | -0.08836 | [-0.138, -0.0372] (significant) | -0.2% | 0/1 |

## SSIM

| Method (seeds) | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 0.9521 | 0.9135 | 0.8534 | 0.7681 |
| RED-CNN + MSE (1) | 0.9748 +- 0 | 0.9681 +- 0 | 0.9545 +- 0 | 0.9238 +- 0 |
| RED-CNN + my loss (1) | 0.975 +- 0 | 0.968 +- 0 | 0.9525 +- 0 | 0.9166 +- 0 |
| DnCNN + MSE (3) | 0.9755 +- 0.00042 | 0.9675 +- 0.00029 | 0.9531 +- 0.00034 | 0.9244 +- 0.00086 |
| DnCNN + my loss (3) | 0.9761 +- 0.00026 | 0.968 +- 0.00026 | 0.9531 +- 0.00058 | 0.9224 +- 0.0025 |

**RED-CNN + my loss minus RED-CNN + MSE** (positive = RED-CNN + my loss better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.0001568 | [-5.32e-05, +0.000412] | +0.0% | 1/1 |
| 62500* | -0.0001679 | [-0.00054, +0.000262] | -0.0% | 0/1 |
| 31250 | -0.00194 | [-0.00258, -0.00129] (significant) | -0.2% | 0/1 |
| 15625* | -0.007197 | [-0.00811, -0.00622] (significant) | -0.8% | 0/1 |

**DnCNN + MSE minus RED-CNN + MSE** (positive = DnCNN + MSE better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.0006495 | [-6.72e-05, +0.00151] | +0.1% | 1/1 |
| 62500* | -0.0005837 | [-0.000952, -0.000204] (significant) | -0.1% | 0/1 |
| 31250 | -0.001341 | [-0.00151, -0.00116] (significant) | -0.1% | 0/1 |
| 15625* | +0.0006509 | [+0.000285, +0.000918] (significant) | +0.1% | 0/1 |

**DnCNN + my loss minus RED-CNN + MSE** (positive = DnCNN + my loss better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.001317 | [+0.000357, +0.00251] (significant) | +0.1% | 1/1 |
| 62500* | -9.443e-05 | [-0.00087, +0.000781] | -0.0% | 0/1 |
| 31250 | -0.001417 | [-0.00213, -0.000719] (significant) | -0.1% | 0/1 |
| 15625* | -0.001398 | [-0.00222, -0.000584] (significant) | -0.2% | 0/1 |

## RMSE (HU)

| Method (seeds) | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 21.05 | 29.81 | 42.26 | 60.09 |
| RED-CNN + MSE (1) | 16.73 +- 0 | 19 +- 0 | 23 +- 0 | 30.41 +- 0 |
| RED-CNN + my loss (1) | 16.26 +- 0 | 18.69 +- 0 | 23.13 +- 0 | 31.56 +- 0 |
| DnCNN + MSE (3) | 16.81 +- 0.54 | 19.43 +- 0.48 | 23.65 +- 0.46 | 30.73 +- 0.58 |
| DnCNN + my loss (3) | 16.1 +- 0.28 | 18.8 +- 0.26 | 23.19 +- 0.31 | 30.68 +- 0.59 |

**RED-CNN + my loss minus RED-CNN + MSE** (positive = RED-CNN + my loss better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.4795 | [+0.369, +0.61] (significant) | +2.9% | 1/1 |
| 62500* | +0.3114 | [+0.201, +0.446] (significant) | +1.6% | 1/1 |
| 31250 | -0.1324 | [-0.253, +0.0119] | -0.6% | 0/1 |
| 15625* | -1.155 | [-1.3, -0.982] (significant) | -3.8% | 0/1 |

**DnCNN + MSE minus RED-CNN + MSE** (positive = DnCNN + MSE better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -0.0792 | [-0.311, +0.129] | -0.5% | 0/1 |
| 62500* | -0.4313 | [-0.596, -0.283] (significant) | -2.3% | 0/1 |
| 31250 | -0.6525 | [-0.763, -0.538] (significant) | -2.8% | 0/1 |
| 15625* | -0.3183 | [-0.464, -0.154] (significant) | -1.0% | 0/1 |

**DnCNN + my loss minus RED-CNN + MSE** (positive = DnCNN + my loss better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.6366 | [+0.408, +0.85] (significant) | +3.8% | 1/1 |
| 62500* | +0.2005 | [-0.00309, +0.396] | +1.1% | 0/1 |
| 31250 | -0.192 | [-0.375, -0.00525] (significant) | -0.8% | 0/1 |
| 15625* | -0.2742 | [-0.456, -0.0734] (significant) | -0.9% | 0/1 |

## Edge RMSE (HU)

| Method (seeds) | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 20.04 | 28.38 | 40.24 | 57.25 |
| RED-CNN + MSE (1) | 20.01 +- 0 | 24.25 +- 0 | 31.15 +- 0 | 42.15 +- 0 |
| RED-CNN + my loss (1) | 18.69 +- 0 | 23.26 +- 0 | 30.58 +- 0 | 42.21 +- 0 |
| DnCNN + MSE (3) | 21.42 +- 1.1 | 25.93 +- 0.98 | 33.13 +- 0.91 | 44.47 +- 0.97 |
| DnCNN + my loss (3) | 19.2 +- 0.51 | 23.73 +- 0.59 | 30.91 +- 0.78 | 42.2 +- 1.1 |

**RED-CNN + my loss minus RED-CNN + MSE** (positive = RED-CNN + my loss better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +1.319 | [+1.11, +1.6] (significant) | +6.6% | 1/1 |
| 62500* | +0.995 | [+0.785, +1.28] (significant) | +4.1% | 1/1 |
| 31250 | +0.5696 | [+0.371, +0.816] (significant) | +1.8% | 1/1 |
| 15625* | -0.06125 | [-0.294, +0.172] | -0.1% | 0/1 |

**DnCNN + MSE minus RED-CNN + MSE** (positive = DnCNN + MSE better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | -1.413 | [-1.83, -0.919] (significant) | -7.1% | 0/1 |
| 62500* | -1.677 | [-2, -1.29] (significant) | -6.9% | 0/1 |
| 31250 | -1.984 | [-2.23, -1.69] (significant) | -6.4% | 0/1 |
| 15625* | -2.323 | [-2.61, -1.99] (significant) | -5.5% | 0/1 |

**DnCNN + my loss minus RED-CNN + MSE** (positive = DnCNN + my loss better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.8019 | [+0.381, +1.33] (significant) | +4.0% | 1/1 |
| 62500* | +0.5234 | [+0.185, +0.972] (significant) | +2.2% | 0/1 |
| 31250 | +0.2439 | [+0.0162, +0.574] (significant) | +0.8% | 0/1 |
| 15625* | -0.05392 | [-0.22, +0.188] | -0.1% | 0/1 |

## Flat RMSE (HU)

| Method (seeds) | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 21.11 | 29.89 | 42.39 | 60.25 |
| RED-CNN + MSE (1) | 14.09 +- 0 | 15.89 +- 0 | 19.1 +- 0 | 25.4 +- 0 |
| RED-CNN + my loss (1) | 14 +- 0 | 15.94 +- 0 | 19.61 +- 0 | 27.04 +- 0 |
| DnCNN + MSE (3) | 13.76 +- 0.25 | 15.87 +- 0.18 | 19.25 +- 0.2 | 25.06 +- 0.36 |
| DnCNN + my loss (3) | 13.68 +- 0.096 | 15.92 +- 0.074 | 19.51 +- 0.039 | 25.83 +- 0.39 |

**RED-CNN + my loss minus RED-CNN + MSE** (positive = RED-CNN + my loss better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.0917 | [+0.0469, +0.136] (significant) | +0.7% | 1/1 |
| 62500* | -0.05464 | [-0.126, +0.0208] | -0.3% | 0/1 |
| 31250 | -0.5028 | [-0.628, -0.385] (significant) | -2.6% | 0/1 |
| 15625* | -1.635 | [-1.77, -1.5] (significant) | -6.4% | 0/1 |

**DnCNN + MSE minus RED-CNN + MSE** (positive = DnCNN + MSE better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.332 | [+0.142, +0.543] (significant) | +2.4% | 1/1 |
| 62500* | +0.02093 | [-0.116, +0.169] | +0.1% | 0/1 |
| 31250 | -0.1452 | [-0.239, -0.0429] (significant) | -0.8% | 0/1 |
| 15625* | +0.339 | [+0.227, +0.465] (significant) | +1.3% | 1/1 |

**DnCNN + my loss minus RED-CNN + MSE** (positive = DnCNN + my loss better; 95% CI by bootstrap over patients)

| Dose | difference | 95% CI | relative | seed pairs won |
|---|---|---|---|---|
| 125000 | +0.4086 | [+0.162, +0.681] (significant) | +2.9% | 1/1 |
| 62500* | -0.02741 | [-0.269, +0.227] | -0.2% | 0/1 |
| 31250 | -0.4125 | [-0.664, -0.16] (significant) | -2.2% | 0/1 |
| 15625* | -0.4291 | [-0.712, -0.146] (significant) | -1.7% | 0/1 |

