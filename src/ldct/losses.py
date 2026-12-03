"""Training losses (the "teacher").

Every loss is built by get_loss(name, **settings) and called as
    terms = loss(pred, clean, noisy, sigma)
where sigma is the per-pixel noise std map of the input's dose. It returns a
dict: terms["total"] is what training minimises; the other entries ("mse",
"reg") are only logged.

Available losses
    mse        plain mean squared error to the clean target (Phase 3 baseline)
    wmse       noise-weighted MSE: errors count less where the input was noisier
               (in the spirit of Bera & Biswas 2021)
    tv         MSE + lam * total variation (Charbonnier-smoothed)
    pm_fixed   MSE + lam * Perona-Malik energy, one edge threshold kappa for all pixels
    pm_noise   MSE + lam * Perona-Malik energy, kappa(x) = c * sigma(x)   <- OURS
    pm_noise_res  same idea in "PDE residual" form: penalise div(g * grad u)^2
    edge       MSE + lam * edge fidelity on REAL edges (clean gradient > c * sigma(x))
    edge_fixed control: the same edge term with one fixed threshold c * sigma_ref
    pm_edge    OURS, full: MSE + lam * PM residual + lam2 * edge fidelity, both with
               kappa = c * sigma(x): smooth below the noise level, keep edges above it
    pm_edge_exp   pm_edge with Perona-Malik's exponential diffusivity g1 (paper's other choice)
    pm_edge_hist  control: pm_edge with the paper's automatic K (90th percentile of the
               gradient histogram, one K per patch) instead of the photon-noise map

Why the edge term (added after the first screening): MSE alone already blurs edges
(measured: denoised edges had a larger error than the noisy input). A smoothing
prior such as PM can at best stop smoothing at an edge; it cannot sharpen an edge
that MSE blurred. The edge term compares the output's gradient with the clean
gradient, but only where the clean edge is stronger than the local photon noise,
so the network is not asked to reproduce noise-sized wiggles.

Perona-Malik energy (energy form)
    E(u) = mean over pixels of  kappa^2 / 2 * log(1 + |grad u_s|^2 / kappa^2)
Its slope is |grad u_s| / (1 + |grad u_s|^2 / kappa^2): for small jumps
(|grad| << kappa) it acts like ordinary smoothing; for big jumps
(|grad| >> kappa) the pull fades away, so real edges are left alone. u_s is the
prediction lightly blurred first (Catte et al. 1992), which stops classic PM
from "staircasing". With kappa = c * sigma(x), "big" means big compared with the
local photon noise, which is the physics idea of this project.

pm_fixed uses kappa = c * sigma_ref, where sigma_ref is the median noise level of
the training data, so both PM losses have the same average threshold and differ
only in whether it follows the local noise.
"""
from __future__ import annotations

import math

import torch
import torch.nn.functional as F


# ---------- small image helpers ----------

def _gauss_kernel(s: float, device, dtype) -> torch.Tensor:
    r = max(1, math.ceil(2 * s))
    x = torch.arange(-r, r + 1, device=device, dtype=dtype)
    k = torch.exp(-x ** 2 / (2 * s * s))
    return k / k.sum()


def smooth(u: torch.Tensor, s: float) -> torch.Tensor:
    """Separable Gaussian blur of a (B,1,H,W) tensor; s=0 returns u unchanged."""
    if s <= 0:
        return u
    k = _gauss_kernel(s, u.device, u.dtype)
    r = (len(k) - 1) // 2
    u = F.conv2d(F.pad(u, (r, r, 0, 0), mode="reflect"), k.view(1, 1, 1, -1))
    return F.conv2d(F.pad(u, (0, 0, r, r), mode="reflect"), k.view(1, 1, -1, 1))


def grad(u: torch.Tensor):
    """Forward differences, same shape as u (zero on the last row/column)."""
    dx = F.pad(u[..., :, 1:] - u[..., :, :-1], (0, 1, 0, 0))
    dy = F.pad(u[..., 1:, :] - u[..., :-1, :], (0, 0, 0, 1))
    return dx, dy


def div(px: torch.Tensor, py: torch.Tensor) -> torch.Tensor:
    """Backward-difference divergence (the adjoint of grad, up to sign)."""
    dx = px - F.pad(px[..., :, :-1], (1, 0, 0, 0))
    dy = py - F.pad(py[..., :-1, :], (0, 0, 1, 0))
    return dx + dy


