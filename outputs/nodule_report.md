# Nodule test: are small faint nodules kept?

151 synthetic lung nodules (3/5/8 mm; +100/+250/+500 HU) in 120 slices from 10 unseen test patients, re-scanned at 4 doses (* = dose never seen in training). Methods with several seeds are averaged over seeds.

CR = contrast recovery (1.0 = full nodule contrast kept). CNR = contrast-to-noise ratio (visibility; higher is better). Nodule RMSE in HU (lower is better).

## Contrast recovery by dose

| Method | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 0.997 | 0.986 | 0.99 | 1.01 |
| MSE | 0.977 | 0.97 | 0.975 | 0.983 |
| Ours (PM + 3x edge) | 0.997 | 0.989 | 0.994 | 1 |
| Ours (PM + 1x edge) | 0.988 | 0.982 | 0.987 | 0.996 |
| PDE only | 0.965 | 0.959 | 0.966 | 0.973 |

**Ours (PM + 3x edge) minus MSE** (positive = Ours (PM + 3x edge) better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | +0.0197 | [+0.0168, +0.0233] (significant) |
| 62500* | +0.0186 | [+0.0152, +0.0221] (significant) |
| 31250 | +0.0194 | [+0.016, +0.0233] (significant) |
| 15625* | +0.0192 | [+0.0151, +0.0243] (significant) |

**Ours (PM + 1x edge) minus MSE** (positive = Ours (PM + 1x edge) better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | +0.0115 | [+0.00917, +0.0147] (significant) |
| 62500* | +0.0115 | [+0.00871, +0.0152] (significant) |
| 31250 | +0.0125 | [+0.00881, +0.0168] (significant) |
| 15625* | +0.0129 | [+0.00966, +0.0176] (significant) |

**PDE only minus MSE** (positive = PDE only better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | -0.0123 | [-0.0151, -0.0101] (significant) |
| 62500* | -0.0111 | [-0.0133, -0.00941] (significant) |
| 31250 | -0.00834 | [-0.0118, -0.00462] (significant) |
| 15625* | -0.0103 | [-0.015, -0.00545] (significant) |

## CNR by dose

| Method | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 6.4 | 5.83 | 5.07 | 4.32 |
| MSE | 8.22 | 7.73 | 6.86 | 6.06 |
| Ours (PM + 3x edge) | 8.19 | 7.73 | 6.86 | 6.06 |
| Ours (PM + 1x edge) | 8.19 | 7.72 | 6.88 | 6.11 |
| PDE only | 8.35 | 7.93 | 7.05 | 6.36 |

**Ours (PM + 3x edge) minus MSE** (positive = Ours (PM + 3x edge) better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | -0.0276 | [-0.0572, +0.0123] |
| 62500* | -0.00968 | [-0.0505, +0.0463] |
| 31250 | -0.0024 | [-0.0292, +0.0338] |
| 15625* | +0.000136 | [-0.0267, +0.0491] |

**Ours (PM + 1x edge) minus MSE** (positive = Ours (PM + 1x edge) better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | -0.0257 | [-0.0909, +0.014] |
| 62500* | -0.0142 | [-0.0846, +0.0258] |
| 31250 | +0.026 | [+0.000269, +0.049] (significant) |
| 15625* | +0.0494 | [+0.0278, +0.0783] (significant) |

**PDE only minus MSE** (positive = PDE only better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | +0.129 | [+0.0623, +0.26] (significant) |
| 62500* | +0.193 | [+0.0874, +0.378] (significant) |
| 31250 | +0.195 | [+0.115, +0.33] (significant) |
| 15625* | +0.298 | [+0.152, +0.611] (significant) |

## Nodule RMSE (HU) by dose

| Method | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 14.9 | 20.9 | 29.3 | 42.8 |
| MSE | 13.6 | 17 | 22.2 | 31.5 |
| Ours (PM + 3x edge) | 13 | 16.8 | 22.2 | 32 |
| Ours (PM + 1x edge) | 13.2 | 16.7 | 21.8 | 31.1 |
| PDE only | 14.3 | 17.1 | 21.5 | 29.9 |

**Ours (PM + 3x edge) minus MSE** (positive = Ours (PM + 3x edge) better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | +0.609 | [+0.497, +0.719] (significant) |
| 62500* | +0.228 | [-0.000101, +0.408] |
| 31250 | +0.0149 | [-0.124, +0.151] |
| 15625* | -0.504 | [-0.79, -0.327] (significant) |

**Ours (PM + 1x edge) minus MSE** (positive = Ours (PM + 1x edge) better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | +0.433 | [+0.285, +0.608] (significant) |
| 62500* | +0.392 | [+0.253, +0.529] (significant) |
| 31250 | +0.409 | [+0.342, +0.512] (significant) |
| 15625* | +0.372 | [+0.12, +0.563] (significant) |

**PDE only minus MSE** (positive = PDE only better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | -0.656 | [-0.982, -0.346] (significant) |
| 62500* | -0.0717 | [-0.3, +0.184] |
| 31250 | +0.661 | [+0.39, +0.894] (significant) |
| 15625* | +1.62 | [+1.25, +1.94] (significant) |

## Contrast recovery at the lowest dose (15625*) by nodule size and contrast

| Method | 3 mm | 5 mm | 8 mm | +100 HU | +250 HU | +500 HU |
|---|---|---|---|---|---|---|
| Noisy input | 1.06 | 0.974 | 0.996 | 1.07 | 0.966 | 1.02 |
| MSE | 0.984 | 0.971 | 0.995 | 0.993 | 0.944 | 1.01 |
| Ours (PM + 3x edge) | 1.01 | 0.985 | 1.01 | 1.02 | 0.963 | 1.02 |
| Ours (PM + 1x edge) | 1 | 0.983 | 0.999 | 1.02 | 0.957 | 1.02 |
| PDE only | 0.958 | 0.969 | 0.998 | 0.979 | 0.937 | 1 |
