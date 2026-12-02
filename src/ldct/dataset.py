"""Training data from the simulated files sim/train.npz, sim/val.npz, sim/test.npz.

Each file holds, per slice: clean_fbp (the training target), noisy_<I0> and
map_<I0> (noise std map) for each dose. Everything is loaded into memory once
(float16, a few hundred MB) and cut into random patches on the fly.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import torch
from torch.utils.data import Dataset


def load_info(sim_dir) -> dict:
    return json.loads((Path(sim_dir) / "info.json").read_text())


def load_split(sim_dir, split: str, doses, max_slices: int | None = None) -> dict:
    """Return {'clean': (N,H,W), 'noisy': {I0: (N,H,W)}, 'map': {I0: (N,H,W)}, 'slice_index': (N,)}."""
    z = np.load(Path(sim_dir) / f"{split}.npz")
    sl = slice(None, max_slices)
    return {
        "clean": z["clean_fbp"][sl],
        "noisy": {d: z[f"noisy_{d}"][sl] for d in doses},
        "map": {d: z[f"map_{d}"][sl] for d in doses},
        "slice_index": z["slice_index"][sl],
    }


class PatchDataset(Dataset):
    """Random patches: (noisy, clean, noise_map), each a (1, P, P) float32 tensor.

    Every item picks a random slice, a random TRAINING dose and a random
    position, then a random flip/rotation (the anatomy can appear in any
    orientation, so this gives 8x more variety for free). Patches that are
    almost all air outside the body are re-drawn, since they teach nothing.
    """

    def __init__(self, data: dict, doses, patch: int = 64, n_items: int = 8000, seed: int = 0):
        self.d, self.doses, self.p, self.n = data, list(doses), patch, n_items
        self.rng = np.random.default_rng(seed)
        self.n_slices, self.h, self.w = data["clean"].shape

    def __len__(self):
        return self.n

    def __getitem__(self, _):
        r, p = self.rng, self.p
        for _try in range(10):
            i = r.integers(self.n_slices)
            y, x = r.integers(self.h - p + 1), r.integers(self.w - p + 1)
            clean = self.d["clean"][i, y:y + p, x:x + p]
            if clean.mean() > 0.05:      # mostly body tissue, not air
                break
        dose = self.doses[r.integers(len(self.doses))]
        stack = np.stack([self.d["noisy"][dose][i, y:y + p, x:x + p], clean,
                          self.d["map"][dose][i, y:y + p, x:x + p]]).astype(np.float32)
        k = r.integers(4)
        stack = np.rot90(stack, k, axes=(1, 2))
        if r.integers(2):
            stack = stack[:, :, ::-1]
        t = torch.from_numpy(np.ascontiguousarray(stack))
        return t[0:1], t[1:2], t[2:3]


def worker_init(worker_id: int):
    """Give each DataLoader worker its own random stream."""
    info = torch.utils.data.get_worker_info()
    info.dataset.rng = np.random.default_rng(1000 + worker_id + int(torch.initial_seed() % 10000))
