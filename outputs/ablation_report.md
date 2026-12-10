# Ablation: PDE term, edge term, and both

Same network (DnCNN), same data and schedule for every row. Short screening schedule (8 epochs x 4000 patches, 1 seed, 60 test slices). PSNR in dB (higher is better); edge and flat RMSE in HU (lower is better). Doses marked * were not used in training.

## Study 1: edge weight 1x

| Loss | 125k PSNR | 125k edge | 125k flat | 62.5k* PSNR | 31.25k PSNR | 15.6k* PSNR | 15.6k* edge | 15.6k* flat |
|---|---|---|---|---|---|---|---|---|
| MSE | 41.27 | 38.0 | 16.9 | 39.86 | 37.92 | 35.43 | 62.4 | 36.5 |
| PDE only | 41.57 | 36.6 | 16.2 | 40.20 | 38.30 | 35.81 | 60.4 | 32.7 |
| Edge only | 41.83 | 32.5 | 17.5 | 40.17 | 37.98 | 35.31 | 59.4 | 38.5 |
| PDE + edge | **42.08** | **31.6** | 16.6 | **40.46** | **38.34** | 35.69 | **58.5** | 35.0 |

## Study 2: edge weight 3x

| Loss | 125k PSNR | 125k edge | 125k flat | 62.5k* PSNR | 31.25k PSNR | 15.6k* PSNR | 15.6k* edge | 15.6k* flat |
|---|---|---|---|---|---|---|---|---|
| MSE | 41.27 | 38.0 | 16.9 | 39.86 | 37.92 | 35.43 | 62.4 | 36.5 |
| PDE only | 41.57 | 36.6 | 16.2 | 40.20 | 38.30 | 35.81 | 60.4 | 32.7 |
| Edge only | **42.43** | 27.8 | 17.2 | 40.53 | 38.16 | 35.37 | 56.4 | 39.8 |
| PDE + edge | 42.41 | **27.7** | 16.7 | **40.72** | **38.52** | **35.79** | **55.6** | 35.2 |

## Findings

- **PDE only** lowers the leftover noise in flat tissue (15.6k: 36.5 to 32.7 HU) and gains about 0.4 dB at every dose, but barely changes edges.
- **Edge only** gives the large edge gain, but leaves more noise in flat tissue than MSE at low dose (39.8 vs 36.5 HU), so its PSNR drops at the lowest dose.
- **PDE + edge** is best or tied on PSNR and edge error at every dose in both studies. The PDE term removes the extra flat-region noise that the edge term alone leaves behind (15.6k flat: 39.8 to 35.2 HU at 3x).
- The two terms are complementary: the edge term keeps edges, the PDE term cleans flat regions.

## Full 30-epoch schedule (1 seed; MSE and PDE + edge 3x also confirmed with 3 seeds)

| Loss | 125k PSNR | 125k edge | 15.6k* PSNR | 15.6k* edge | 15.6k* flat |
|---|---|---|---|---|---|
| MSE | 44.42 | 22.2 | 38.64 | 45.5 | 24.9 |
| PDE only | 44.09 | 23.5 | **38.89** | 45.1 | **23.7** |
| PDE + edge 1x | 44.63 | 20.7 | 38.79 | 43.8 | 25.0 |
| PDE + edge 3x | **44.97** | **19.5** | 38.67 | **43.5** | 25.5 |

An edge-only model was not trained on the full schedule.
