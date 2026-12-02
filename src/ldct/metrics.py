"""Image quality numbers: PSNR, SSIM and noise-like error in HU.

PSNR and SSIM use data_range = max - min of the clean image, the convention of
the LoDoPaB-CT benchmark (Leuschner et al. 2021). RMSE is also reported in
Hounsfield units inside the body, which is easier to relate to CT practice, and
split into EDGE pixels and FLAT pixels: an over-smoothing loss shows up as a low
flat error but a high edge error.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter
from skimage.metrics import peak_signal_noise_ratio, structural_similarity

from . import physics as P

HU_PER_UNIT = P.MU_MAX / 20.0 * 1000.0   # ~4068 HU per 1.0 of normalised value (water = 20/m)


def _rmse_hu(pred, clean, mask) -> float:
    return float(np.sqrt(np.mean((pred[mask] - clean[mask]) ** 2)) * HU_PER_UNIT) if mask.any() else float("nan")


def edge_flat_masks(clean: np.ndarray, body_thresh: float = 0.15, edge_frac: float = 0.10):
    """Split the body into EDGE pixels (the 10% with the steepest clean-image gradient:
    organ borders, vessels, bone edges) and FLAT pixels (the 50% with the gentlest)."""
    g = np.hypot(*np.gradient(gaussian_filter(clean, 1.0)))
    body = clean > body_thresh
    if not body.any():
        return body, body
    gb = g[body]
    edge = body & (g >= np.quantile(gb, 1 - edge_frac))
    flat = body & (g <= np.quantile(gb, 0.5))
    return edge, flat


def image_metrics(pred: np.ndarray, clean: np.ndarray, body_thresh: float = 0.15) -> dict:
    pred = pred.astype(np.float64)
    clean = clean.astype(np.float64)
    rng = float(clean.max() - clean.min())
    body = clean > body_thresh
    edge, flat = edge_flat_masks(clean, body_thresh)
    return {
        "psnr": float(peak_signal_noise_ratio(clean, pred, data_range=rng)),
        "ssim": float(structural_similarity(clean, pred, data_range=rng)),
        "rmse_hu": _rmse_hu(pred, clean, body),
        "rmse_edge_hu": _rmse_hu(pred, clean, edge),   # error on edges / fine structures
        "rmse_flat_hu": _rmse_hu(pred, clean, flat),   # error in smooth tissue (leftover noise)
    }
