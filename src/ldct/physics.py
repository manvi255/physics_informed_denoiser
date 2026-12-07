"""CT physics simulator: clean slice -> low-dose noisy slice.

1. Pixel values (0..1) are attenuation; 1.0 = MU_MAX (~3071 HU).
2. Radon transform -> sinogram of line integrals p.
3. Beer-Lambert: expected photons N = I0 * exp(-p), I0 = dose.
4. Poisson photon counting.
5. -log(counts / I0), then FBP -> noisy image.

Geometry from LoDoPaB-CT (Leuschner et al. 2019): 362x362, ~0.26 m field of view,
mu_max = 81.36 / m. Parallel beam, 360 angles, no electronic noise, no beam hardening.
"""
from __future__ import annotations

import numpy as np
from scipy.ndimage import gaussian_filter
from skimage.transform import iradon, radon

IMG_SIZE = 362
MU_MAX = 81.35858          # 1/m, attenuation that pixel value 1.0 stands for
FOV_M = 0.26               # field of view in metres (derived from the paper)
PIXEL_SIZE_M = FOV_M / IMG_SIZE
ATT_SCALE = MU_MAX * PIXEL_SIZE_M   # normalised value -> attenuation per pixel
N_ANGLES_DEFAULT = 360     # LoDoPaB uses 1000; 360 is ~3x faster on a CPU
FBP_FILTER = "hann"        # smooth clinical-style kernel; "ramp" is sharper but much noisier
I0_FULL = 1_000_000        # photons per ray of the reference routine dose
DOSE_FRACTIONS = (0.125, 0.0625, 0.03125, 0.015625)   # simulated doses, as fractions of I0_FULL


def make_angles(n_angles: int = N_ANGLES_DEFAULT) -> np.ndarray:
    return np.linspace(0.0, 180.0, n_angles, endpoint=False)


def forward_project(x: np.ndarray, angles: np.ndarray) -> np.ndarray:
    """Clean image (0..1) -> noise-free sinogram of line integrals p."""
    a = x.astype(np.float64) * ATT_SCALE
    return radon(a, theta=angles, circle=False)


def add_poisson_noise(sino: np.ndarray, i0: float, rng: np.random.Generator,
                      min_count: float = 0.1) -> np.ndarray:
    """Beer-Lambert + Poisson counts -> noisy sinogram. Zero counts -> min_count (as in LoDoPaB)."""
    expected = i0 * np.exp(-sino)
    counts = rng.poisson(expected).astype(np.float64)
    counts = np.maximum(counts, min_count)
    return -np.log(counts / i0)


def fbp(sino: np.ndarray, angles: np.ndarray, size: int = IMG_SIZE,
        filter_name: str = FBP_FILTER) -> np.ndarray:
    """Filtered back-projection: sinogram -> image in normalised units."""
    a_hat = iradon(sino, theta=angles, output_size=size,
                   filter_name=filter_name, circle=False)
    return (a_hat / ATT_SCALE).astype(np.float32)


def simulate_low_dose(x: np.ndarray, i0: float, angles: np.ndarray,
                      rng: np.random.Generator, sino_clean: np.ndarray | None = None):
    """Return the noisy low-dose reconstruction of image x at photon count i0."""
    if sino_clean is None:
        sino_clean = forward_project(x, angles)
    return fbp(add_poisson_noise(sino_clean, i0, rng), angles, x.shape[0])


def noise_std_map(sino_clean: np.ndarray, i0: float, angles: np.ndarray,
                  rng: np.random.Generator, blur_sigma: float = 5.0,
                  size: int = IMG_SIZE) -> np.ndarray:
    """Per-pixel noise std sigma(x) at dose i0.

    (r1 - r2) / sqrt(2) of two noisy copies is pure noise; its local RMS is sigma(x).
    Sets kappa(x) = c * sigma(x) in the loss.
    """
    r1 = fbp(add_poisson_noise(sino_clean, i0, rng), angles, size)
    r2 = fbp(add_poisson_noise(sino_clean, i0, rng), angles, size)
    d = (r1.astype(np.float64) - r2.astype(np.float64)) / np.sqrt(2.0)
    return np.sqrt(gaussian_filter(d * d, blur_sigma)).astype(np.float32)
