r"""Phase 3: evaluate a trained model on the TEST patients, at all 4 doses.

For every test slice and dose it compares the noisy input (plain FBP) and the
network output against the clean target, and prints mean PSNR / SSIM / RMSE.
Doses 62500 and 15625 were never seen in training.

Usage (from D:\pinn):
    python scripts\evaluate.py --run runs\mse_baseline
Output in the run folder: test_metrics.json, test_metrics.md, test_examples.png
"""
import argparse
import json
from pathlib import Path

import _paths
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch

from ldct import dataset as DS
from ldct import metrics as M
from ldct.model import DnCNN, pick_device


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True, help="run folder, e.g. runs\\mse_baseline")
    ap.add_argument("--ckpt", default="best.pt")
    ap.add_argument("--sim-dir", default=str(_paths.ROOT / "sim"))
    ap.add_argument("--split", default="test")
    ap.add_argument("--max-slices", type=int, default=None)
    ap.add_argument("--example", type=int, default=0, help="which slice to show in the picture")
    ap.add_argument("--device", default="auto")
    a = ap.parse_args()

    run = Path(a.run)
    device = pick_device(a.device)
    ck = torch.load(run / a.ckpt, map_location=device)
    model = DnCNN(**ck["config"]).to(device).eval()
    model.load_state_dict(ck["model"])
    info = DS.load_info(a.sim_dir)
    doses, train_doses = info["doses"], info["train_doses"]
    data = DS.load_split(a.sim_dir, a.split, doses, a.max_slices)
    n = len(data["clean"])

    res, preds = {}, {}
    with torch.no_grad():
        for d in doses:
            rows_in, rows_out = [], []
            for i in range(n):
                noisy = data["noisy"][d][i].astype(np.float32)
                pred = model(torch.from_numpy(noisy)[None, None].to(device))[0, 0].cpu().numpy()
                rows_in.append(M.image_metrics(noisy, data["clean"][i]))
                rows_out.append(M.image_metrics(pred, data["clean"][i]))
                if i == a.example:
                    preds[d] = (noisy, pred)
            res[d] = {kind: {k: [float(np.mean([r[k] for r in rows])), float(np.std([r[k] for r in rows]))]
                             for k in rows[0]}
                      for kind, rows in (("noisy_fbp", rows_in), ("denoised", rows_out))}

    lines = [f"Test set: {n} slices from the 10 test patients. Model: {run.name} ({a.ckpt}, epoch {ck['epoch']}).",
             "", "| Dose I0 | seen in training? | input PSNR | output PSNR | input SSIM | output SSIM | input RMSE (HU) | output RMSE (HU) | output edge RMSE (HU) | output flat RMSE (HU) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for d in doses:
        i_, o_ = res[d]["noisy_fbp"], res[d]["denoised"]
        lines.append(f"| {d} | {'yes' if d in train_doses else 'no'} | {i_['psnr'][0]:.2f} | {o_['psnr'][0]:.2f} | "
                     f"{i_['ssim'][0]:.3f} | {o_['ssim'][0]:.3f} | {i_['rmse_hu'][0]:.1f} | {o_['rmse_hu'][0]:.1f} | "
                     f"{o_['rmse_edge_hu'][0]:.1f} | {o_['rmse_flat_hu'][0]:.1f} |")
    table = "\n".join(lines)
    print(table)
    (run / "test_metrics.md").write_text(table + "\n")
    (run / "test_metrics.json").write_text(json.dumps({str(d): v for d, v in res.items()}, indent=2))

    # Picture: for the lowest and highest dose show noisy, denoised, clean and the error, plus a zoom.
    clean = data["clean"][a.example].astype(np.float32)
    show = [doses[0], doses[-1]]
    fig, ax = plt.subplots(2 * len(show), 4, figsize=(15, 7.6 * len(show)))
    cy, cx, s = clean.shape[0] // 2 - 40, clean.shape[1] // 2 - 40, 100   # zoom box near the centre
    for r, d in enumerate(show):
        noisy, pred = preds[d]
        imgs = [noisy, pred, clean, np.abs(pred - clean) * M.HU_PER_UNIT]
        titles = [f"noisy input, I0={d}", "network output", "clean target", "|output - clean| (HU)"]
        for c, (im, t) in enumerate(zip(imgs, titles)):
            for zr, crop in ((2 * r, (slice(None), slice(None))), (2 * r + 1, (slice(cy, cy + s), slice(cx, cx + s)))):
                axx = ax[zr, c]
                if c == 3:
                    axx.imshow(im[crop], cmap="magma", vmin=0, vmax=100)
                else:
                    axx.imshow(im[crop], cmap="gray", vmin=0.0, vmax=0.45)
                axx.set_title(t + (" (zoom)" if zr % 2 else ""), fontsize=10)
                axx.axis("off")
    fig.suptitle(f"{run.name}: test slice {a.example}", fontsize=13)
    fig.tight_layout()
    fig.savefig(run / "test_examples.png", dpi=90)
    print(f"Saved {run / 'test_metrics.md'} and {run / 'test_examples.png'}")


if __name__ == "__main__":
    main()
