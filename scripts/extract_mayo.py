"""Unzip data/mayo_raw/<pid>_<full|low>.zip. TEST patients -> data/mayo/<pid>/<kind>/,
fine-tuning patients -> data/mayo_ft/<pid>/<kind>/ (never mixed). Skips finished ones."""
import zipfile
from pathlib import Path
import _paths
TEST = {"C002", "C004", "C012", "C016", "C021", "C027"}
raw = _paths.ROOT / "data" / "mayo_raw"
for z in sorted(raw.glob("*.zip")):
    pid, kind = z.stem.split("_")
    dst = _paths.ROOT / "data" / ("mayo" if pid in TEST else "mayo_ft") / pid / kind
    if dst.exists() and any(dst.iterdir()):
        continue
    dst.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(z) as f:
        for m in f.infolist():
            if not m.is_dir():
                (dst / Path(m.filename).name).write_bytes(f.read(m))
    print(f"{pid} {kind}: {len(list(dst.iterdir()))} files -> {dst.parent.parent.name}", flush=True)
