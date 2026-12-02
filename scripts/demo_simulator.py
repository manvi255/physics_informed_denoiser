r"""Step 2: simulate low-dose scans at 4 doses, build the noise map, sanity-check.

Usage:
    python scripts\demo_simulator.py --data-dir data --slice 0
    python scripts\demo_simulator.py --phantom        # test without the dataset
"""
import argparse
from pathlib import Path

import _paths
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ldct import data as D
from ldct import physics as P

DOSES = [125000, 62500, 31250, 15625]   # photons per ray (I0) = 12.5%, 6.25%, 3.1%, 1.6% of the routine dose (1e6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--slice", type=int, default=0)
    ap.add_argument("--phantom", action="store_true")
    ap.add_argument("--angles", type=int, default=P.N_ANGLES_DEFAULT)
    ap.add_argument("--out", default=str(_paths.ROOT / "outputs" / "demo_simulator.png"))
    a = ap.parse_args()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)

    x = D.phantom_slice(0) if a.phantom else D.load_slices(a.data_dir, indices=[a.slice])[0]
    angles = P.make_angles(a.angles)
    rng = np.random.default_rng(0)
    sino = P.forward_project(x, angles)
    clean_fbp = P.fbp(sino, angles)

    # A flat patch inside the body to measure noise (centre of the image).
    roi = (slice(166, 196), slice(166, 196))
    stds, noisy, maps = [], [], []
    for i0 in DOSES:
        n = P.simulate_low_dose(x, i0, angles, rng, sino)
        m = P.noise_std_map(sino, i0, angles, rng)
        noisy.append(n); maps.append(m)
        stds.append(float((n - clean_fbp)[roi].std()))

    print("dose I0 | measured noise std (centre) | mean of noise map | std * sqrt(I0)")
    for i0, s, m in zip(DOSES, stds, maps):
        print(f"{i0:7d} | {s:27.4f} | {m[roi].mean():17.4f} | {s*np.sqrt(i0):.3f}")
    print("If the physics is right, the last column is roughly constant (noise ~ 1/sqrt(dose)).")

    fig, axes = plt.subplots(3, 5, figsize=(17, 10))
    vm = dict(cmap="gray", vmin=0, vmax=0.45)
    axes[0, 0].imshow(x, **vm); axes[0, 0].set_title("clean (ground truth)")
    axes[0, 1].imshow(clean_fbp, **vm); axes[0, 1].set_title("clean FBP (training target)")
    axes[0, 2].imshow(np.log1p(sino).T, cmap="gray", aspect="auto"); axes[0, 2].set_title("sinogram (log scale)")
    axes[0, 3].axis("off"); axes[0, 4].axis("off")
    for k, i0 in enumerate(DOSES):
        axes[1, k].imshow(noisy[k], **vm); axes[1, k].set_title(f"noisy, I0={i0}")
        axes[2, k].imshow(maps[k], cmap="viridis", vmin=0, vmax=max(m.max() for m in maps))
        axes[2, k].set_title(f"noise map, I0={i0}")
    ax = axes[1, 4]; ax.plot(DOSES, stds, "o-", label="measured")
    ref = stds[0] * np.sqrt(DOSES[0] / np.array(DOSES))
    ax.plot(DOSES, ref, "--", label="1/sqrt(I0) rule"); ax.set_xscale("log", base=2)
    ax.set_xlabel("I0 (dose)"); ax.set_ylabel("noise std"); ax.legend(); ax.set_title("noise vs dose")
    axes[2, 4].axis("off")
    for ax in axes.ravel():
        if ax.images:
            ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout(); fig.savefig(a.out, dpi=110)
    print(f"Saved picture: {a.out}")


if __name__ == "__main__":
    main()
