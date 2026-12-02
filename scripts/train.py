r"""Phase 3: train the denoising network.

Trains on random 64x64 patches from sim\train.npz at the TRAINING doses only
(125000 and 31250); 62500 and 15625 stay unseen until evaluation. After every
epoch it checks PSNR on full validation slices and keeps the best model.

Usage (from D:\pinn):
    python scripts\train.py --name mse_tiny --epochs 2 --patches 2000 --train-slices 20   # quick test
    python scripts\train.py --name mse_baseline                                           # full run
The same command works on a GPU machine (e.g. Kaggle); it picks the GPU automatically.

Output in runs\<name>\: best.pt, last.pt, log.csv, config.json, checkpoint.pt

Resuming: after EVERY epoch the full training state (weights, optimizer, learning-rate
schedule, epoch, best score, random-number states) is saved to checkpoint.pt. If the
laptop switches off, just run the SAME command again: it continues from the last
finished epoch (only the epoch that was in progress is lost). Use --fresh to start over.
A finished run is not retrained; it just reports that it is done.
"""
import argparse
import csv
import json
import time
from pathlib import Path

import _paths
import numpy as np
import torch
from torch.utils.data import DataLoader

from ldct import dataset as DS
from ldct import losses as L
from ldct import metrics as M
from ldct.model import DnCNN, n_params, pick_device


