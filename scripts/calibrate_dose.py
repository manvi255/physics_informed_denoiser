r"""Measure noise (in Hounsfield units, HU) for different doses and FBP filters.

Goal: pick doses that look like realistic low-dose CT (roughly 30-100 HU noise),
not 800 HU. Usage:
    python scripts\calibrate_dose.py --data-dir data --slices 0 40 80
    python scripts\calibrate_dose.py --phantom
"""
import argparse

import _paths
import numpy as np
from scipy.ndimage import binary_erosion
from skimage.transform import iradon

from ldct import data as D
from ldct import physics as P

HU_PER_UNIT = P.MU_MAX / 20.0 * 1000.0   # about 4068 HU per 1.0 of normalised value


def fbp(sino, angles, filt):
    a = iradon(sino, theta=angles, output_size=P.IMG_SIZE, filter_name=filt, circle=False)
    return a / P.ATT_SCALE


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--slices", type=int, nargs="+", default=[0, 40, 80])
    ap.add_argument("--angles", type=int, default=P.N_ANGLES_DEFAULT)
    ap.add_argument("--phantom", action="store_true")
    a = ap.parse_args()

    xs = [D.phantom_slice(0)] if a.phantom else list(D.load_slices(a.data_dir, indices=a.slices))
    ids = [0] if a.phantom else a.slices
    ang = P.make_angles(a.angles)
    rng = np.random.default_rng(0)
    print("slice | filter |        I0 | noise std (HU) | rays with <5 photons")
    for si, x in zip(ids, xs):
        sino = P.forward_project(x, ang)
        for filt in ("ramp", "hann"):
            clean = fbp(sino, ang, filt)
            mask = binary_erosion(clean > 0.15, iterations=6)   # body tissue, away from edges
            if mask.sum() < 100:
                mask = binary_erosion(clean > 0.05, iterations=3)
            for i0 in (4096, 62500, 250000, 1000000):
                n1 = fbp(P.add_poisson_noise(sino, i0, rng), ang, filt)
                n2 = fbp(P.add_poisson_noise(sino, i0, rng), ang, filt)
                d = (n1 - n2) / np.sqrt(2.0)
                std_hu = float(d[mask].std() * HU_PER_UNIT)
                starve = float((i0 * np.exp(-sino) < 5).mean())
                print(f"{si:5d} | {filt:6s} | {i0:9d} | {std_hu:14.1f} | {starve:8.2%}")


if __name__ == "__main__":
    main()