def pm_energy(u: torch.Tensor, kappa, s: float = 1.0) -> torch.Tensor:
    gx, gy = grad(smooth(u, s))
    g2 = gx ** 2 + gy ** 2
    k2 = kappa ** 2
    return torch.mean(0.5 * k2 * torch.log1p(g2 / k2))


def pm_diffusivity(g2: torch.Tensor, kappa, kind: str = "rational") -> torch.Tensor:
    """The two edge-stopping functions of Perona & Malik (1990), 1 = flat, 0 = edge:
    rational g2 = 1 / (1 + |grad|^2 / K^2)  (favours wide flat regions)
    exp      g1 = exp(-|grad|^2 / K^2)      (favours high-contrast edges, stops faster)"""
    if kind == "exp":
        return torch.exp(-g2 / kappa ** 2)
    return 1.0 / (1.0 + g2 / kappa ** 2)


def pm_residual(u: torch.Tensor, kappa, s: float = 1.0, kind: str = "rational") -> torch.Tensor:
    gsx, gsy = grad(smooth(u, s))
    g = pm_diffusivity(gsx ** 2 + gsy ** 2, kappa, kind)
    gx, gy = grad(u)
    return torch.mean(div(g * gx, g * gy) ** 2)


def tv(u: torch.Tensor, eps: float = 1e-3) -> torch.Tensor:
    gx, gy = grad(u)
    return torch.mean(torch.sqrt(gx ** 2 + gy ** 2 + eps ** 2) - eps)


# ---------- losses ----------

def _mse(pred, clean):
    return torch.mean((pred - clean) ** 2)


def make_mse(**_):
    def f(pred, clean, noisy, sigma):
        m = _mse(pred, clean)
        return {"total": m, "mse": m}
    return f


def make_wmse(sigma_ref: float, **_):
    def f(pred, clean, noisy, sigma):
        w = sigma_ref ** 2 / (sigma ** 2 + (0.1 * sigma_ref) ** 2)
        w = w / w.mean()                       # keep the overall scale equal to plain MSE
        m = torch.mean(w * (pred - clean) ** 2)
        return {"total": m, "mse": _mse(pred, clean).detach()}
    return f


def make_tv(lam: float, **_):
    def f(pred, clean, noisy, sigma):
        m, r = _mse(pred, clean), tv(pred)
        return {"total": m + lam * r, "mse": m, "reg": r}
    return f


