r"""Checks that the Phase 4 losses behave as the maths says. Run:  python tests\test_losses.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import torch

from ldct import losses as L


def edge_pull(kappa, height=0.05):
    """Size of the PM energy's gradient (the 'smoothing pull') on the pixels of a clean step edge."""
    u = torch.zeros(1, 1, 32, 32)
    u[..., 16:] = height
    u.requires_grad_(True)
    L.pm_energy(u, kappa, s=1.0).backward()
    return u.grad[..., 14:18].abs().mean().item()


def main():
    torch.manual_seed(0)

    # 1. grad and div are adjoint: <grad u, p> = -<u, div p>
    u, px, py = torch.randn(1, 1, 20, 20), torch.randn(1, 1, 20, 20), torch.randn(1, 1, 20, 20)
    gx, gy = L.grad(u)
    px[..., :, -1] = 0; py[..., -1, :] = 0      # boundary convention of the forward difference
    lhs = (gx * px + gy * py).sum()
    rhs = -(u * L.div(px, py)).sum()
    assert torch.allclose(lhs, rhs, atol=1e-4), (lhs, rhs)
    print("ok 1: grad and div are adjoint")

    # 2. PM stops smoothing big edges: a 0.05 step is 'big' for kappa=0.005, 'small' for kappa=0.5
    small_k, big_k = edge_pull(0.005), edge_pull(0.5)
    assert small_k < 0.35 * big_k, (small_k, big_k)
    print(f"ok 2: edge pull with small kappa is {small_k / big_k:.2f}x that with large kappa (edge kept)")

    # 3. The same edge is protected where the noise map is low and smoothed where it is high
    u = torch.zeros(1, 1, 32, 32); u[..., 16:] = 0.05; u.requires_grad_(True)
    sigma = torch.full_like(u, 0.004); sigma[..., :16, :] = 0.08      # top half noisy, bottom half quiet
    L.pm_energy(u, 1.0 * sigma.detach(), s=1.0).backward()
    top, bottom = u.grad[..., :16, 14:18].abs().mean(), u.grad[..., 16:, 14:18].abs().mean()
    assert bottom < 0.5 * top, (top, bottom)
    print(f"ok 3: noise-calibrated kappa smooths the edge {top / bottom:.1f}x harder where the noise is high")

    # 4. PM energy prefers the smoother image (noise raises it)
    clean = torch.zeros(1, 1, 32, 32)
    noisy = clean + 0.01 * torch.randn_like(clean)
    assert L.pm_energy(noisy, 0.02) > L.pm_energy(clean, 0.02)
    print("ok 4: noise raises the PM energy")

    # 5. Every loss runs, is finite and gives gradients; wmse == mse when the noise is uniform
    pred = torch.rand(2, 1, 64, 64, requires_grad=True)
    clean, noisy = torch.rand(2, 1, 64, 64), torch.rand(2, 1, 64, 64)
    sig = torch.full_like(clean, 0.01)
    for name in L.LOSSES:
        t = L.get_loss(name, lam=0.1, lam2=0.1, c=1.0, sigma_ref=0.01, smooth_px=1.0)(pred, clean, noisy, sig)
        assert torch.isfinite(t["total"]), name
        g, = torch.autograd.grad(t["total"], pred)
        assert torch.isfinite(g).all() and g.abs().sum() > 0, name
    m = L.get_loss("mse")(pred, clean, noisy, sig)["total"]
    w = L.get_loss("wmse", sigma_ref=0.01)(pred, clean, noisy, sig)["total"]
    assert torch.allclose(m, w, rtol=1e-5)
    print(f"ok 5: all {len(L.LOSSES)} losses run with finite gradients; wmse = mse for uniform noise")

    # 6. Edge term: zero for a perfect output, positive for a blurred edge, and its gradient
    #    pushes the blurred edge back towards the sharp one (sharpens, unlike PM).
    sharp = torch.zeros(1, 1, 32, 32); sharp[..., 16:] = 0.05
    blurred = L.smooth(sharp, 1.5).clone().requires_grad_(True)
    kap = torch.full_like(sharp, 0.005)
    assert L.edge_fidelity(sharp, sharp, kap) < 1e-12
    e = L.edge_fidelity(blurred, sharp, kap)
    assert e > 0
    g, = torch.autograd.grad(e, blurred)
    # the descent direction -g points from the blurred edge towards the sharp edge
    cos = torch.sum(-g * (sharp - blurred.detach())) / (g.norm() * (sharp - blurred.detach()).norm())
    assert cos > 0.3, cos
    step = blurred.detach() - 0.2 * g / g.abs().max() * (sharp - blurred.detach()).abs().max()
    err_before = (blurred.detach() - sharp).abs()[..., 13:19].mean()
    err_after = (step - sharp).abs()[..., 13:19].mean()
    assert err_after < err_before, (err_before, err_after)
    # ... but it ignores edges weaker than the noise: same edge, huge kappa -> ~no penalty
    e_noise = L.edge_fidelity(blurred.detach(), sharp, torch.full_like(sharp, 0.5))
    assert e_noise < 0.05 * e.detach(), (e_noise, e)
    print(f"ok 6: edge term sharpens a blurred edge (error {err_before:.4f} -> {err_after:.4f}) "
          f"and ignores edges below the noise threshold")
    print("ALL LOSS TESTS PASSED")


if __name__ == "__main__":
    main()
