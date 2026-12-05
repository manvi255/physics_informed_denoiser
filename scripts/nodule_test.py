r"""Nodule test: does denoising keep small, faint lung nodules visible?

1. Take test-patient slices (never used in training) and insert synthetic nodules into the LUNG:
   round, soft-edged discs of 3, 5 or 8 mm diameter, 100, 250 or 500 HU brighter than the lung
   around them (faint ground-glass -> part-solid). 3 nodules per slice, kept away from lung walls.
2. Re-scan each slice with the same physics simulator (4 doses) -> noisy images with nodules.
3. Run every model and measure, per nodule and dose:
   - contrast recovery CR = (nodule minus surrounding lung) in the output / the same in the clean
     image  (1 = nodule kept at full contrast, < 1 = washed out by smoothing)
   - CNR = output nodule contrast / noise (std) in the surrounding lung ring (visibility)
   - nodule RMSE (HU) inside the nodule and a 2-pixel margin
4. Report means per method (seeds averaged), by dose and by nodule size/contrast, and
   OURS - MSE with 95% CIs from a bootstrap over the 10 test patients.

SAFE TO STOP: the simulated set (sim\nodules.npz) and each run's scores are cached and skipped.

Usage (from D:\pinn):
    python scripts\nodule_test.py --base "MSE=runs\mse_baseline,runs\full_mse_s1" --comp "Ours=runs\full_pm_edge_c2_lam2_3,..."
"""
import argparse
import csv
import json
import re
from multiprocessing import Pool
from pathlib import Path

import _paths
import numpy as np
import torch
from scipy.ndimage import binary_erosion, binary_fill_holes, gaussian_filter

from ldct import data as D
from ldct import metrics as M
from ldct import physics as P
from ldct.model import DnCNN, pick_device

DOSES = [125000, 62500, 31250, 15625]
UNSEEN = {62500, 15625}
DIAMS_MM = [3.0, 5.0, 8.0]
CONTRASTS_HU = [100.0, 250.0, 500.0]
PX_MM = P.PIXEL_SIZE_M * 1000.0          # ~0.72 mm per pixel
HU = M.HU_PER_UNIT


def lung_mask(x):
    """Lung = low-density region INSIDE the body outline (not the air outside)."""
    xs = gaussian_filter(x, 1.0)
    body = binary_fill_holes(xs > 0.15)
    return body & (xs < 0.12)


def disc(shape, cy, cx, r, soft=0.7):
    yy, xx = np.mgrid[:shape[0], :shape[1]]
    d = np.hypot(yy - cy, xx - cx)
    return 1.0 / (1.0 + np.exp((d - r) / soft))


def place_nodules(x, rng, k=3):
    """Pick k non-overlapping positions deep enough inside the lung; returns list of dicts."""
    lung = lung_mask(x)
    out, taken = [], np.zeros_like(lung)
    for j in range(k):
        dmm = DIAMS_MM[j % len(DIAMS_MM)]
        r = dmm / PX_MM / 2
        margin = int(np.ceil(r + 8))                 # ring for the background must also be lung
        ok = binary_erosion(lung, iterations=margin) & ~taken
        ys, xs = np.nonzero(ok)
        if len(ys) == 0:
            continue
        i = rng.integers(len(ys))
        cy, cx = int(ys[i]), int(xs[i])
        out.append({"cy": cy, "cx": cx, "diam_mm": dmm, "r_px": r,
                    "contrast_hu": float(CONTRASTS_HU[rng.integers(len(CONTRASTS_HU))])})
        taken |= disc(x.shape, cy, cx, r + 2 * margin, soft=0.01) > 0.5
    return out


def one_slice(args):
    x, seed, n_angles = args
    rng = np.random.default_rng(seed)
    nods = place_nodules(x, rng)
    xl = x.astype(np.float64).copy()
    for n in nods:
        xl += disc(x.shape, n["cy"], n["cx"], n["r_px"]) * n["contrast_hu"] / HU
    angles = P.make_angles(n_angles)
    sino = P.forward_project(xl, angles)
    out = {"clean_fbp": P.fbp(sino, angles).astype(np.float16)}
    for i0 in DOSES:
        out[f"noisy_{i0}"] = P.simulate_low_dose(xl, i0, angles, rng, sino).astype(np.float16)
    return out, nods