def make_pm_fixed(lam: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    kappa = c * sigma_ref
    def f(pred, clean, noisy, sigma):
        m, r = _mse(pred, clean), pm_energy(pred, kappa, smooth_px)
        return {"total": m + lam * r, "mse": m, "reg": r}
    return f


def make_pm_noise(lam: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    floor = 0.05 * c * sigma_ref               # avoids kappa = 0 in air where the map is ~0
    def f(pred, clean, noisy, sigma):
        kappa = c * sigma + floor
        m, r = _mse(pred, clean), pm_energy(pred, kappa, smooth_px)
        return {"total": m + lam * r, "mse": m, "reg": r}
    return f


def make_pm_noise_res(lam: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    floor = 0.05 * c * sigma_ref
    def f(pred, clean, noisy, sigma):
        kappa = c * sigma + floor
        m, r = _mse(pred, clean), pm_residual(pred, kappa, smooth_px)
        return {"total": m + lam * r, "mse": m, "reg": r}
    return f


def edge_mask(clean: torch.Tensor, kappa, s: float = 1.0) -> torch.Tensor:
    """Soft map of REAL edges: 1 where the clean image's (lightly blurred) gradient is
    clearly above kappa = c * sigma(x), i.e. stronger than the local photon noise; 0 in flat
    tissue. It is a smooth step (sigmoid) so it has no hard cut-off."""
    gx, gy = grad(smooth(clean, s))
    gmag = torch.sqrt(gx ** 2 + gy ** 2 + 1e-12)
    return torch.sigmoid((gmag - kappa) / (0.25 * kappa))


def edge_fidelity(pred: torch.Tensor, clean: torch.Tensor, kappa, s: float = 1.0) -> torch.Tensor:
    """Penalise the difference between the output's and the clean image's gradients, only on
    real edges (edge_mask). A blurred edge has a weaker gradient than the clean one, so this
    term actively pushes blurred edges back towards their true sharpness. Averaged over all
    pixels (like MSE), so patches with more real edges get more edge supervision."""
    m = edge_mask(clean, kappa, s).detach()
    px, py = grad(pred)
    cx, cy = grad(clean)
    return torch.mean(m * ((px - cx) ** 2 + (py - cy) ** 2))


def make_edge(lam: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    """MSE + lam * noise-calibrated edge fidelity (edge term alone, to isolate its effect)."""
    floor = 0.05 * c * sigma_ref
    def f(pred, clean, noisy, sigma):
        kappa = c * sigma + floor
        m, e = _mse(pred, clean), edge_fidelity(pred, clean, kappa, smooth_px)
        return {"total": m + lam * e, "mse": m, "reg": e}
    return f


def make_edge_fixed(lam: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    """CONTROL for the edge term: same, but one threshold kappa = c * sigma_ref everywhere,
    so I can test whether following the photon-noise map actually matters."""
    kappa = c * sigma_ref
    def f(pred, clean, noisy, sigma):
        m, e = _mse(pred, clean), edge_fidelity(pred, clean, kappa, smooth_px)
        return {"total": m + lam * e, "mse": m, "reg": e}
    return f


def make_pm_edge(lam: float, lam2: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    """OURS, full version: MSE + lam * PM PDE residual (smooth below the noise level)
    + lam2 * edge fidelity (keep real edges above it). Both use kappa = c * sigma(x)."""
    floor = 0.05 * c * sigma_ref
    def f(pred, clean, noisy, sigma):
        kappa = c * sigma + floor
        m = _mse(pred, clean)
        r = pm_residual(pred, kappa, smooth_px)
        e = edge_fidelity(pred, clean, kappa, smooth_px)
        return {"total": m + lam * r + lam2 * e, "mse": m, "reg": r, "edge": e}
    return f


def make_pm_edge_exp(lam: float, lam2: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    """pm_edge with Perona & Malik's OTHER diffusivity, g1 = exp(-|grad|^2/K^2), in the PDE
    term. g1 shuts smoothing off more sharply above K, so edges should be protected better."""
    floor = 0.05 * c * sigma_ref
    def f(pred, clean, noisy, sigma):
        kappa = c * sigma + floor
        m = _mse(pred, clean)
        r = pm_residual(pred, kappa, smooth_px, kind="exp")
        e = edge_fidelity(pred, clean, kappa, smooth_px)
        return {"total": m + lam * r + lam2 * e, "mse": m, "reg": r, "edge": e}
    return f


def hist_kappa(noisy: torch.Tensor, s: float = 1.0, q: float = 0.9) -> torch.Tensor:
    """Perona & Malik's (1990) automatic threshold, after Canny: K = the q-th quantile (90%)
    of the gradient magnitudes of the image being processed. One K per image (patch)."""
    gx, gy = grad(smooth(noisy, s))
    gmag = torch.sqrt(gx ** 2 + gy ** 2 + 1e-12).flatten(1)
    return torch.quantile(gmag, q, dim=1).clamp_min(1e-6).view(-1, 1, 1, 1)


def make_pm_edge_hist(lam: float, lam2: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    """CONTROL from the paper: pm_edge, but K comes from Perona & Malik's gradient histogram
    (one K per patch, 90th percentile of the noisy input's gradients) instead of the photon-
    noise map. Tests whether my physics-based per-pixel K beats the paper's recipe."""
    def f(pred, clean, noisy, sigma):
        kappa = hist_kappa(noisy, smooth_px).detach()
        m = _mse(pred, clean)
        r = pm_residual(pred, kappa, smooth_px)
        e = edge_fidelity(pred, clean, kappa, smooth_px)
        return {"total": m + lam * r + lam2 * e, "mse": m, "reg": r, "edge": e}
    return f


LOSSES = {"mse": make_mse, "wmse": make_wmse, "tv": make_tv, "pm_fixed": make_pm_fixed,
          "pm_noise": make_pm_noise, "pm_noise_res": make_pm_noise_res,
          "edge": make_edge, "edge_fixed": make_edge_fixed, "pm_edge": make_pm_edge,
          "pm_edge_exp": make_pm_edge_exp, "pm_edge_hist": make_pm_edge_hist}


def get_loss(name: str, **settings):
    if name not in LOSSES:
        raise SystemExit(f"Unknown loss '{name}'. Available: {', '.join(LOSSES)}")
    return LOSSES[name](**settings)
