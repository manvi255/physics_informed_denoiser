r"""Step 1: open the dataset and look at it.

Usage (Windows, from D:\pinn):
    python scripts\check_data.py --data-dir data
    python scripts\check_data.py --phantom        # test without the dataset
"""
import argparse
from pathlib import Path

import _paths
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from ldct import data as D


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--phantom", action="store_true", help="use a stand-in test image")
    ap.add_argument("--out", default=str(_paths.ROOT / "outputs" / "check_data.png"))
    a = ap.parse_args()
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)

    if a.phantom:
        x = np.stack([D.phantom_slice(s) for s in range(4)])
        print("Using stand-in phantom images (NOT real data).")
    else:
        sources = D.find_sources(a.data_dir)
        print(f"Found {len(sources)} HDF5 file(s) in {a.data_dir}")
        x = D.load_slices(a.data_dir, max_slices=128)
        total = D.count_slices(a.data_dir)
        print(f"Total slices in the dataset: {total}")
    print(f"Loaded array shape: {x.shape}  (slices, height, width)")
    print(f"Value range: min={x.min():.3f}  max={x.max():.3f}  mean={x.mean():.3f}")
    print("Expected: 362 x 362 slices with values between 0 and 1.")

    idx = np.linspace(0, len(x) - 1, 4).astype(int)
    fig, axes = plt.subplots(1, 4, figsize=(14, 3.6))
    for ax, i in zip(axes, idx):
        ax.imshow(x[i], cmap="gray", vmin=0, vmax=0.45)
        ax.set_title(f"slice {i}")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(a.out, dpi=120)
    print(f"Saved picture: {a.out}")


if __name__ == "__main__":
    main()
