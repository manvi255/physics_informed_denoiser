# Physics-informed denoiser for low-dose CT

Low-dose CT lowers the radiation dose, but the images get grainy. Standard AI denoisers trained with MSE remove the grain but also blur small edges, and in CT those edges can be tiny nodules or vessels.

In this project I keep a small, standard network (DnCNN) and change only the **loss**. I add a physics term based on **Perona-Malik anisotropic diffusion**. Its edge threshold is set at every pixel from the **Poisson photon noise**, κ(x) = 2σ(x), so the loss smooths jumps that are smaller than the noise and keeps real anatomical edges. An extra edge-fidelity term protects strong edges.

## How it works

1. **Physics simulator:** clean chest CT (LoDoPaB-CT / LIDC-IDRI) → Radon projection → Beer-Lambert attenuation → Poisson photon counts → FBP reconstruction.
   - The simulator uses 4 doses: 125k, 62.5k, 31.25k and 15.6k photons. The network only trains on 125k and 31.25k; the other two test doses it has never seen.
2. **Noise map:** σ(x) is estimated from two independent noisy copies of the same scan.
3. **Network:** DnCNN, 10 layers, 168k weights, residual (predicts the noise). It trains on 64×64 patches on a CPU.
4. **Loss:** MSE + λ · (Perona-Malik PDE residual with κ(x) = 2σ(x)) + λ₂ · (edge fidelity).

## Results

The test set is 687 slices from 10 patients who were never used in training. I trained each method with 3 random seeds and computed 95% confidence intervals with a bootstrap over patients. Doses marked * were never seen in training. The loss and its weights were chosen on the 10 validation patients (`outputs/val_selection.md`); the test patients were used once, for the final numbers.

**Edge error (HU, lower is better)**

| Dose | Noisy | MSE | Ours | Gain |
|---|---|---|---|---|
| 125k | 20.0 | 21.4 | 19.2 | 10.3% |
| 62.5k* | 28.4 | 25.9 | 23.7 | 8.5% |
| 31.25k | 40.2 | 33.1 | 30.9 | 6.7% |
| 15.6k* | 57.3 | 44.5 | 42.2 | 5.1% |

- The edge gain is significant at every dose, and ours wins 3/3 seed pairs.
- PSNR is also better at every dose, by +0.45, +0.33, +0.21 and +0.07 dB.
- MSE blurs edges: at the highest dose its edge error (21.4 HU) is higher than that of the noisy input (20.0 HU). My loss is the only one of the two that ends up below the input (19.2 HU).

**Synthetic nodule test:** I inserted 151 nodules (3/5/8 mm, +100 to +500 HU) into lung regions.

| Dose | Contrast kept, MSE | Contrast kept, ours |
|---|---|---|
| 125k | 0.977 | 0.997 |
| 62.5k* | 0.970 | 0.989 |
| 31.25k | 0.975 | 0.994 |
| 15.6k* | 0.983 | 1.00 |

- MSE dims nodules by 2–3%; my loss keeps their contrast. This is significant at every dose.
- CNR is the same for both methods.
- In the ablation, the PDE term alone dims nodules the most, which shows the edge term is what protects them.

**Ablation (8-epoch screening, 1 seed).** Each cell is PSNR (dB) / edge RMSE (HU) / flat RMSE (HU).

| Loss | 125k | 15.6k* |
|---|---|---|
| MSE | 41.27 / 38.0 / 16.9 | 35.43 / 62.4 / 36.5 |
| PDE only | 41.57 / 36.6 / 16.2 | 35.81 / 60.4 / 32.7 |
| Edge only | 42.43 / 27.8 / 17.2 | 35.37 / 56.4 / 39.8 |
| PDE + edge | 42.41 / 27.7 / 16.7 | 35.79 / 55.6 / 35.2 |

- The edge term gives most of the edge gain but leaves extra noise in flat tissue at low dose.
- The PDE term removes that noise, so the combination is best or tied at every dose.
- κ(x) = 2σ(x) is slightly better than a fixed threshold for both terms.

**Second network: RED-CNN** (Chen et al. 2017, 48 channels, 1 seed), same data and test set.

| Dose | Edge RMSE, MSE | Edge RMSE, mine | Nodule contrast, MSE | Nodule contrast, mine |
|---|---|---|---|---|
| 125k | 20.0 | 18.7 | 0.988 | 1.00 |
| 62.5k* | 24.3 | 23.3 | 0.982 | 0.993 |
| 31.25k | 31.2 | 30.6 | 0.988 | 0.997 |
| 15.6k* | 42.2 | 42.2 | 0.996 | 1.01 |

