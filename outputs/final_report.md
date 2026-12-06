# Physics-informed low-dose CT denoising: my results (6 Dec 2026)

## 1. What I built
- **Data:** LoDoPaB-CT chest CT (LIDC-IDRI). Low-dose scans are simulated with real X-ray physics: Radon projection, Beer-Lambert attenuation, Poisson photon noise, and FBP reconstruction.
- **Doses:** 125k, 62.5k*, 31k and 15.6k* photons. A * means the dose was never seen in training.
- **Network:** DnCNN (10 layers, 168k weights). It predicts the noise and subtracts it.
- **My loss:** MSE plus a Perona-Malik (anisotropic diffusion) PDE residual plus an edge-fidelity term.
  - The PDE's edge threshold κ comes from a per-pixel physics noise map: κ = 2σ(x).
  - It smooths flat noisy regions and stops at real anatomical edges.
- **Baseline:** the same network trained with plain MSE.

## 2. How I tested it
- I used all 687 test slices from 10 test patients that the models never saw.
- I trained every method with 3 random seeds and averaged the results.
- I computed 95% confidence intervals with a bootstrap over patients.

## 3. Main result: edges are sharper (Edge RMSE, HU, lower is better)
| Dose | Noisy | MSE | Ours | Gain | Seeds won |
|---|---|---|---|---|---|
| 125k | 20.0 | 21.4 | 19.2 | 10.3% (sig.) | 3/3 |
| 62.5k* | 28.4 | 25.9 | 23.7 | 8.5% (sig.) | 3/3 |
| 31k | 40.2 | 33.1 | 30.9 | 6.7% (sig.) | 3/3 |
| 15.6k* | 57.3 | 44.5 | 42.2 | 5.1% (sig.) | 3/3 |

## 4. Overall image quality
| Dose | PSNR MSE | PSNR Ours | Diff (dB) | RMSE MSE (HU) | RMSE Ours (HU) |
|---|---|---|---|---|---|
| 125k | 44.50 | 44.95 | +0.45 (sig.) | 16.8 | 16.1 (sig.) |
| 62.5k* | 43.10 | 43.43 | +0.33 (sig.) | 19.4 | 18.8 (sig.) |
| 31k | 41.23 | 41.44 | +0.21 (sig.) | 23.7 | 23.2 (sig.) |
| 15.6k* | 38.85 | 38.92 | +0.07 (sig.) | 30.7 | 30.7 (tie) |

- **Stability:** my loss is more stable across seeds. PSNR varies by ±0.1 dB for ours versus up to ±0.2 dB for MSE.

## 5. Nodule test: are small nodules kept?
- **Setup:** I inserted 151 synthetic lung nodules (3/5/8 mm; +100/+250/+500 HU) in 120 test slices, re-scanned at all doses.

| Dose | Contrast recovery, MSE | Contrast recovery, Ours | CNR, MSE | CNR, Ours |
|---|---|---|---|---|
| 125k | 0.977 | 0.997 (sig.) | 8.22 | 8.19 (tie) |
| 62.5k* | 0.970 | 0.989 (sig.) | 7.73 | 7.73 (tie) |
| 31k | 0.975 | 0.994 (sig.) | 6.86 | 6.86 (tie) |
| 15.6k* | 0.983 | 1.00 (sig.) | 6.06 | 6.06 (tie) |

- MSE dims nodules by 2–3%; my loss keeps essentially their full contrast.
- At the lowest dose, the 3 mm nodules are kept at 1.01 with ours versus 0.98 with MSE, and the +100 HU nodules at 1.02 versus 0.99.
- **Ablation:** the PDE term alone (no edge term) dims nodules most (0.96–0.97). So the edge term is what protects the nodules.

## 6. Limitations
- **Gains are modest (5–10%).** I only changed the loss, not the network, so I didn't expect huge gains.
- **Flat-region noise at low dose:** slightly higher for ours, 25.8 vs 25.1 HU at 15.6k. I see this as the price of keeping edges.
- **SSIM:** slightly lower at 15.6k (−0.002).
- **Nodule pixel error at 15.6k:** slightly worse for ours, 32.0 vs 31.5 HU. It is better at 125k: 13.0 vs 13.6 HU.
- **Edge error at the highest dose:** both denoisers are near the noisy input's level (both ~20 HU). Ours is closer.
- **Simulated noise only:** so far all of my noise is simulated. I still need to test on real low-dose scans.
- **Comparison partner:** I only compared against MSE on the same network, not against other published methods.

## 7. Novelty
- In the literature I found learnable PM in the architecture (PMA-Net), edge losses (EDCNN, SGLoss) and noise maps as input (ENCORE).
- I did not find any work that puts a PM diffusion residual in the loss with κ calibrated from a physics-derived per-pixel noise map. The novelty is small but real.
- **Ideas I tried from the Perona-Malik paper:** the exponential diffusivity and the histogram-based K. Neither was better, and the histogram-based K was worse on edges, so I kept my version.

## 8. Next steps
- Next I want to validate on real low-dose scans (real scanner noise), compare with published denoisers, and explore lesion-aware training.
