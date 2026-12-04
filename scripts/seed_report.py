r"""Is the gain real or luck? Mean over seeds, seed-to-seed spread and confidence intervals.

Each group is one method trained with several seeds; every run must already have
runs\<name>\test_all_per_slice.csv (scripts\eval_test_all.py). For every metric and dose:
  - mean over the 687 test slices for each seed, then mean +- std over the seeds,
  - the difference OURS - BASELINE per slice (each method averaged over its seeds),
    with a 95% confidence interval from a bootstrap over the 10 test PATIENTS
    (patients, not slices, are the independent units),
  - how many seed pairs (seed k vs seed k) the comparison method wins.

Usage (from D:\pinn):
    python scripts\seed_report.py --base "MSE=runs\mse_baseline,runs\full_mse_s1" ^
                                  --comp "Ours=runs\full_pm_edge_c2_lam2_3,runs\full_pm_edge_c2_lam2_3_s1"
"""
import argparse
from pathlib import Path

import _paths
import csv

import numpy as np

METRICS = [("psnr", "PSNR (dB)", +1), ("ssim", "SSIM", +1), ("rmse_hu", "RMSE (HU)", -1),
           ("rmse_edge_hu", "Edge RMSE (HU)", -1), ("rmse_flat_hu", "Flat RMSE (HU)", -1)]
DOSES = [125000, 62500, 31250, 15625]
UNSEEN = {62500, 15625}


def read_rows(path):
    """csv -> {dose: {(patient, slice): {metric: value}}}"""
    out = {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            out.setdefault(int(r["dose"]), {})[(int(r["patient"]), int(r["slice"]))] = {k: float(r[k]) for k, _, _ in METRICS}
    return out


def mean_of(rows, d, col):
    return float(np.mean([v[col] for v in rows[d].values()]))


def avg_over_seeds(runs, d, col):
    keys = sorted(set.intersection(*[set(r[d]) for r in runs]))
    return keys, np.array([[r[d][k][col] for r in runs] for k in keys]).mean(axis=1)


def load_group(spec):
    name, runs = spec.split("=", 1)
    dfs = [read_rows(Path(r.strip()) / "test_all_per_slice.csv") for r in runs.split(",") if r.strip()]
    return name, dfs


def boot_ci(diff_by_slice, patients, n_boot=10000, seed=0):
    rng = np.random.default_rng(seed)
    pts = np.unique(patients)
    groups = [diff_by_slice[patients == p] for p in pts]
    means = np.empty(n_boot)
    for b in range(n_boot):
        pick = rng.integers(len(pts), size=len(pts))
        means[b] = np.concatenate([groups[k] for k in pick]).mean()
    return np.percentile(means, [2.5, 97.5])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help='"Name=run1,run2,..." (the baseline, e.g. MSE)')
    ap.add_argument("--comp", required=True, action="append", help='"Name=run1,run2,..." (one or more)')
    ap.add_argument("--out", default=str(_paths.ROOT / "outputs" / "seeds_report.md"))
    ap.add_argument("--noisy", default=str(_paths.ROOT / "outputs" / "test_all_noisy_per_slice.csv"))
    a = ap.parse_args()

    noisy = read_rows(a.noisy)
    bname, bdfs = load_group(a.base)
    comps = [load_group(c) for c in a.comp]
    n_sl = len(noisy[DOSES[0]])
    n_pt = len({p for p, _ in noisy[DOSES[0]]})
    L = [f"# Seeds report: is the gain real?", "",
         f"Test set: {n_sl} slices from {n_pt} test patients (never used in training), each at 4 doses "
         f"(* = dose never seen in training). Each method was trained with several random seeds; "
         f"values are mean +- std over seeds of the per-seed test mean.", ""]
    for col, label, sign in METRICS:
        L += [f"## {label}", "", "| Method (seeds) | " + " | ".join(f"{d}{'*' if d in UNSEEN else ''}" for d in DOSES) + " |",
              "|---|" + "---|" * len(DOSES)]
        L.append("| Noisy input | " + " | ".join(f"{mean_of(noisy, d, col):.4g}" for d in DOSES) + " |")
        for name, dfs in [(bname, bdfs)] + comps:
            cells = []
            for d in DOSES:
                m = np.array([mean_of(df, d, col) for df in dfs])
                cells.append(f"{m.mean():.4g} +- {m.std(ddof=1) if len(m) > 1 else 0:.2g}")
            L.append(f"| {name} ({len(dfs)}) | " + " | ".join(cells) + " |")
        L.append("")
        for name, dfs in comps:
            L += [f"**{name} minus {bname}** (positive = {name} better; 95% CI by bootstrap over patients)", "",
                  "| Dose | difference | 95% CI | relative | seed pairs won |", "|---|---|---|---|---|"]
            for d in DOSES:
                kb, b = avg_over_seeds(bdfs, d, col)
                kc, c = avg_over_seeds(dfs, d, col)
                assert kb == kc, "the runs were not scored on the same slices"
                diff = sign * (c - b)
                lo, hi = boot_ci(diff, np.array([p for p, _ in kb]))
                rel = 100 * diff.mean() / abs(b.mean())
                k = min(len(bdfs), len(dfs))
                wins = sum(sign * (mean_of(dfs[i], d, col) - mean_of(bdfs[i], d, col)) > 0 for i in range(k))
                sig = "" if lo <= 0 <= hi else " (significant)"
                L.append(f"| {d}{'*' if d in UNSEEN else ''} | {diff.mean():+.4g} | [{lo:+.3g}, {hi:+.3g}]{sig} | "
                         f"{rel:+.1f}% | {wins}/{k} |")
            L.append("")
    text = "\n".join(L)
    Path(a.out).write_text(text + "\n")
    print(text)
    print(f"\nSaved {a.out}")


if __name__ == "__main__":
    main()
