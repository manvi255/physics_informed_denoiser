r"""Step 1: split patients (NOT slices) into train / validation / test.

Why by patient? Neighbouring slices of one patient look almost identical. If
slice 10 is in training and slice 11 in testing, the test is secretly easy
("data leakage"). So every patient goes to exactly one group.

Needs the CSV that lists the patient id of every slice. Download it from
https://zenodo.org/records/3384092 (a small file with "patient_ids" and "test"
in its name) and put it next to the zip in D:\pinn\data.

Usage:
    python scripts\make_split.py --data-dir data
"""
import argparse
import json
import re
from pathlib import Path

import _paths
import numpy as np

from ldct import data as D


def read_ids(csv_path: Path) -> np.ndarray:
    # Take every integer in the file, whether ids are one per line or comma separated.
    return np.array([int(v) for v in re.findall(r"-?\d+", csv_path.read_text())])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--ids-csv", default=None, help="patient id CSV (auto-detected if omitted)")
    ap.add_argument("--n-train", type=int, default=40)
    ap.add_argument("--n-val", type=int, default=10)
    ap.add_argument("--n-test", type=int, default=10)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=str(_paths.ROOT / "outputs" / "splits.json"))
    a = ap.parse_args()

    csv = Path(a.ids_csv) if a.ids_csv else None
    if csv is None:
        cands = [p for p in Path(a.data_dir).rglob("*.csv")
                 if "patient" in p.name.lower() and "test" in p.name.lower()]
        csv = cands[0] if cands else None
    if csv is None or not csv.exists():
        raise SystemExit(
            "Patient-id CSV not found. Download the small CSV with 'patient_ids' and 'test' "
            f"in its name from https://zenodo.org/records/3384092 into {a.data_dir}, "
            "or pass --ids-csv. I will not split by slice because that leaks data.")

    ids = read_ids(csv)
    n_slices = D.count_slices(a.data_dir)
    print(f"{len(ids)} ids in {csv.name}, {n_slices} slices in the data")
    # The last HDF5 file holds 128 rows but fewer real slices (3553 real of 3584 rows in
    # the test zip). Rows past the last id are padding and are ignored.
    pad = n_slices - len(ids)
    if pad < 0 or pad >= 128:
        raise SystemExit("Number of ids and slices differ, so the CSV does not match this data.")
    if pad:
        print(f"Ignoring {pad} padding rows at the end of the last data file.")

    patients = np.unique(ids)
    print(f"{len(patients)} patients")
    need = a.n_train + a.n_val + a.n_test
    if len(patients) < need:
        raise SystemExit(f"Need {need} patients but only {len(patients)} found. Lower --n-train etc.")
    rng = np.random.default_rng(a.seed)
    rng.shuffle(patients)
    groups = {
        "train": patients[: a.n_train],
        "val": patients[a.n_train: a.n_train + a.n_val],
        "test": patients[a.n_train + a.n_val: need],
    }
    out = {"seed": a.seed, "source_csv": csv.name}
    for name, pats in groups.items():
        sl = np.where(np.isin(ids, pats))[0]
        out[name] = {"patients": sorted(int(p) for p in pats), "slice_indices": sl.tolist()}
        print(f"{name:5s}: {len(pats):3d} patients, {len(sl):5d} slices")
    # Safety check: no patient appears in two groups
    sets = [set(out[g]["patients"]) for g in ("train", "val", "test")]
    assert not (sets[0] & sets[1] or sets[0] & sets[2] or sets[1] & sets[2]), "leak!"
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out))
    print(f"Saved {a.out}. No patient is in more than one group.")


if __name__ == "__main__":
    main()
