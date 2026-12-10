r"""Fine-tune a trained model on real Mayo low/full-dose pairs.

Patients from data\mayo_ft (last one for validation); test patients are never used.
Same loss as the starting model; sigma(x) = local RMS of (low - full). Resumable.

    python scripts\finetune_mayo.py --init runs\lowdose_mse --name ft_lowdose_mse
"""
import argparse
import csv
import json
import time
from pathlib import Path

import _paths
import numpy as np
import torch
from scipy.ndimage import gaussian_filter
from torch.utils.data import DataLoader

from ldct import dataset as DS
from ldct import losses as L
from ldct import metrics as M
from ldct.model import build_model
import mayo_eval as ME


def build_cache(root, per_patient, cache):
    if cache.exists():
        return dict(np.load(cache))
    full, low, sig, pid = [], [], [], []
    for p in sorted(x for x in Path(root).iterdir() if x.is_dir()):
        f, l = ME.read_series(p / "full"), ME.read_series(p / "low")
        zs = sorted(set(f) & set(l))
        zs = [zs[i] for i in np.linspace(0, len(zs) - 1, min(per_patient, len(zs))).round().astype(int)]
        for z in zs:
            d = (l[z] - f[z]).astype(np.float64)
            full.append(f[z]); low.append(l[z]); pid.append(p.name)
            sig.append(np.sqrt(gaussian_filter(d * d, 5.0)).astype(np.float32))
        print(f"{p.name}: {len(zs)} slices", flush=True)
    out = {"full": np.stack(full).astype(np.float16), "low": np.stack(low).astype(np.float16),
           "sig": np.stack(sig).astype(np.float16), "pid": np.array(pid)}
    np.savez(cache, **out)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", required=True)
    ap.add_argument("--name", required=True)
    ap.add_argument("--data", default=str(_paths.ROOT / "data" / "mayo_ft"))
    ap.add_argument("--per-patient", type=int, default=80)
    ap.add_argument("--epochs", type=int, default=10)
    ap.add_argument("--patches", type=int, default=4000)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--seed", type=int, default=0)
    a = ap.parse_args()
    torch.manual_seed(a.seed); torch.set_num_threads(a.threads)
    dev = torch.device("cpu")

    init = Path(a.init)
    icfg = json.loads((init / "config.json").read_text())
    data = build_cache(a.data, a.per_patient, Path(a.data) / f"cache_{a.per_patient}.npz")
    vp = sorted(set(data["pid"]))[-1]
    tr, va = data["pid"] != vp, data["pid"] == vp
    train = {"clean": data["full"][tr], "noisy": {0: data["low"][tr]}, "map": {0: data["sig"][tr]}}
    vfull, vlow = data["full"][va][::4].astype(np.float32), data["low"][va][::4].astype(np.float32)
    ds = DS.PatchDataset(train, [0], 64, a.patches, seed=a.seed)
    dl = DataLoader(ds, batch_size=a.batch, drop_last=True)

    ck0 = torch.load(init / "best.pt", map_location=dev)
    model = build_model(ck0["config"]); model.load_state_dict(ck0["model"])
    loss_fn = L.get_loss(icfg["loss"], lam=icfg["lam"], lam2=icfg["lam2"], c=icfg["c"],
                         sigma_ref=float(np.median(data["sig"][tr][data["full"][tr] > 0.15].astype(np.float32))),
                         smooth_px=icfg.get("smooth_px", 1.0))
    opt = torch.optim.Adam(model.parameters(), lr=a.lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=a.epochs * len(dl))
    out = Path("runs") / a.name; out.mkdir(parents=True, exist_ok=True)
    (out / "config.json").write_text(json.dumps({**icfg, "finetune": vars(a), "train_patients": sorted(set(data["pid"][tr])),
                                                 "val_patient": vp}, indent=2))

    @torch.no_grad()
    def val_psnr():
        model.eval()
        r = float(np.mean([M.image_metrics(model(torch.from_numpy(x)[None, None])[0, 0].numpy(), y)["psnr"] for x, y in zip(vlow, vfull)]))
        model.train(); return r

    best, start, ckp = val_psnr(), 1, out / "checkpoint.pt"
    print(f"start: val PSNR on {vp} = {best:.2f} (before fine-tuning)", flush=True)
    torch.save({"model": model.state_dict(), "config": model.config, "epoch": 0}, out / "best.pt") if not ckp.exists() else None
    if ckp.exists():
        ck = torch.load(ckp, map_location=dev, weights_only=False)
        model.load_state_dict(ck["model"]); opt.load_state_dict(ck["opt"]); sched.load_state_dict(ck["sched"])
        best, start = ck["best"], ck["epoch"] + 1
        torch.set_rng_state(ck["torch_rng"]); ds.rng.bit_generator.state = ck["data_rng"]
        if start > a.epochs:
            print("Fine-tuning already finished."); return
        print(f"RESUMING at epoch {start}", flush=True)
    model.train()
    for ep in range(start, a.epochs + 1):
        t = time.time(); tot = 0.0; nb = 0
        for noisy, clean, sigma in dl:
            loss = loss_fn(model(noisy), clean, noisy, sigma)["total"]
            opt.zero_grad(set_to_none=True); loss.backward(); opt.step(); sched.step()
            tot += loss.item(); nb += 1
        v = val_psnr(); mark = ""
        if v > best:
            best = v; mark = "  *best"
            torch.save({"model": model.state_dict(), "config": model.config, "epoch": ep}, out / "best.pt")
        tmp = out / "checkpoint.tmp"
        torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(), "epoch": ep,
                    "best": best, "torch_rng": torch.get_rng_state(), "data_rng": ds.rng.bit_generator.state}, tmp)
        tmp.replace(ckp)
        print(f"ft epoch {ep}/{a.epochs} loss {tot / nb:.3e} val PSNR {v:.2f} ({time.time() - t:.0f}s){mark}", flush=True)
    print(f"Done. {out / 'best.pt'}")


if __name__ == "__main__":
    main()