def build_set(path, data_dir, splits, n_slices, workers, n_angles):
    if path.exists():
        return
    idx = np.array(json.loads(Path(splits).read_text())["test"]["slice_indices"])
    sel = np.sort(np.random.default_rng(7).choice(idx, size=min(n_slices, len(idx)), replace=False))
    csvp = next(Path(data_dir).glob("*patient_ids*test*.csv"))
    ids = np.array([int(v) for v in re.findall(r"-?\d+", csvp.read_text())])
    xs = D.load_slices(data_dir, indices=sel.tolist())
    jobs = [(xs[i], int(5e6 + int(sel[i])), n_angles) for i in range(len(xs))]
    with Pool(workers) as pool:
        res = pool.map(one_slice, jobs, chunksize=1)
    arrays = {k: np.stack([r[0][k] for r in res]) for k in res[0][0]}
    table = [dict(n, slice=int(sel[i]), row=i, patient=int(ids[sel[i]])) for i, r in enumerate(res) for n in r[1]]
    arrays["slice_index"] = sel
    tmp = path.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, nodules=json.dumps(table), **arrays)
    tmp.replace(path)
    print(f"nodule set: {len(sel)} slices, {len(table)} nodules -> {path}", flush=True)


def measure(img, n):
    """Contrast (HU), background std (HU) and nodule-region values for one nodule."""
    h, w = img.shape
    yy, xx = np.mgrid[:h, :w]
    d = np.hypot(yy - n["cy"], xx - n["cx"])
    r = n["r_px"]
    core = d <= max(0.6 * r, 0.8)
    ring = (d >= r + 3) & (d <= r + 7)
    roi = d <= r + 2
    return float((img[core].mean() - img[ring].mean()) * HU), float(img[ring].std() * HU), roi


COLS = ["patient", "slice", "diam_mm", "contrast_hu", "dose", "cr", "cnr", "rmse_hu"]


def score(out_csv, predict, z, table):
    clean = z["clean_fbp"].astype(np.float32)
    tmp = out_csv.with_suffix(".tmp")
    with open(tmp, "w", newline="") as f:
        w = csv.writer(f); w.writerow(COLS)
        for d in DOSES:
            noisy = z[f"noisy_{d}"].astype(np.float32)
            preds = {}
            for n in table:
                i = n["row"]
                if i not in preds:
                    preds = {i: predict(noisy[i])}
                c_true, _, roi = measure(clean[i], n)
                c_out, s_out, _ = measure(preds[i], n)
                rm = float(np.sqrt(np.mean((preds[i][roi] - clean[i][roi]) ** 2)) * HU)
                w.writerow([n["patient"], n["slice"], n["diam_mm"], n["contrast_hu"], d,
                            f"{c_out / c_true:.5g}", f"{c_out / max(s_out, 1e-6):.5g}", f"{rm:.5g}"])
    tmp.replace(out_csv)


def read(path):
    with open(path, newline="") as f:
        return [dict(r, **{k: float(r[k]) for k in COLS[2:]}) for r in csv.DictReader(f)]


