"""Simplified parallel-beam CT physics: clean image -> low-dose noisy image.

Pipeline (this is the part to explain in an interview):

  1. Image x (values 0..1) is a *normalised attenuation* map. Value 1.0 means
     the largest attenuation in the dataset (MU_MAX, ~3071 HU).
  2. Forward projection (Radon transform) gives line integrals p = sum of
     attenuation along each X-ray path -> the "sinogram".
  3. Beer-Lambert law: the expected number of photons reaching a detector is
         N = I0 * exp(-p)          (I0 = photons sent per ray = the "dose")
  4. Photon counting is random: the measured count is Poisson(N).
     Fewer photons (small I0) -> relatively more noise ("quantum mottle").
  5. Take -log(count / I0) to get a noisy sinogram, then reconstruct with
     filtered back-projection (FBP) to get the noisy low-dose image.

Constants follow the LoDoPaB-CT paper (Leuschner et al., 2019): 362x362 images
covering about 0.26 m, mu_max = 81.36 / m. Pixel size is derived from that
geometry, so it is approximate. Simplifications: parallel beam, no detector
electronic noise, no beam hardening, fewer angles than LoDoPaB (speed). Doses are set relative to a routine dose of
1e6 photons per ray (see DOSE_FRACTIONS); LoDoPaB's I0=4096 gives ~500 HU of noise.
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
    """Beer-Lambert + Poisson photon counting -> noisy sinogram.

    A count of 0 (photon starvation) would give log(0), so it is replaced by
    `min_count`, the same trick the LoDoPaB paper uses.
    """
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
    """Per-pixel noise standard deviation sigma(x) at dose i0.

    Idea: two independent noisy copies r1, r2 of the same scan share the same
    anatomy but have different noise. d = (r1 - r2)/sqrt(2) is pure noise with
    the same variance as one copy. Local RMS of d (blurred squared noise, then
    square root) is the noise std at each pixel. This map is what sets the
    Perona-Malik edge threshold kappa(x) = c * sigma(x) in my loss.
    """
    r1 = fbp(add_poisson_noise(sino_clean, i0, rng), angles, size)
    r2 = fbp(add_poisson_noise(sino_clean, i0, rng), angles, size)
    d = (r1.astype(np.float64) - r2.astype(np.float64)) / np.sqrt(2.0)
    return np.sqrt(gaussian_filter(d * d, blur_sigma)).astype(np.float32)