- Edges are significantly sharper at the three higher doses; nodule contrast is significantly better at every dose.
- At the lowest dose, flat regions keep more noise (27.0 vs 25.4 HU) and PSNR is 0.2 dB lower.

**Real scans: Mayo LDCT-and-Projection-data (TCIA).** 6 test patients, 360 real low-dose / full-dose slice pairs The scans are not included; `scripts/download_mayo.sh` fetches them from TCIA using the series list in `mayo/series_list.txt`.

| Model | PSNR (dB) | Edge RMSE (HU) |
|---|---|---|
| Low-dose input | 25.3 | 186 |
| MSE, simulation only | 27.6 | 168 |
| Mine, simulation only | 27.6 | 163 |
| PDE only, simulation only | 28.4 | 163 |
| MSE, fine-tuned on 6 other real patients | 33.0 | 110 |
| Mine, fine-tuned on 6 other real patients | 32.9 | 113 |

- Trained on simulation only, my loss keeps edges significantly better than MSE on real scans.
- Fine-tuning on real scans gives about +5 dB for every model.
- After fine-tuning, MSE is slightly ahead on RMSE-based scores. The full-dose reference has about 59 HU of its own noise, so these scores reward outputs that keep that noise. Measured without the reference noise (60 slices), my fine-tuned model leaves less noise in flat tissue (25–27 vs 30 HU) with equally sharp edges (`outputs/mayo_noise_check.md`).
- Trained on simulation only, PDE only scores the highest PSNR because it smooths more: it leaves 131 HU of noise in flat tissue against 152 HU for PDE + edge, with slightly softer edges (`outputs/mayo_noise_check_simonly.md`). The edge term was trained under weaker simulated noise and keeps some noise-like detail on real scans; fine-tuning removes this gap.

**Limitations**
- The gains are modest: 5–10% on edges and 0.07–0.45 dB in PSNR.
- The baselines so far are MSE, weighted MSE and total variation; L1, SSIM + L1 and gradient-loss baselines are in progress.
- At the lowest dose, flat regions keep a little more noise than with MSE.
- Training noise is simulated: parallel-beam geometry, Poisson noise only, no electronic noise and no beam hardening.
- The ablation and RED-CNN results use one seed; the reference-free Mayo check has no confidence intervals yet.

The full report is in `outputs/final_report.md`; detailed tables are in `outputs/seeds_report.md`, `outputs/nodule_report.md`, `outputs/ablation_report.md`, `outputs/redcnn_report.md` and `outputs/nodule_report_redcnn.md`.

## Repository layout

```
src/ldct/      physics.py (simulator), data.py, dataset.py, model.py, losses.py, metrics.py
scripts/       simulation, training, evaluation, seed and nodule tests
tests/         sanity checks for the physics and the losses
mayo/          TCIA series list for the real-scan test
outputs/       logs, reports, figures
docs/          explainer
```

## Reproduce

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

1. Put `ground_truth_test.zip` and the test patient-id CSV from https://zenodo.org/records/3384092 into `data\` (don't unzip).
2. Run:

```
python scripts\make_split.py --data-dir data
python scripts\simulate_dataset.py --data-dir data --n-train 200 --n-val 40 --n-test 60
python scripts\train.py --name mse_baseline
python scripts\train.py --name pm_edge --loss pm_edge --lam 0.2 --lam2 3 --c 2
python scripts\simulate_test_all.py
python scripts\eval_test_all.py runs\mse_baseline runs\pm_edge
python scripts\nodule_test.py --base "MSE=runs\mse_baseline" --comp "Ours=runs\pm_edge"
```

Training saves its full state every epoch, so if it stops, run the same command again and it resumes.

Real-scan test (needs `pydicom`):

```
bash scripts/download_mayo.sh
python scripts\extract_mayo.py
python scripts\simulate_low_doses.py
python scripts\finetune_mayo.py --init runs\pm_edge --name ft_pm_edge
python scripts\mayo_eval.py --base "MSE=runs\mse_baseline" --comp "Ours=runs\pm_edge"
python scripts\mayo_noise_check.py runs\ft_pm_edge
```

Tests run automatically on every push (`.github/workflows/tests.yml`). Licensed under MIT.