def boot_ci(diff, patients, n_boot=10000):
    rng = np.random.default_rng(0)
    pts = np.unique(patients)
    groups = [diff[patients == p] for p in pts]
    m = [np.concatenate([groups[k] for k in rng.integers(len(pts), size=len(pts))]).mean() for _ in range(n_boot)]
    return np.percentile(m, [2.5, 97.5])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--comp", action="append", required=True)
    ap.add_argument("--data-dir", default=str(_paths.ROOT / "data"))
    ap.add_argument("--splits", default=str(_paths.ROOT / "outputs" / "splits.json"))
    ap.add_argument("--set", default=str(_paths.ROOT / "sim" / "nodules.npz"))
    ap.add_argument("--n-slices", type=int, default=120)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--angles", type=int, default=P.N_ANGLES_DEFAULT)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--out", default=str(_paths.ROOT / "outputs" / "nodule_report.md"))
    a = ap.parse_args()
    torch.set_num_threads(a.threads)

    setp = Path(a.set)
    build_set(setp, a.data_dir, a.splits, a.n_slices, a.workers, a.angles)
    z = np.load(setp)
    table = json.loads(str(z["nodules"]))
    device = pick_device("auto")

    groups = [("Noisy input", ["__noisy__"])]
    for spec in [a.base] + a.comp:
        name, runs = spec.split("=", 1)
        groups.append((name, [r.strip() for r in runs.split(",") if r.strip()]))

    for _, runs in groups:
        for r in runs:
            out = (_paths.ROOT / "outputs" / "nodule_noisy.csv") if r == "__noisy__" else Path(r) / "nodule_per_lesion.csv"
            if out.exists():
                continue
            if r == "__noisy__":
                predict = lambda x: x
            else:
                ck = torch.load(Path(r) / "best.pt", map_location=device)
                model = DnCNN(**ck["config"]).to(device).eval(); model.load_state_dict(ck["model"])
                predict = lambda x, m=model: m(torch.from_numpy(x)[None, None].to(device))[0, 0].detach().cpu().numpy()
            with torch.no_grad():
                score(out, predict, z, table)
            print(f"scored {r}", flush=True)

    def rows_of(runs):
        files = [(_paths.ROOT / "outputs" / "nodule_noisy.csv") if r == "__noisy__" else Path(r) / "nodule_per_lesion.csv" for r in runs]
        return [read(p) for p in files]

    data = {name: rows_of(runs) for name, runs in groups}
    n_pat = len({n["patient"] for n in table})
    L = ["# Nodule test: are small faint nodules kept?", "",
         f"{len(table)} synthetic lung nodules (3/5/8 mm; +100/+250/+500 HU) in {len(z['slice_index'])} slices "
         f"from {n_pat} unseen test patients, re-scanned at 4 doses (* = dose never seen in training). "
         "Methods with several seeds are averaged over seeds.", "",
         "CR = contrast recovery (1.0 = full nodule contrast kept). CNR = contrast-to-noise ratio "
         "(visibility; higher is better). Nodule RMSE in HU (lower is better).", ""]

    def avg(rowsets, col, filt):
        per_seed = [np.array([r[col] for r in rs if filt(r)]) for rs in rowsets]
        return np.mean(per_seed, axis=0)

    for col, label, sign in [("cr", "Contrast recovery", +1), ("cnr", "CNR", +1), ("rmse_hu", "Nodule RMSE (HU)", -1)]:
        L += [f"## {label} by dose", "", "| Method | " + " | ".join(f"{d}{'*' if d in UNSEEN else ''}" for d in DOSES) + " |",
              "|---|" + "---|" * len(DOSES)]
        for name, rs in data.items():
            L.append(f"| {name} | " + " | ".join(f"{avg(rs, col, lambda r, d=d: r['dose'] == d).mean():.3g}" for d in DOSES) + " |")
        L.append("")
        base = groups[1][0]
        for name, _ in groups[2:]:
            L += [f"**{name} minus {base}** (positive = {name} better; 95% CI over patients)", "",
                  "| Dose | difference | 95% CI |", "|---|---|---|"]
            for d in DOSES:
                f = lambda r, d=d: r["dose"] == d
                diff = sign * (avg(data[name], col, f) - avg(data[base], col, f))
                pts = np.array([r["patient"] for r in data[base][0] if f(r)])
                lo, hi = boot_ci(diff, pts)
                L.append(f"| {d}{'*' if d in UNSEEN else ''} | {diff.mean():+.3g} | [{lo:+.3g}, {hi:+.3g}]"
                         f"{'' if lo <= 0 <= hi else ' (significant)'} |")
            L.append("")
    d0 = DOSES[-1]
    L += [f"## Contrast recovery at the lowest dose ({d0}*) by nodule size and contrast", "",
          "| Method | " + " | ".join(f"{int(s)} mm" for s in DIAMS_MM) + " | " + " | ".join(f"+{int(c)} HU" for c in CONTRASTS_HU) + " |",
          "|---|" + "---|" * (len(DIAMS_MM) + len(CONTRASTS_HU))]
    for name, rs in data.items():
        cells = [f"{avg(rs, 'cr', lambda r, s=s: r['dose'] == d0 and r['diam_mm'] == s).mean():.3g}" for s in DIAMS_MM]
        cells += [f"{avg(rs, 'cr', lambda r, c=c: r['dose'] == d0 and r['contrast_hu'] == c).mean():.3g}" for c in CONTRASTS_HU]
        L.append(f"| {name} | " + " | ".join(cells) + " |")
    text = "\n".join(L)
    Path(a.out).write_text(text + "\n")
    print(text)
    print(f"\nSaved {a.out}")


if __name__ == "__main__":
    main()
