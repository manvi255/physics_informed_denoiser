"""Denoising networks: DnCNN (default) and RED-CNN.

DnCNN (Zhang et al. 2017) predicts the noise and subtracts it from the input.
10 layers, 48 channels, 167,569 weights; the same network is used for every loss.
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


class REDCNN(nn.Module):
    """RED-CNN (Chen et al. 2017): 5 conv + 5 transposed conv layers (5x5), shortcuts
    from the input, conv2 and conv4. The paper uses 96 channels; I use 48 on CPU."""

    def __init__(self, channels: int = 96):
        super().__init__()
        c = channels
        self.enc = nn.ModuleList([nn.Conv2d(1, c, 5)] + [nn.Conv2d(c, c, 5) for _ in range(4)])
        self.dec = nn.ModuleList([nn.ConvTranspose2d(c, c, 5) for _ in range(4)] + [nn.ConvTranspose2d(c, 1, 5)])
        self.relu = nn.ReLU()
        self.config = {"arch": "redcnn", "channels": channels}

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        r1 = x
        h = self.relu(self.enc[0](x))
        h = self.relu(self.enc[1](h)); r2 = h
        h = self.relu(self.enc[2](h))
        h = self.relu(self.enc[3](h)); r3 = h
        h = self.relu(self.enc[4](h))
        h = self.dec[0](h) + r3
        h = self.dec[1](self.relu(h))
        h = self.relu(self.dec[2](self.relu(h))) + r2
        h = self.dec[3](self.relu(h))
        return self.dec[4](self.relu(h)) + r1


def build_model(config: dict) -> nn.Module:
    """Rebuild a model from its checkpoint config (no 'arch' = DnCNN)."""
    cfg = dict(config)
    if cfg.pop("arch", "dncnn") == "redcnn":
        return REDCNN(**cfg)
    return DnCNN(**cfg)


def n_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)


def pick_device(name: str = "auto") -> torch.device:
    """'auto' = GPU if available, else CPU."""
    if name == "auto":
        name = "cuda" if torch.cuda.is_available() else "cpu"
    return torch.device(name)
