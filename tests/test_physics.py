r"""Quick checks that the physics behaves. Run:  python tests\test_physics.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import numpy as np

from ldct import data as D
from ldct import physics as P


def main():
    x = D.phantom_slice(0)
    ang = P.make_angles(180)          # fewer angles = faster test
    sino = P.forward_project(x, ang)
    clean = P.fbp(sino, ang)

    # 1. Noise-free projection + reconstruction should give back the image closely.
    mae = float(np.abs(clean - x).mean())
    assert mae < 0.01, f"reconstruction error too large: {mae}"
    print(f"ok 1: noise-free reconstruction error {mae:.4f}")

    # 2. Noise std should scale like 1/sqrt(I0): halving the dose -> x1.41 noise.
    rng = np.random.default_rng(0)
    roi = (slice(166, 196), slice(166, 196))
    s_hi = (P.simulate_low_dose(x, 125000, ang, rng, sino) - clean)[roi].std()
    s_lo = (P.simulate_low_dose(x, 31250, ang, rng, sino) - clean)[roi].std()
    ratio = s_lo / s_hi
    assert 1.5 < ratio < 2.5, f"expected ~2.0 (quarter dose -> 2x noise), got {ratio:.2f}"
    print(f"ok 2: quarter dose gives {ratio:.2f}x noise (expected ~2)")

    # 3. Noise map should match the real noise level at the dose.
    m = P.noise_std_map(sino, 31250, ang, rng)
    err = abs(m[roi].mean() - s_lo) / s_lo
    assert err < 0.35, f"noise map off by {err:.0%}"
    print(f"ok 3: noise map within {err:.0%} of the measured noise")

    # 4. Photon starvation never produces inf/nan.
    noisy = P.add_poisson_noise(sino * 3, 50, rng)
    assert np.isfinite(noisy).all()
    print("ok 4: no inf/nan at very low dose")
    print("ALL TESTS PASSED")


if __name__ == "__main__":
    main()
