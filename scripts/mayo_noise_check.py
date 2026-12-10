r"""Reference-free check on Mayo: output noise in flat tissue and edge sharpness.

The full-dose reference is itself noisy, so RMSE against it penalises outputs that are
smoother than the reference. This reports measures that do not use the reference noise:
  flat noise  std of the high-pass residual (img - blur(img, 2)) in flat tissue, HU
  edge sharpness  mean gradient at strong edges, relative to the blurred full-dose image

    python scripts\mayo_noise_check.py runs\ft_lowdose_mse runs\ft_lowdose_pm_edge_lam2_3
"""
import argparse
from pathlib import Path

import _paths
import numpy as np
import torch
from scipy.ndimage import gaussian_filter

from ldct import metrics as M
from ldct.model import build_model
import mayo_eval as ME


def measures(img, ref_s, flat, edge):
    hp = img - gaussian_filter(img, 2.0)
    g = np.hypot(*np.gradient(gaussian_filter(img, 0.7)))
    gr = np.hypot(*np.gradient(gaussian_filter(ref_s, 0.7)))
    return hp[flat].std() * M.HU_PER_UNIT, g[edge].mean() / gr[edge].mean()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--data", default=str(_paths.ROOT / "data" / "mayo"))
    ap.add_argument("--max-slices", type=int, default=20)
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--out", default=str(_paths.ROOT / "outputs" / "mayo_noise_check.md"))
    a = ap.parse_args()
    torch.set_num_threads(a.threads)
    pairs = ME.load_pairs(a.data, a.max_slices)
    models = {}
    for r in a.runs:
        ck = torch.load(Path(r) / "best.pt", map_location="cpu")
        m = build_model(ck["config"]).eval(); m.load_state_dict(ck["model"])
        models[Path(r).name] = m
    res = {k: [] for k in ["Full-dose (reference)", "Low-dose input"] + list(models)}
    with torch.no_grad():
        for pid, rows in pairs.items():
            for _, full, low in rows:
                ref_s = gaussian_filter(full, 2.0)
                g = np.hypot(*np.gradient(ref_s))
                body = ref_s > 0.15
                flat = body & (g <= np.quantile(g[body], 0.3))
                edge = body & (g >= np.quantile(g[body], 0.95))
                res["Full-dose (reference)"].append(measures(full, ref_s, flat, edge))
                res["Low-dose input"].append(measures(low, ref_s, flat, edge))
                for n, m in models.items():
                    out = m(torch.from_numpy(low)[None, None])[0, 0].numpy()
                    res[n].append(measures(out, ref_s, flat, edge))
    L = ["# Mayo reference-free check", "", f"{sum(len(v) for v in pairs.values())} slices from {len(pairs)} patients.", "",
         "| Image | flat noise (HU, lower = cleaner) | edge sharpness (compare with the full-dose row) |", "|---|---|---|"]
    for n, v in res.items():
        v = np.array(v)
        L.append(f"| {n} | {v[:, 0].mean():.1f} | {v[:, 1].mean():.3f} |")
    text = "\n".join(L)
    Path(a.out).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
