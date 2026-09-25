"""DepthSampler — variable R sampling for randomized training depth.

Samples the number of loop iterations R from configurable distributions:
- Log-normal(μ, σ): heavy-tailed, mean ≈ exp(μ + σ²/2)
- Log-normal + Poisson(λ): floor the sample at a Poisson random variable
- Uniform: when μ and σ are None, sample uniformly from [min_r, max_r]

This enables training with variable loop depth, which acts as a form
of stochastic depth regularisation — each batch sees a different R,
preventing the network from overfitting to a fixed iteration count.

Usage::

    sampler = DepthSampler(mu=3.0, sigma=0.5, lam=5)
    r = sampler.sample(min_r=2, max_r=64)  # -> int in [2, 64]
"""
from __future__ import annotations

import numpy as np
import torch
import torch.distributions as dist
from typing import Optional


class DepthSampler:
    """Sample loop iteration count R from a configurable distribution.

    Args:
        mu: Log-normal mean parameter (log-space mean). If None, uses
            uniform sampling. Default 3.0 gives mean R ≈ 20.
        sigma: Log-normal standard deviation parameter (log-space std).
            Default 0.5 controls tail heaviness.
        lam: Poisson rate parameter. The raw log-normal sample is floored
            at Poisson(lam). If None, use pure log-normal (no Poisson floor).
            Default 5.
        device: torch device for uniform sampling. Default 'cpu'.

    Distribution properties (default mu=3.0, sigma=0.5, lam=5):
        - log-normal sample: mean ≈ exp(3.0 + 0.5²/2) ≈ 21.5
        - With Poisson(5) floor, the effective range is [5, ~100] before clamping
        - After clamping to [2, 64]: mean ≈ 20, with mass in [5, 64]
    """

    def __init__(
        self,
        mu: Optional[float] = 3.0,
        sigma: Optional[float] = 0.5,
        lam: Optional[int] = 5,
        device: str = "cpu",
    ) -> None:
        self.mu = mu
        self.sigma = sigma
        self.lam = lam
        self.device = torch.device(device)

        # Deterministic numpy RNG seeded from torch's seed for reproducibility
        self._np_rng = np.random.Generator(
            np.random.PCG64(torch.initial_seed())
        )

        # For log-normal mode, pre-create the distribution
        if mu is not None and sigma is not None:
            self._lognorm = dist.LogNormal(
                torch.tensor(mu, device=self.device),
                torch.tensor(sigma, device=self.device),
            )

    def sample(self, min_r: int = 2, max_r: int = 64) -> int:
        """Sample a valid loop count R.

        Args:
            min_r: Minimum allowed R value. Default 2.
            max_r: Maximum allowed R value. Default 64.

        Returns:
            An integer R in [min_r, max_r].
        """
        if self.mu is None or self.sigma is None:
            # Uniform sampling from [min_r, max_r]
            r = torch.randint(min_r, max_r + 1, (), device=self.device).item()
        else:
            # Sample from log-normal
            raw = self._lognorm.sample().item()
            r = int(round(raw))

            # Apply Poisson floor if configured
            # Use numpy since torch.poisson is not available for Long on CPU
            if self.lam is not None:
                poisson_sample = int(self._np_rng.poisson(self.lam))
                r = max(r, poisson_sample)

        # Clamp to [min_r, max_r]
        r = max(min_r, min(r, max_r))
        return r

    def __repr__(self) -> str:
        if self.mu is not None and self.sigma is not None:
            mean_r = (self.mu + self.sigma ** 2 / 2)
            return (
                f"DepthSampler(mu={self.mu}, sigma={self.sigma}, "
                f"lam={self.lam}, log_norm_mean≈{mean_r:.1f}, "
                f"device={self.device})"
            )
        return f"DepthSampler(mu=None, sigma=None, lam={self.lam}, uniform, device={self.device})"
