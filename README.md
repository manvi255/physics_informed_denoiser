# Physics-informed denoiser for low-dose CT

I'm training a small network to clean noisy low-dose CT scans with a loss that includes a **Perona-Malik anisotropic diffusion term whose edge threshold comes from the Poisson photon noise at each pixel**. The goal is to remove grain but keep small, faint structures such as early nodules.

The plan is in `PLAN.md`.

## Setup

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Data

Download `ground_truth_test.zip` and the test patient-id CSV from LoDoPaB-CT (https://zenodo.org/records/3384092) into `data\`. Don't unzip it; the scripts read the zip directly.

## Run

```
python scripts\check_data.py --data-dir data
python scripts\make_split.py --data-dir data
python scripts\simulate_dataset.py --data-dir data --n-train 200 --n-val 40 --n-test 60
python scripts\train.py --name mse_baseline
python scripts\train.py --name pm_edge --loss pm_edge --lam 0.2 --lam2 3 --c 2
python scripts\evaluate.py --run runs\pm_edge
```

Training saves a checkpoint every epoch. If it stops, run the same command again and it continues.
