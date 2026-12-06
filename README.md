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

The test set is 687 slices from 10 patients who were never used in training. I trained each method with 3 random seeds and computed 95% confidence intervals with a bootstrap over patients. Doses marked * were never seen in training.

**Edge error (HU, lower is better)**

| Dose | Noisy | MSE | Ours | Gain |
|---|---|---|---|---|
| 125k | 20.0 | 21.4 | 19.2 | 10.3% |
| 62.5k* | 28.4 | 25.9 | 23.7 | 8.5% |
| 31.25k | 40.2 | 33.1 | 30.9 | 6.7% |
| 15.6k* | 57.3 | 44.5 | 42.2 | 5.1% |

- The edge gain is significant at every dose, and ours wins 3/3 seed pairs.
- PSNR is also better at every dose, by +0.45, +0.33, +0.21 and +0.07 dB.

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

**Limitations**
- The gains are modest (5–10% on edges).
- At the lowest dose, flat regions keep a little more noise (25.8 vs 25.1 HU).
- The noise is simulated: a parallel-beam geometry, Poisson noise only, no electronic noise and no beam hardening.

The full report is in `outputs/final_report.md`, and the detailed tables are in `outputs/seeds_report.md` and `outputs/nodule_report.md`.

## Repository layout

```
src/ldct/      physics.py (simulator), data.py, dataset.py, model.py, losses.py, metrics.py
scripts/       simulation, training, evaluation, seed and nodule tests
tests/         sanity checks for the physics and the losses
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
