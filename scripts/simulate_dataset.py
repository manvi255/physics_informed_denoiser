r"""Step 2: simulate noisy versions of many slices once and save them to disk.

Each output file (one per split) is a compressed .npz holding, for every slice:
    clean_gt   original clean image
    clean_fbp  clean image after the same projection+reconstruction (training target)
    noisy_<I0> noisy low-dose reconstruction at each dose
    map_<I0>   noise std map at each dose

Usage:
    python scripts\simulate_dataset.py --data-dir data --n-train 200 --n-val 40 --n-test 60
    python scripts\simulate_dataset.py --phantom --n-train 4 --n-val 2 --n-test 2   # quick test
"""
import argparse
import json
import time
from multiprocessing import Pool
from pathlib import Path

import _paths
import numpy as np

from ldct import data as D
from ldct import physics as P

DOSES = [125000, 62500, 31250, 15625]   # 12.5%, 6.25%, 3.1%, 1.6% of the routine dose (1e6)
# Doses used for TRAINING. The others are held out to test unseen doses later.
TRAIN_DOSES = [125000, 31250]


def one_slice(args):
    x, seed, n_angles = args
    angles = P.make_angles(n_angles)
    rng = np.random.default_rng(seed)
    sino = P.forward_project(x, angles)
    out = {"clean_gt": x.astype(np.float16), "clean_fbp": P.fbp(sino, angles).astype(np.float16)}
    for i0 in DOSES:
        out[f"noisy_{i0}"] = P.simulate_low_dose(x, i0, angles, rng, sino).astype(np.float16)
        out[f"map_{i0}"] = P.noise_std_map(sino, i0, angles, rng).astype(np.float16)
    return out


def pick(idx_list, n, rng):
    idx = np.array(idx_list)
    if n >= len(idx):
        return idx
    return np.sort(rng.choice(idx, size=n, replace=False))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--splits", default=str(_paths.ROOT / "outputs" / "splits.json"))
    ap.add_argument("--out-dir", default="sim")
    ap.add_argument("--n-train", type=int, default=200)
    ap.add_argument("--n-val", type=int, default=40)
    ap.add_argument("--n-test", type=int, default=60)
    ap.add_argument("--angles", type=int, default=P.N_ANGLES_DEFAULT)
    ap.add_argument("--workers", type=int, default=2, help="CPU processes (keep low on a laptop)")
    ap.add_argument("--phantom", action="store_true")
    a = ap.parse_args()

    out_dir = Path(a.out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(0)
    plan = {"train": a.n_train, "val": a.n_val, "test": a.n_test}
    t0 = time.time()
    for split, n in plan.items():
        if a.phantom:
            xs = np.stack([D.phantom_slice(1000 * len(split) + i) for i in range(n)])
            chosen = np.arange(n)
        else:
            sp = json.loads(Path(a.splits).read_text())
            chosen = pick(sp[split]["slice_indices"], n, rng)
            xs = D.load_slices(a.data_dir, indices=chosen.tolist())
        jobs = [(xs[i], int(1e6 * (list(plan).index(split) + 1) + i), a.angles) for i in range(len(xs))]
        print(f"[{split}] simulating {len(jobs)} slices x {len(DOSES)} doses ...", flush=True)
        with Pool(a.workers) as pool:
            results = pool.map(one_slice, jobs, chunksize=1)
        arrays = {k: np.stack([r[k] for r in results]) for k in results[0]}
        arrays["slice_index"] = np.asarray(chosen)
        path = out_dir / f"{split}.npz"
        np.savez_compressed(path, **arrays)
        print(f"[{split}] saved {path} ({path.stat().st_size / 1e6:.1f} MB)  elapsed {time.time() - t0:.0f}s", flush=True)
    (out_dir / "info.json").write_text(json.dumps(
        {"doses": DOSES, "train_doses": TRAIN_DOSES, "n_angles": a.angles, "img_size": P.IMG_SIZE}))
    print("Done.")


if __name__ == "__main__":
    main()
