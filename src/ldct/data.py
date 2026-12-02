"""Loading clean CT slices (LoDoPaB-CT ground truth) or a stand-in phantom."""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

import numpy as np

from .physics import IMG_SIZE


def find_sources(data_dir) -> list:
    """Find ground-truth HDF5 files, either extracted or still inside a .zip."""
    data_dir = Path(data_dir)
    sources = []
    for z in sorted(data_dir.rglob("ground_truth_test*.zip")):
        with zipfile.ZipFile(z) as zf:
            names = sorted(n for n in zf.namelist() if n.lower().endswith((".hdf5", ".h5")))
        sources += [("zip", z, n) for n in names]
    if not sources:
        sources = [("file", p, None) for p in sorted(data_dir.rglob("ground_truth_test*.hdf5"))]
    return sources


def _read_source(src) -> np.ndarray:
    import h5py
    kind, path, member = src
    if kind == "zip":
        with zipfile.ZipFile(path) as zf:
            raw = zf.read(member)
        f = h5py.File(io.BytesIO(raw), "r")
    else:
        f = h5py.File(path, "r")
    with f:
        return np.asarray(f["data"], dtype=np.float32)


def load_slices(data_dir, max_slices: int | None = None, indices=None) -> np.ndarray:
    """Return clean slices as float32 array (N, 362, 362), values ~0..1.

    `indices` (optional) are global slice numbers (file order, then slice order).
    """
    sources = find_sources(data_dir)
    if not sources:
        raise FileNotFoundError(
            f"No ground_truth_test*.zip or *.hdf5 found under {data_dir}. "
            "Download ground_truth_test.zip from https://zenodo.org/records/3384092")
    out, offset = [], 0
    wanted = None if indices is None else sorted(set(int(i) for i in indices))
    for src in sources:
        if wanted is not None and offset > wanted[-1]:
            break
        arr = _read_source(src)
        n = arr.shape[0]
        if wanted is None:
            out.append(arr)
        else:
            sel = [i - offset for i in wanted if offset <= i < offset + n]
            if sel:
                out.append(arr[sel])
        offset += n
        if wanted is None and max_slices is not None and sum(a.shape[0] for a in out) >= max_slices:
            break
    x = np.concatenate(out, axis=0) if out else np.zeros((0, IMG_SIZE, IMG_SIZE), np.float32)
    return x[:max_slices] if max_slices is not None else x


def count_slices(data_dir) -> int:
    return sum(_read_source(s).shape[0] for s in find_sources(data_dir))


def phantom_slice(seed: int = 0) -> np.ndarray:
    """Stand-in test image (Shepp-Logan + a few small faint 'nodules').

    ONLY for testing the code when the real dataset is not available.
    """
    from skimage.data import shepp_logan_phantom
    from skimage.transform import resize
    rng = np.random.default_rng(seed)
    p = resize(shepp_logan_phantom(), (IMG_SIZE, IMG_SIZE), anti_aliasing=True).astype(np.float32)
    x = np.clip(p, 0, 1) * 0.35
    yy, xx = np.mgrid[:IMG_SIZE, :IMG_SIZE]
    for _ in range(4):
        cy, cx = rng.integers(120, 240, size=2)
        r = rng.integers(3, 6)
        x[(yy - cy) ** 2 + (xx - cx) ** 2 <= r * r] += 0.03
    return x
