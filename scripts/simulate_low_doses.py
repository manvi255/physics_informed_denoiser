r"""Add lower doses (8000, 4000) to the train/val sets, closer to real Mayo noise.

Writes sim_low\{train,val}.npz and info.json (train doses 125000, 31250, 8000, 4000).
Finished splits are skipped.
"""
import json
import time
from multiprocessing import Pool
from pathlib import Path

import _paths
import numpy as np

from ldct import physics as P

NEW = [8000, 4000]
ALL = [125000, 62500, 31250, 15625, 8000, 4000]
TRAIN = [125000, 31250, 8000, 4000]


def one(args):
    x, seed = args
    ang = P.make_angles(360)
    rng = np.random.default_rng(seed)
    s = P.forward_project(x.astype(np.float64), ang)
    out = {}
    for d in NEW:
        out[f"noisy_{d}"] = P.simulate_low_dose(x, d, ang, rng, s).astype(np.float16)
        out[f"map_{d}"] = P.noise_std_map(s, d, ang, rng).astype(np.float16)
    return out


def main():
    src, dst = _paths.ROOT / "sim", _paths.ROOT / "sim_low"
    dst.mkdir(exist_ok=True)
    t0 = time.time()
    for k, split in enumerate(["train", "val"]):
        path = dst / f"{split}.npz"
        if path.exists():
            print(f"[{split}] already done - skipping", flush=True)
            continue
        z = dict(np.load(src / f"{split}.npz"))
        jobs = [(z["clean_gt"][i].astype(np.float64), int(7e6 + 1e5 * k + i)) for i in range(len(z["clean_gt"]))]
        print(f"[{split}] simulating {len(jobs)} slices at doses {NEW} ...", flush=True)
        with Pool(2) as pool:
            res = pool.map(one, jobs, chunksize=1)
        for key in res[0]:
            z[key] = np.stack([r[key] for r in res])
        tmp = dst / f"{split}.tmp.npz"
        np.savez_compressed(tmp, **z)
        tmp.replace(path)
        print(f"[{split}] saved {path}  ({time.time() - t0:.0f}s)", flush=True)
    (dst / "info.json").write_text(json.dumps({"doses": ALL, "train_doses": TRAIN, "n_angles": 360, "img_size": 362}))
    print("LOW-DOSE SIMULATION DONE", flush=True)


if __name__ == "__main__":
    main()