@torch.no_grad()
def validate(model, val, doses, device) -> dict:
    model.eval()
    out = {}
    for d in doses:
        ps = []
        for i in range(len(val["clean"])):
            x = torch.from_numpy(val["noisy"][d][i].astype(np.float32))[None, None].to(device)
            pred = model(x)[0, 0].cpu().numpy()
            ps.append(M.image_metrics(pred, val["clean"][i])["psnr"])
        out[d] = float(np.mean(ps))
    model.train()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="mse_baseline")
    ap.add_argument("--loss", default="mse", help="mse, wmse, tv, pm_fixed, pm_noise, pm_noise_res, edge, edge_fixed, pm_edge")
    ap.add_argument("--lam", type=float, default=0.0, help="weight of the extra loss term (tv / pm_*)")
    ap.add_argument("--lam2", type=float, default=0.0, help="weight of the edge-fidelity term (pm_edge)")
    ap.add_argument("--c", type=float, default=1.0, help="PM edge threshold kappa = c * noise std")
    ap.add_argument("--smooth-px", type=float, default=1.0, help="blur (pixels) before the PM gradient")
    ap.add_argument("--sim-dir", default=str(_paths.ROOT / "sim"))
    ap.add_argument("--runs-dir", default=str(_paths.ROOT / "runs"))
    ap.add_argument("--epochs", type=int, default=30)
    ap.add_argument("--patches", type=int, default=8000, help="random patches per epoch")
    ap.add_argument("--patch-size", type=int, default=64)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--depth", type=int, default=10)
    ap.add_argument("--channels", type=int, default=48)
    ap.add_argument("--train-slices", type=int, default=None, help="use only the first N training slices")
    ap.add_argument("--val-slices", type=int, default=10)
    ap.add_argument("--workers", type=int, default=0, help="DataLoader processes (0 is fine on a laptop)")
    ap.add_argument("--threads", type=int, default=4, help="CPU threads for PyTorch")
    ap.add_argument("--device", default="auto", help="auto, cpu or cuda")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--fresh", action="store_true",
                    help="ignore a saved checkpoint and start this run from epoch 1")
    a = ap.parse_args()

    torch.manual_seed(a.seed)
    torch.set_num_threads(a.threads)
    device = pick_device(a.device)
    info = DS.load_info(a.sim_dir)
    train_doses, all_doses = info["train_doses"], info["doses"]

    train = DS.load_split(a.sim_dir, "train", train_doses, a.train_slices)
    val = DS.load_split(a.sim_dir, "val", all_doses, a.val_slices)
    ds = DS.PatchDataset(train, train_doses, a.patch_size, a.patches, seed=a.seed)
    dl = DataLoader(ds, batch_size=a.batch, num_workers=a.workers,
                    worker_init_fn=DS.worker_init if a.workers else None, drop_last=True)

    # Typical noise level of the training data (median of the noise maps inside the body),
    # used by wmse and pm_fixed, and as a floor for pm_noise.
    body = train["clean"] > 0.15
    sigma_ref = float(np.median(np.concatenate([train["map"][d][body].astype(np.float32) for d in train_doses])))
    model = DnCNN(a.depth, a.channels).to(device)
    loss_fn = L.get_loss(a.loss, lam=a.lam, lam2=a.lam2, c=a.c, sigma_ref=sigma_ref, smooth_px=a.smooth_px)
    opt = torch.optim.Adam(model.parameters(), lr=a.lr)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=a.epochs * len(dl))

    out = Path(a.runs_dir) / a.name
    out.mkdir(parents=True, exist_ok=True)
    cfg = {**vars(a), "device": str(device), "n_params": n_params(model),
           "train_doses": train_doses, "all_doses": all_doses, "model": model.config,
           "n_train_slices": int(len(train["clean"])), "sigma_ref": sigma_ref}
    (out / "config.json").write_text(json.dumps(cfg, indent=2))
    print(f"device={device}  weights={n_params(model):,}  train slices={len(train['clean'])}  "
          f"val slices={len(val['clean'])}  batches/epoch={len(dl)}  loss={a.loss} lam={a.lam} lam2={a.lam2} c={a.c}  "
          f"sigma_ref={sigma_ref:.5f} ({sigma_ref * M.HU_PER_UNIT:.1f} HU)", flush=True)

    base = validate(torch.nn.Identity(), val, all_doses, device)   # PSNR of the noisy input itself
    print("noisy input PSNR on val: " + "  ".join(f"{d}:{v:.2f}" for d, v in base.items()), flush=True)

    best, t0, start = -1e9, time.time(), 1
    ck_path = out / "checkpoint.pt"
    if ck_path.exists() and not a.fresh:
        ck = torch.load(ck_path, map_location=device, weights_only=False)
        model.load_state_dict(ck["model"]); opt.load_state_dict(ck["opt"]); sched.load_state_dict(ck["sched"])
        best, start = ck["best"], ck["epoch"] + 1
        torch.set_rng_state(ck["torch_rng"]); ds.rng.bit_generator.state = ck["data_rng"]
        if start > a.epochs:
            print(f"Run already finished ({ck['epoch']} epochs). Best model: {out / 'best.pt'}")
            return
        print(f"RESUMING from checkpoint: epoch {ck['epoch']} done, continuing at epoch {start}", flush=True)
    log_f = open(out / "log.csv", "a" if start > 1 else "w", newline="")
    log = csv.writer(log_f)
    if start == 1:
        log.writerow(["epoch", "train_loss", "train_mse", "train_reg", "lr", "seconds"] + [f"val_psnr_{d}" for d in all_doses])
    for ep in range(start, a.epochs + 1):
        te, tot, tmse, treg, nb = time.time(), 0.0, 0.0, 0.0, 0
        for noisy, clean, sigma in dl:
            noisy, clean, sigma = noisy.to(device), clean.to(device), sigma.to(device)
            terms = loss_fn(model(noisy), clean, noisy, sigma)
            loss = terms["total"]
            opt.zero_grad(set_to_none=True)
            loss.backward()
            opt.step()
            sched.step()
            tot += loss.item(); tmse += float(terms["mse"].detach()); treg += float(terms.get("reg", torch.zeros(())).detach()); nb += 1
        v = validate(model, val, all_doses, device)
        score = float(np.mean([v[d] for d in train_doses]))   # select on TRAINING doses only
        torch.save({"model": model.state_dict(), "config": model.config, "epoch": ep}, out / "last.pt")
        mark = ""
        if score > best:
            best = score
            torch.save({"model": model.state_dict(), "config": model.config, "epoch": ep}, out / "best.pt")
            mark = "  *best"
        lr = opt.param_groups[0]["lr"]
        log.writerow([ep, f"{tot / nb:.6g}", f"{tmse / nb:.6g}", f"{treg / nb:.6g}", f"{lr:.3g}", f"{time.time() - te:.0f}"] + [f"{v[d]:.3f}" for d in all_doses])
        log_f.flush()
        # Full training state for resuming; written to a temp file first so a power cut
        # during saving cannot leave a broken checkpoint.
        tmp = out / "checkpoint.tmp"
        torch.save({"model": model.state_dict(), "opt": opt.state_dict(), "sched": sched.state_dict(),
                    "epoch": ep, "best": best, "torch_rng": torch.get_rng_state(),
                    "data_rng": ds.rng.bit_generator.state}, tmp)
        tmp.replace(ck_path)
        print(f"epoch {ep:3d}/{a.epochs}  loss {tot / nb:.3e} (mse {tmse / nb:.3e}, reg {treg / nb:.3e})  val PSNR " +
              "  ".join(f"{d}:{v[d]:.2f}" for d in all_doses) +
              f"  ({time.time() - te:.0f}s, total {(time.time() - t0) / 60:.1f} min){mark}", flush=True)
    log_f.close()
    print(f"Done. Best model: {out / 'best.pt'}")


if __name__ == "__main__":
    main()
