# Project Plan: Physics-Informed Edge-Preserving Loss for Low-Dose CT Denoising

## Problem Statement

Reducing the X-ray tube current lowers patient dose but increases quantum (Poisson) noise in the reconstructed image. Deep denoisers trained with pixel-wise MSE suppress this noise effectively but tend to over-smooth fine anatomical structures such as small pulmonary nodules, vessel walls and tissue boundaries, which are diagnostically critical.

## Objective

Develop a training loss for CT denoising networks that embeds the physics of the acquisition: a Perona–Malik anisotropic diffusion term whose edge threshold is calibrated per pixel from the Poisson noise level. The aim is aggressive smoothing in homogeneous regions and preservation of edges whose contrast exceeds the local noise, without increasing inference cost.

## Methodology

**Data.** LoDoPaB-CT ground truth (LIDC-IDRI thoracic CT, 362 × 362), split at patient level into training, validation and test sets.

**Low-dose simulation.**
- Parallel-beam Radon transform (360 views), Beer–Lambert attenuation, Poisson photon counting and FBP reconstruction (Hann filter).
- Incident photon counts I₀ ∈ {125k, 62.5k, 31.25k, 15.6k}. Only 125k and 31.25k are used for training; 62.5k and 15.6k are held out to test generalisation to unseen doses.

**Noise map.** The per-pixel noise standard deviation σ(x) is estimated from two independent noisy realisations of each scan.

**Network.** A residual DnCNN (10 layers, ~168k parameters) trained on 64 × 64 patches.

**Loss.**

L = MSE(ŷ, y) + λ · R_PM(ŷ; κ(x)) + λ₂ · L_edge(ŷ, y), with κ(x) = c · σ(x)

- R_PM is the residual of the Perona–Malik diffusion equation.
- L_edge is a fidelity term restricted to high-gradient regions.

## Experiments

1. **Loss screening:** MSE, noise-weighted MSE, TV, Perona–Malik with fixed κ, Perona–Malik with noise-calibrated κ, and edge-fidelity variants. Short runs first, then full training of the best candidates.
2. **Variants from the original Perona–Malik formulation:** exponential diffusivity, and the gradient-histogram estimate of K.
3. **Statistical validation:** the full test set, three random seeds per method, and patient-level bootstrap confidence intervals.
4. **Lesion preservation:** synthetic nodules (3/5/8 mm, +100 to +500 HU) inserted in lung parenchyma; contrast recovery, CNR and lesion RMSE are measured.
5. **Dose generalisation:** evaluation at the two held-out doses.

## Evaluation Metrics

- PSNR and SSIM, following the LoDoPaB-CT convention.
- RMSE in Hounsfield units within the body, reported separately for edge pixels and flat regions.
- Nodule contrast recovery and CNR.

## Risks and Mitigation

| Risk | Mitigation |
|---|---|
| Marginal improvement over MSE | Multi-seed evaluation with confidence intervals; ablation of each loss term |
| Limited compute (CPU only) | Compact network, patch-based training, checkpointing every epoch |
| Instability of the Perona–Malik term | Gaussian pre-smoothing of the gradient before computing the diffusivity |
| Gap between simulated and real scanner noise | Validation on real low-dose acquisitions as future work |

## Deliverables

- Open-source implementation of the simulator, loss functions and evaluation pipeline
- Quantitative comparison with confidence intervals, and a lesion-preservation study
- Written report of methods and results
