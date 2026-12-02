"""Small denoising CNN (DnCNN-style residual network).

The network looks at the noisy image and predicts the NOISE; the clean image is
noisy - predicted_noise. Predicting the (small, zero-mean) noise is easier to
learn than predicting the whole image (Zhang et al. 2017, "DnCNN").

Default size: 10 conv layers, 48 channels -> 167,569 weights, small enough
to train on a laptop CPU. The same model is used with every loss, so loss
comparisons in Phase 4 are fair.
"""
from __future__ import annotations

import torch
from torch import nn


class DnCNN(nn.Module):
    def __init__(self, depth: int = 10, channels: int = 48, in_ch: int = 1):
        super().__init__()
        layers = [nn.Conv2d(in_ch, channels, 3, padding=1), nn.ReLU(inplace=True)]
        for _ in range(depth - 2):
            layers += [nn.Conv2d(channels, channels, 3, padding=1, bias=False),
                       nn.BatchNorm2d(channels), nn.ReLU(inplace=True)]
        layers += [nn.Conv2d(channels, 1, 3, padding=1)]
        self.body = nn.Sequential(*layers)
        self.config = {"depth": depth, "channels": channels, "in_ch": in_ch}

    def forward(self, noisy: torch.Tensor) -> torch.Tensor:
        return noisy - self.body(noisy)


def n_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def pick_device(name: str = "auto") -> torch.device:
    """'auto' uses an NVIDIA GPU if PyTorch can see one, otherwise the CPU."""
    if name == "auto":
        name = "cuda" if torch.cuda.is_available() else "cpu"
    return torch.device(name)
