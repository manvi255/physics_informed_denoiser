r"""Phase 4: put the test scores of several runs side by side.

Reads runs\<name>\test_metrics.json (written by evaluate.py) for every run given
and prints one table per dose: PSNR, SSIM, overall / edge / flat error in HU.

Usage (from D:\pinn):
    python scripts\compare_runs.py runs\screen_mse runs\screen_pm_noise runs\screen_tv
    python scripts\compare_runs.py runs\screen_*          (all screening runs)
Writes outputs\comparison.md as well.
"""
import argparse
import glob
import json
from pathlib import Path

import _paths


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", default=str(_paths.ROOT / "outputs" / "comparison.md"))
    a = ap.parse_args()
    paths = []
    for r in a.runs:
        paths += sorted(glob.glob(r)) if any(ch in r for ch in "*?") else [r]
    rows = {}
    for r in paths:
        f = Path(r) / "test_metrics.json"
        if not f.exists():
            print(f"(skipping {r}: no test_metrics.json, run evaluate.py first)")
            continue
        cfg = json.loads((Path(r) / "config.json").read_text())
        rows[Path(r).name] = (cfg, json.loads(f.read_text()))
    if not rows:
        raise SystemExit("No evaluated runs found.")
    doses = list(next(iter(rows.values()))[1].keys())
    lines = []
    for d in doses:
        seen = d in [str(x) for x in next(iter(rows.values()))[0]["train_doses"]]
        lines += [f"### Dose {d} ({'seen' if seen else 'UNSEEN'} in training)", "",
                  "| run | loss | lam | lam2 | c | PSNR | SSIM | RMSE (HU) | edge RMSE (HU) | flat RMSE (HU) |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        first = next(iter(rows.values()))[1][d]["noisy_fbp"]
        lines.append(f"| (noisy input) | - | - | - | - | {first['psnr'][0]:.2f} | {first['ssim'][0]:.3f} | "
                     f"{first['rmse_hu'][0]:.1f} | {first.get('rmse_edge_hu', [float('nan')])[0]:.1f} | "
                     f"{first.get('rmse_flat_hu', [float('nan')])[0]:.1f} |")
        for name, (cfg, res) in rows.items():
            o = res[d]["denoised"]
            lines.append(f"| {name} | {cfg.get('loss')} | {cfg.get('lam', 0)} | {cfg.get('lam2', 0)} | {cfg.get('c', '-')} | "
                         f"{o['psnr'][0]:.2f} | {o['ssim'][0]:.3f} | {o['rmse_hu'][0]:.1f} | "
                         f"{o.get('rmse_edge_hu', [float('nan')])[0]:.1f} | {o.get('rmse_flat_hu', [float('nan')])[0]:.1f} |")
        lines.append("")
    text = "\n".join(lines)
    print(text)
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(text + "\n")
    print(f"Saved {a.out}")


if __name__ == "__main__":
    main()
