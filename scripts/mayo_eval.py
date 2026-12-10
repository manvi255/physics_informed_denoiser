r"""Real-noise test on Mayo LDCT-and-Projection-data (TCIA).

Real low-dose scans are denoised and compared with the full-dose scan of the same patient.
Slices paired by table position; HU -> (HU + 1000) / 4068, the training scale.
Layout: data\mayo\<patient>\{full,low}\*.dcm. Results cached per run and patient.

    python scripts\mayo_eval.py --base "MSE=runs\mse_baseline" --comp "Ours=runs\full_pm_edge_c2_lam2_3"
"""
import argparse
import csv
from pathlib import Path

import _paths
import numpy as np
import torch

from ldct import metrics as M
from ldct.model import build_model, pick_device

COLS = ["patient", "slice", "psnr", "ssim", "rmse_hu", "rmse_edge_hu", "rmse_flat_hu"]
METRICS = [("psnr", "PSNR (dB)", +1), ("ssim", "SSIM", +1), ("rmse_hu", "RMSE (HU)", -1),
           ("rmse_edge_hu", "Edge RMSE (HU)", -1), ("rmse_flat_hu", "Flat RMSE (HU)", -1)]


def read_series(folder):
    import pydicom
    out = {}
    for f in sorted(Path(folder).rglob("*")):
        if not f.is_file():
            continue
        try:
            ds = pydicom.dcmread(f)
            img = ds.pixel_array.astype(np.float32)
        except Exception:
            continue
        hu = img * float(getattr(ds, "RescaleSlope", 1)) + float(getattr(ds, "RescaleIntercept", 0))
        z = float(ds.ImagePositionPatient[2]) if "ImagePositionPatient" in ds else float(ds.SliceLocation)
        out[round(z, 2)] = np.clip((hu + 1000.0) / M.HU_PER_UNIT, 0, 1).astype(np.float32)
    return out


def load_pairs(root, max_slices):
    pairs = {}
    for pdir in sorted(p for p in Path(root).iterdir() if p.is_dir()):
        full, low = read_series(pdir / "full"), read_series(pdir / "low")
        zs = sorted(set(full) & set(low))
        if not zs:
            print(f"{pdir.name}: no matching slices between full/ and low/ - skipped", flush=True)
            continue
        if max_slices and len(zs) > max_slices:   # evenly spaced subset
            zs = [zs[i] for i in np.linspace(0, len(zs) - 1, max_slices).round().astype(int)]
        pairs[pdir.name] = [(z, full[z], low[z]) for z in zs]
        print(f"{pdir.name}: {len(zs)} slice pairs", flush=True)
    return pairs


def score(out_csv, predict, pairs):
    tmp = out_csv.with_suffix(".tmp")
    with open(tmp, "w", newline="") as f:
        w = csv.writer(f); w.writerow(COLS)
        for pid, rows in pairs.items():
            for z, full, low in rows:
                m = M.image_metrics(predict(low), full)
                w.writerow([pid, z] + [f"{m[k]:.6g}" for k in COLS[2:]])
    tmp.replace(out_csv)


def read_rows(path):
    with open(path, newline="") as f:
        return {(r["patient"], r["slice"]): {k: float(r[k]) for k, _, _ in METRICS} for r in csv.DictReader(f)}


def boot_ci(diff, patients, n_boot=10000, seed=0):
    rng = np.random.default_rng(seed)
    pts = np.unique(patients)
    groups = [diff[patients == p] for p in pts]
    means = [np.concatenate([groups[k] for k in rng.integers(len(pts), size=len(pts))]).mean() for _ in range(n_boot)]
    return np.percentile(means, [2.5, 97.5])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--comp", required=True, action="append")
    ap.add_argument("--data", default=str(_paths.ROOT / "data" / "mayo"))
    ap.add_argument("--max-slices", type=int, default=60, help="per patient, 0 = all")
    ap.add_argument("--out", default=str(_paths.ROOT / "outputs" / "mayo_report.md"))
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    device = pick_device("auto")

    pairs = load_pairs(a.data, a.max_slices)
    if not pairs:
        raise SystemExit(f"no patients found in {a.data}")
    noisy_csv = _paths.ROOT / "outputs" / "mayo_noisy_per_slice.csv"
    if a.force or not noisy_csv.exists():
        score(noisy_csv, lambda x: x, pairs)

    groups = []
    for spec in [a.base] + a.comp:
        name, runs = spec.split("=", 1)
        tabs = []
        for r in [Path(x.strip()) for x in runs.split(",") if x.strip()]:
            out = r / "mayo_per_slice.csv"
            if a.force or not out.exists():
                ck = torch.load(r / "best.pt", map_location=device)
                model = build_model(ck["config"]).to(device).eval()
                model.load_state_dict(ck["model"])
                with torch.no_grad():
                    score(out, lambda x: model(torch.from_numpy(x)[None, None].to(device))[0, 0].cpu().numpy(), pairs)
                print(f"{r.name}: scored", flush=True)
            tabs.append(read_rows(out))
        groups.append((name, tabs))

    noisy = read_rows(noisy_csv)
    keys = sorted(noisy)
    pts = np.array([k[0] for k in keys])
    L = ["# Real-noise test (Mayo low-dose vs full-dose)", "",
         f"{len(keys)} slice pairs from {len(set(pts))} patients. Models were trained only on SIMULATED noise.", ""]
    (bname, btabs), comps = groups[0], groups[1:]
    for col, label, sign in METRICS:
        L += [f"## {label}", "", "| Method (seeds) | mean |", "|---|---|",
              f"| Low-dose input | {np.mean([noisy[k][col] for k in keys]):.4g} |"]
        avg = {}
        for name, tabs in groups:
            avg[name] = np.array([[t[k][col] for t in tabs] for k in keys]).mean(axis=1)
            L.append(f"| {name} ({len(tabs)}) | {avg[name].mean():.4g} |")
        L.append("")
        for name, _ in comps:
            diff = sign * (avg[name] - avg[bname])
            lo, hi = boot_ci(diff, pts)
            sig = "" if lo <= 0 <= hi else " (significant)"
            L.append(f"**{name} minus {bname}**: {diff.mean():+.4g}  95% CI [{lo:+.3g}, {hi:+.3g}]{sig}  (positive = {name} better)")
        L.append("")
    Path(a.out).write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(f"\nSaved {a.out}")


if __name__ == "__main__":
    main()
