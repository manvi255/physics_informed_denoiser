r"""Score trained models on ALL test slices (sim\test_all, 687 slices, 10 patients), per slice.

For each run it writes runs\<name>\test_all_per_slice.csv with one row per slice and dose:
patient, slice, dose, psnr, ssim, rmse_hu, rmse_edge_hu, rmse_flat_hu. The noisy input
itself is scored once into outputs\test_all_noisy_per_slice.csv. These per-slice files are
what scripts\seed_report.py uses for means, seed spread and confidence intervals.

SAFE TO STOP: runs that already have their csv are skipped (use --force to redo).

Usage (from D:\pinn):
    python scripts\eval_test_all.py runs\mse_baseline runs\full_pm_edge_c2_lam2_3 ...
"""
import argparse
import csv
from pathlib import Path

import _paths
import numpy as np
import torch

from ldct import metrics as M
from ldct.model import DnCNN, pick_device

COLS = ["patient", "slice", "dose", "psnr", "ssim", "rmse_hu", "rmse_edge_hu", "rmse_flat_hu"]


def chunks(test_dir):
    for p in sorted(Path(test_dir).glob("chunk_*.npz")):
        if ".tmp" not in p.name:
            yield np.load(p)


def score(out_csv, predict, test_dir, doses):
    tmp = out_csv.with_suffix(".tmp")
    n = 0
    with open(tmp, "w", newline="") as f:
        w = csv.writer(f); w.writerow(COLS)
        for z in chunks(test_dir):
            clean = z["clean_fbp"].astype(np.float32)
            for d in doses:
                noisy = z[f"noisy_{d}"].astype(np.float32)
                for i in range(len(clean)):
                    m = M.image_metrics(predict(noisy[i]), clean[i])
                    w.writerow([int(z["patient_id"][i]), int(z["slice_index"][i]), d] + [f"{m[k]:.6g}" for k in COLS[3:]])
            n += len(clean)
    tmp.replace(out_csv)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--test-dir", default=str(_paths.ROOT / "sim" / "test_all"))
    ap.add_argument("--ckpt", default="best.pt")
    ap.add_argument("--device", default="auto")
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    device = pick_device(a.device)
    doses = [125000, 62500, 31250, 15625]

    noisy_csv = _paths.ROOT / "outputs" / "test_all_noisy_per_slice.csv"
    if a.force or not noisy_csv.exists():
        n = score(noisy_csv, lambda x: x, a.test_dir, doses)
        print(f"noisy input scored on {n} slices -> {noisy_csv}", flush=True)

    for r in a.runs:
        run = Path(r)
        out = run / "test_all_per_slice.csv"
        if out.exists() and not a.force:
            print(f"{run.name}: already scored - skipping", flush=True)
            continue
        ck = torch.load(run / a.ckpt, map_location=device)
        model = DnCNN(**ck["config"]).to(device).eval()
        model.load_state_dict(ck["model"])

        @torch.no_grad()
        def predict(x):
            return model(torch.from_numpy(x)[None, None].to(device))[0, 0].cpu().numpy()

        n = score(out, predict, a.test_dir, doses)
        print(f"{run.name}: scored {n} slices x {len(doses)} doses -> {out}", flush=True)


if __name__ == "__main__":
    main()
