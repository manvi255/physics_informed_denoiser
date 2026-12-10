# Nodule test: are small faint nodules kept?

151 synthetic lung nodules (3/5/8 mm; +100/+250/+500 HU) in 120 slices from 10 unseen test patients, re-scanned at 4 doses (* = dose never seen in training). Methods with several seeds are averaged over seeds.

CR = contrast recovery (1.0 = full nodule contrast kept). CNR = contrast-to-noise ratio (visibility; higher is better). Nodule RMSE in HU (lower is better).

## Contrast recovery by dose

| Method | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 0.997 | 0.986 | 0.99 | 1.01 |
| RED-CNN + MSE | 0.988 | 0.982 | 0.988 | 0.996 |
| RED-CNN + my loss | 1 | 0.993 | 0.997 | 1.01 |

**RED-CNN + my loss minus RED-CNN + MSE** (positive = RED-CNN + my loss better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | +0.0118 | [+0.00754, +0.0171] (significant) |
| 62500* | +0.0114 | [+0.00742, +0.016] (significant) |
| 31250 | +0.00939 | [+0.00483, +0.0155] (significant) |
| 15625* | +0.00974 | [+0.00692, +0.0136] (significant) |

## CNR by dose

| Method | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 6.4 | 5.83 | 5.07 | 4.32 |
| RED-CNN + MSE | 8.45 | 7.91 | 7.02 | 6.15 |
| RED-CNN + my loss | 8.42 | 7.88 | 6.98 | 6.11 |

**RED-CNN + my loss minus RED-CNN + MSE** (positive = RED-CNN + my loss better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | -0.0393 | [-0.11, +0.0488] |
| 62500* | -0.0377 | [-0.1, +0.0695] |
| 31250 | -0.0368 | [-0.0873, +0.0437] |
| 15625* | -0.0366 | [-0.0601, -0.000288] (significant) |

## Nodule RMSE (HU) by dose

| Method | 125000 | 62500* | 31250 | 15625* |
|---|---|---|---|---|
| Noisy input | 14.9 | 20.9 | 29.3 | 42.8 |
| RED-CNN + MSE | 13.6 | 17.1 | 22.1 | 31.6 |
| RED-CNN + my loss | 13 | 16.7 | 21.9 | 31.5 |

**RED-CNN + my loss minus RED-CNN + MSE** (positive = RED-CNN + my loss better; 95% CI over patients)

| Dose | difference | 95% CI |
|---|---|---|
| 125000 | +0.633 | [+0.519, +0.781] (significant) |
| 62500* | +0.365 | [+0.187, +0.66] (significant) |
| 31250 | +0.27 | [+0.14, +0.452] (significant) |
| 15625* | +0.158 | [+0.0162, +0.298] (significant) |

## Contrast recovery at the lowest dose (15625*) by nodule size and contrast

| Method | 3 mm | 5 mm | 8 mm | +100 HU | +250 HU | +500 HU |
|---|---|---|---|---|---|---|
| Noisy input | 1.06 | 0.974 | 0.996 | 1.07 | 0.966 | 1.02 |
| RED-CNN + MSE | 1.01 | 0.985 | 0.992 | 0.999 | 0.958 | 1.03 |
| RED-CNN + my loss | 1.02 | 0.989 | 1 | 1.02 | 0.973 | 1.02 |
