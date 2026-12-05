r"""Simulate ALL test-patient slices (687 slices, 10 patients) for a larger, more reliable test.

The original test file sim\test.npz holds 60 slices. This script simulates every slice of
the test patients at all 4 doses, in chunks of 50 slices (sim\test_all\chunk_00.npz, ...),
so memory stays small. Noise maps are not needed for testing, so they are skipped
(about 3x faster than simulate_dataset.py).

SAFE TO STOP: finished chunks are skipped when you run it again.

Usage (from D:\pinn):
    python scripts\simulate_test_all.py --data-dir data --workers 2
"""
import argparse
import json
import re
import time
from multiprocessing import Pool
from pathlib import Path

import _paths
import numpy as np

from ldct import data as D
from ldct import physics as P

DOSES = [125000, 62500, 31250, 15625]


def one_slice(args):
    x, seed, n_angles = args
    angles = P.make_angles(n_angles)
    rng = np.random.default_rng(seed)
    sino = P.forward_project(x, angles)
    out = {"clean_fbp": P.fbp(sino, angles).astype(np.float16)}
    for i0 in DOSES:
        out[f"noisy_{i0}"] = P.simulate_low_dose(x, i0, angles, rng, sino).astype(np.float16)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default=str(_paths.ROOT / "data"))
    ap.add_argument("--splits", default=str(_paths.ROOT / "outputs" / "splits.json"))
    ap.add_argument("--out-dir", default=str(_paths.ROOT / "sim" / "test_all"))
    ap.add_argument("--chunk", type=int, default=50)
    ap.add_argument("--angles", type=int, default=P.N_ANGLES_DEFAULT)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()

    out = Path(a.out_dir); out.mkdir(parents=True, exist_ok=True)
    idx = np.array(sorted(json.loads(Path(a.splits).read_text())["test"]["slice_indices"]))
    csv = next(Path(a.data_dir).glob("*patient_ids*test*.csv"))
    ids = np.array([int(v) for v in re.findall(r"-?\d+", csv.read_text())])
    chunks = [idx[i:i + a.chunk] for i in range(0, len(idx), a.chunk)]
    print(f"{len(idx)} test slices from {len(set(ids[idx]))} patients -> {len(chunks)} chunks", flush=True)
    t0 = time.time()
    for c, sel in enumerate(chunks):
        path = out / f"chunk_{c:02d}.npz"
        if path.exists():
            print(f"chunk {c:02d} already done - skipping", flush=True)
            continue
        xs = D.load_slices(a.data_dir, indices=sel.tolist())
        # seeds 3e6+ : different from the seeds used for train/val/test in simulate_dataset.py
        jobs = [(xs[i], int(3e6 + int(sel[i])), a.angles) for i in range(len(xs))]
        with Pool(a.workers) as pool:
            res = pool.map(one_slice, jobs, chunksize=1)
        arrays = {k: np.stack([r[k] for r in res]) for k in res[0]}
        arrays["slice_index"] = sel
        arrays["patient_id"] = ids[sel]
        tmp = out / f"chunk_{c:02d}.tmp.npz"
        np.savez_compressed(tmp, **arrays)
        tmp.replace(path)
        print(f"chunk {c:02d}/{len(chunks) - 1} saved ({len(sel)} slices)  elapsed {(time.time() - t0) / 60:.1f} min", flush=True)
    (out / "info.json").write_text(json.dumps({"doses": DOSES, "n_slices": int(len(idx)),
                                               "n_patients": int(len(set(ids[idx]))), "n_angles": a.angles}))
    print("Done.", flush=True)


if __name__ == "__main__":
    main()
