# Explainer

## The project in short
Low-dose CT scans are noisy because few X-ray photons reach the detector, and that
noise follows Poisson statistics. Standard denoisers blur small structures like early
nodules. I train a small network with an extra physics-based loss, an anisotropic
diffusion (Perona-Malik) term whose edge threshold is calculated from the photon
noise at each pixel, so the network smooths noise but keeps anything bigger than the noise.

## Key ideas in plain words
- **CT image:** a map of how strongly each spot absorbs X-rays.
- **Sinogram:** the raw detector data before the image exists (X-ray measurements from every angle).
- **Beer-Lambert law:** photons that reach the detector = photons sent x exp(-total absorption along the path).
- **Poisson noise:** counting photons is random. If you expect N photons, you get N plus or minus sqrt(N).
  So **relative noise = 1/sqrt(N)**: fewer photons, relatively noisier.
- **Dose (I0):** photons sent per ray. Half the dose gives 1.41x the noise. A quarter gives 2x.
- **FBP (filtered back-projection):** the standard recipe that turns a sinogram into an image.
- **Noise map sigma(x):** the noise size at each pixel. It is higher where X-rays pass through more tissue.
- **Perona-Malik diffusion:** smoothing that stops at edges. A threshold kappa decides if a brightness jump is noise (smooth) or an edge (keep).
- **My twist:** kappa(x) = c * sigma(x), so the threshold comes from physics, not a guess.
- **Loss:** the "teacher's score". Mine = data part (match the normal-dose scan) + physics part (the PDE energy).
- **Patient-level split:** all slices of one patient go to the same group, otherwise testing is secretly easy (data leakage).

## What the code does
| File | Job |
|---|---|
| `physics.py` | clean image -> sinogram -> Beer-Lambert + Poisson noise -> FBP -> noisy image; plus the noise map |
| `data.py` | reads LoDoPaB ground-truth slices straight from the zip |
| `check_data.py` | opens the data, prints sizes, saves a picture |
| `make_split.py` | splits patients 40/10/10 and checks no patient is in two groups |
| `demo_simulator.py` | simulates 4 doses and checks that noise follows 1/sqrt(dose) |
| `simulate_dataset.py` | simulates many slices once and saves them as compressed files so training is fast |
| `test_physics.py` | 4 automatic checks of the physics |
