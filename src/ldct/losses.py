"""Training losses, called as loss(pred, clean, noisy, sigma).

Each returns a dict: "total" is minimised; "mse", "reg", "edge" are logged.

mse           plain MSE
wmse          noise-weighted MSE (after Bera & Biswas 2021)
tv            MSE + lam * total variation
pm_fixed      MSE + lam * Perona-Malik energy, one fixed kappa
pm_noise      MSE + lam * PM energy, kappa(x) = c * sigma(x)
pm_noise_res  MSE + lam * PM residual |div(g grad u)|^2, kappa(x) = c * sigma(x)
edge          MSE + lam * edge fidelity on edges above c * sigma(x)
edge_fixed    control: edge term with one fixed threshold
pm_edge       main loss: MSE + lam * PM residual + lam2 * edge fidelity
pm_edge_exp   pm_edge with the exponential diffusivity
pm_edge_hist  control: pm_edge with Perona-Malik's histogram K

PM smooths gradients below kappa and leaves larger ones alone; with kappa = c * sigma(x),
larger means larger than the local photon noise. PM cannot sharpen an edge that is already
blurred, so the edge term matches output and clean gradients on real edges.
Gradients for g are taken on a lightly blurred image (Catte et al. 1992) to avoid staircasing.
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
    """Perona-Malik (1990) edge-stopping functions, 1 = flat, 0 = edge:
    rational 1 / (1 + |grad|^2 / K^2), exp exp(-|grad|^2 / K^2)."""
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
        w = w / w.mean()                       # same overall scale as MSE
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
    floor = 0.05 * c * sigma_ref               # kappa > 0 in air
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
    """Soft 0..1 map of real edges: clean gradient above kappa."""
    gx, gy = grad(smooth(clean, s))
    gmag = torch.sqrt(gx ** 2 + gy ** 2 + 1e-12)
    return torch.sigmoid((gmag - kappa) / (0.25 * kappa))


def edge_fidelity(pred: torch.Tensor, clean: torch.Tensor, kappa, s: float = 1.0) -> torch.Tensor:
    """Squared gradient difference between output and clean, on real edges only."""
    m = edge_mask(clean, kappa, s).detach()
    px, py = grad(pred)
    cx, cy = grad(clean)
    return torch.mean(m * ((px - cx) ** 2 + (py - cy) ** 2))


def make_edge(lam: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    """MSE + lam * edge fidelity (edge term alone)."""
    floor = 0.05 * c * sigma_ref
    def f(pred, clean, noisy, sigma):
        kappa = c * sigma + floor
        m, e = _mse(pred, clean), edge_fidelity(pred, clean, kappa, smooth_px)
        return {"total": m + lam * e, "mse": m, "reg": e}
    return f


def make_edge_fixed(lam: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    """Control: edge term with one fixed threshold c * sigma_ref."""
    kappa = c * sigma_ref
    def f(pred, clean, noisy, sigma):
        m, e = _mse(pred, clean), edge_fidelity(pred, clean, kappa, smooth_px)
        return {"total": m + lam * e, "mse": m, "reg": e}
    return f


def make_pm_edge(lam: float, lam2: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    """Main loss: MSE + lam * PM residual + lam2 * edge fidelity, kappa = c * sigma(x)."""
    floor = 0.05 * c * sigma_ref
    def f(pred, clean, noisy, sigma):
        kappa = c * sigma + floor
        m = _mse(pred, clean)
        r = pm_residual(pred, kappa, smooth_px)
        e = edge_fidelity(pred, clean, kappa, smooth_px)
        return {"total": m + lam * r + lam2 * e, "mse": m, "reg": r, "edge": e}
    return f


def make_pm_edge_exp(lam: float, lam2: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    """pm_edge with the exponential diffusivity exp(-|grad|^2 / K^2)."""
    floor = 0.05 * c * sigma_ref
    def f(pred, clean, noisy, sigma):
        kappa = c * sigma + floor
        m = _mse(pred, clean)
        r = pm_residual(pred, kappa, smooth_px, kind="exp")
        e = edge_fidelity(pred, clean, kappa, smooth_px)
        return {"total": m + lam * r + lam2 * e, "mse": m, "reg": r, "edge": e}
    return f


def hist_kappa(noisy: torch.Tensor, s: float = 1.0, q: float = 0.9) -> torch.Tensor:
    """Perona-Malik automatic K: 90th percentile of gradient magnitudes, one per patch."""
    gx, gy = grad(smooth(noisy, s))
    gmag = torch.sqrt(gx ** 2 + gy ** 2 + 1e-12).flatten(1)
    return torch.quantile(gmag, q, dim=1).clamp_min(1e-6).view(-1, 1, 1, 1)


def make_pm_edge_hist(lam: float, lam2: float, c: float, sigma_ref: float, smooth_px: float = 1.0, **_):
    """Control: pm_edge with the histogram K instead of the noise map."""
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
