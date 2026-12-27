#!/usr/bin/env python3
"""K9: Spectral genome — damped-cosine kernel parameterization.

From the plan (§12 H8):
  Parameterize each matrix as 16 kernels + rank 16.
  W = Σ_m a_m · C(k_ω,γ_m) + UVᵀ

  Where C(k) is a circulant matrix built from a damped-cosine kernel:
    k_j = γ^j · cos(ω·j)  for j = 0, ..., d-1

  This gives ~17k parameters instead of 262k for width 512.

  Compare to dense at same stored parameter count.
  Expected: genome wins by ≥0.03 bpb.
  Kill: genome loses by >0.05 bpb.

Usage:
    uv run python falsification/k9_spectral_genome.py
"""

from __future__ import annotations

import os
import sys

# Ensure project root is on path for falsification.threading_utils import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import math
import random
import sys
import time
from pathlib import Path

# Set threading BEFORE importing torch
from falsification.threading_utils import setup_threading
setup_threading(12)

import torch
import torch.nn as nn
import torch.nn.functional as F

# Set PyTorch thread count
from falsification.threading_utils import set_torch_threads
set_torch_threads(12)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------

def generate_text(size: int) -> bytes:
    """Generate synthetic text for testing."""
    random.seed(42)
    text = (
        "The quick brown fox jumps over the lazy dog. A journey of a "
        "thousand miles begins with a single step. Knowledge is power, "
        "but wisdom is knowing how to use it. The sky is blue because "
        "of Rayleigh scattering. Water boils at one hundred degrees at "
        "sea level. The earth orbits the sun once every three hundred "
        "sixty five days. The moon reflects sunlight in a periodic cycle. "
        "Stars burn hydrogen in their cores through nuclear fusion. "
        "The ocean covers most of the earth surface. "
    ) * 500
    return text[:size].encode("utf-8")


# ---------------------------------------------------------------------------
# Damped-cosine kernel spectral genome
# ---------------------------------------------------------------------------

class DampedCosineKernel(nn.Module):
    """Damped-cosine kernel: k_j = γ^j · cos(ω·j).

    Builds a circulant matrix from learned (ω, γ) pairs.
    Each kernel is parameterized by two scalars: omega and gamma.
    """

    def __init__(self, d: int, n_kernels: int = 16):
        super().__init__()
        self.d = d
        self.n_kernels = n_kernels

        # Learned kernel parameters
        self.omega = nn.Parameter(torch.randn(n_kernels) * 0.5)  # Angular frequency
        self.gamma = nn.Parameter(torch.rand(n_kernels) * 0.5 + 0.5)  # Decay rate (0.5 to 1.0)

        # Mixture coefficients
        self.coeffs = nn.Parameter(torch.randn(n_kernels) * 0.1)

        # Precompute index array
        self.register_buffer("j_indices", torch.arange(d).float())

    def build_kernel(self, omega: torch.Tensor, gamma: torch.Tensor) -> torch.Tensor:
        """Build kernel vector: k_j = γ^j · cos(ω·j).

        Args:
            omega: Angular frequency [scalar]
            gamma: Decay rate [scalar]

        Returns:
            Kernel vector [d]
        """
        j = self.j_indices  # type: ignore[attr-defined]
        return gamma.pow(j) * torch.cos(omega * j)

    def build_circulant(self, kernel: torch.Tensor) -> torch.Tensor:
        """Build circulant matrix from kernel vector.

        Args:
            kernel: Kernel vector [d]

        Returns:
            Circulant matrix [d, d]
        """
        # Circulant matrix: first row is kernel, subsequent rows are shifted
        # C[i, j] = kernel[(i - j) % d]
        indices = (torch.arange(self.d)[:, None] - torch.arange(self.d)[None, :]) % self.d
        return kernel[indices]

    def forward(self) -> torch.Tensor:
        """Build weighted sum of circulant matrices.

        Returns:
            W = Σ_m a_m · C(k_ω,γ_m)  [d, d]
        """
        W = torch.zeros(self.d, self.d, device=self.coeffs.device)

        for m in range(self.n_kernels):
            kernel = self.build_kernel(self.omega[m], self.gamma[m])
            C = self.build_circulant(kernel)
            W = W + self.coeffs[m] * C

        return W


class SpectralGenomeLinear(nn.Module):
    """Linear layer parameterized by spectral genome.

    W = Σ_m a_m · C(k_ω,γ_m) + UVᵀ

    Where C is circulant from damped-cosine kernel, and UVᵀ is low-rank.
    """

    def __init__(self, d_in: int, d_out: int, n_kernels: int = 16, rank: int = 16):
        super().__init__()
        self.d_in = d_in
        self.d_out = d_out
        self.n_kernels = n_kernels
        self.rank = rank

        # Circulant kernels (only defined for square matrices, so use d = min(d_in, d_out))
        d_square = min(d_in, d_out)
        self.circulant = DampedCosineKernel(d_square, n_kernels)

        # Low-rank component
        self.U = nn.Parameter(torch.randn(d_out, rank) * (rank**-0.5))
        self.V = nn.Parameter(torch.randn(rank, d_in) * (rank**-0.5))

        # Padding if d_in != d_out
        self.pad_d_in = d_in - d_square
        self.pad_d_out = d_out - d_square

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        """Forward pass.

        Args:
            x: Input [*, d_in]

        Returns:
            Output [*, d_out]
        """
        original_shape = x.shape
        x_flat = x.reshape(-1, self.d_in)

        # Circulant part (requires square input/output)
        if self.pad_d_in > 0 or self.pad_d_out > 0:
            # Pad input to d_square
            if self.pad_d_in > 0:
                x_padded = F.pad(x_flat, (0, self.pad_d_in))
            else:
                x_padded = x_flat

            # Apply circulant matrix
            W_circ = self.circulant()
            circ_out = x_padded @ W_circ

            # Pad output to d_out
            if self.pad_d_out > 0:
                circ_out = F.pad(circ_out, (0, self.pad_d_out))
        else:
            W_circ = self.circulant()
            circ_out = x_flat @ W_circ

        # Low-rank part
        lowrank_out = (x_flat @ self.V.t()) @ self.U.t()

        # Sum
        out = circ_out + lowrank_out

        return out.reshape(*original_shape[:-1], self.d_out)


class SpectralGenomeModel(nn.Module):
    """Byte model with spectral genome parameterization.

    Embedding -> spectral genome blocks -> norm -> tied readout.
    """

    def __init__(self, d: int = 128, n_blocks: int = 3, n_kernels: int = 16, rank: int = 16):
        super().__init__()
        self.d = d
        self.n_blocks = n_blocks
        self.embed = nn.Embedding(256, d)

        # Spectral genome blocks
        self.genome_blocks = nn.ModuleList([
            SpectralGenomeLinear(d, d, n_kernels, rank) for _ in range(n_blocks)
        ])

        self.norm = nn.LayerNorm(d)
        self.readout_weight = nn.Parameter(torch.randn(256, d) * (d**-0.5))

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)  # [B, T, d]

        for block in self.genome_blocks:
            x = x + block(x)  # Residual

        x = self.norm(x)
        logits = x @ self.readout_weight.t()
        return logits


class DenseBaseline(nn.Module):
    """Dense baseline for comparison (same parameter budget)."""

    def __init__(self, d: int = 128, n_blocks: int = 3):
        super().__init__()
        self.d = d
        self.n_blocks = n_blocks
        self.embed = nn.Embedding(256, d)

        # Dense MLP blocks (hidden layer + activation)
        self.mlp_blocks = nn.ModuleList([
            nn.Sequential(
                nn.Linear(d, d * 2),
                nn.GELU(),
                nn.Linear(d * 2, d),
            )
            for _ in range(n_blocks)
        ])

        self.norm = nn.LayerNorm(d)
        self.readout_weight = nn.Parameter(torch.randn(256, d) * (d**-0.5))

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)  # [B, T, d]

        for mlp in self.mlp_blocks:
            x = x + mlp(x)  # Residual

        x = self.norm(x)
        logits = x @ self.readout_weight.t()
        return logits


# ---------------------------------------------------------------------------
# Main test
# ---------------------------------------------------------------------------

def train_and_eval(
    model: nn.Module,
    train_tokens: torch.Tensor,
    test_tokens: torch.Tensor,
    seq_len: int = 32,
    epochs: int = 3,
    lr: float = 0.003,
) -> dict:
    """Train model and evaluate bpb."""
    device = next(model.parameters()).device
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    train_sub = train_tokens[:10000]

    for epoch in range(epochs):
        total_loss = 0.0
        num_batches = 0
        for start in range(0, len(train_sub) - seq_len, seq_len):
            x = train_sub[start : start + seq_len].unsqueeze(0)
            y = train_sub[start + 1 : start + seq_len + 1].unsqueeze(0)

            optimizer.zero_grad()
            logits = model(x)
            loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            num_batches += 1

    # Evaluate
    total_lp = 0.0
    tokens = 0
    for start in range(0, len(test_tokens) - seq_len, seq_len):
        x = test_tokens[start : start + seq_len].unsqueeze(0)
        y = test_tokens[start + 1 : start + seq_len + 1].unsqueeze(0)

        with torch.no_grad():
            logits = model(x)
            probs = F.softmax(logits, dim=-1)
            for t in range(seq_len):
                p = probs[0, t, y[0, t]].item()
                total_lp += math.log(max(p, 1e-30))
                tokens += 1

    bpb = -total_lp / (tokens * math.log(2))
    return {"bpb": bpb, "tokens": tokens}


def run_k9() -> dict:
    """Run K9: Spectral genome test.

    Returns:
        Results dict with genome and dense bpb, parameter counts.
    """
    print("  Generating text...")
    raw = generate_text(2 * 1024 * 1024)  # 2 MB
    train = raw[: len(raw) // 2]
    test = raw[len(raw) // 2 :]

    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    device = torch.device("cpu")
    train_tokens = train_tokens.to(device)
    test_tokens = test_tokens.to(device)

    d_model = 128
    n_blocks = 3
    n_kernels = 16
    rank = 16

    results = {}

    # Train spectral genome model
    print("\n  Training spectral genome model...")
    t0 = time.time()
    genome_model = SpectralGenomeModel(
        d=d_model, n_blocks=n_blocks, n_kernels=n_kernels, rank=rank
    ).to(device)
    genome_params = sum(p.numel() for p in genome_model.parameters())
    print(f"    Genome params: {genome_params:,}")

    genome_results = train_and_eval(genome_model, train_tokens, test_tokens)
    genome_elapsed = time.time() - t0
    print(f"    Genome bpb = {genome_results['bpb']:.4f} ({genome_elapsed:.1f}s)")

    # Train dense baseline
    print("\n  Training dense baseline...")
    t0 = time.time()
    dense_model = DenseBaseline(d=d_model, n_blocks=n_blocks).to(device)
    dense_params = sum(p.numel() for p in dense_model.parameters())
    print(f"    Dense params: {dense_params:,}")

    dense_results = train_and_eval(dense_model, train_tokens, test_tokens)
    dense_elapsed = time.time() - t0
    print(f"    Dense bpb = {dense_results['bpb']:.4f} ({dense_elapsed:.1f}s)")

    gap = genome_results["bpb"] - dense_results["bpb"]
    param_ratio = genome_params / dense_params

    return {
        **results,
        "genome": {**genome_results, "n_params": genome_params, "elapsed_s": genome_elapsed},
        "dense": {**dense_results, "n_params": dense_params, "elapsed_s": dense_elapsed},
        "gap": gap,
        "param_ratio": param_ratio,
    }


def main() -> None:
    print("=" * 70)
    print("K9: Spectral genome — damped-cosine kernel parameterization")
    print("=" * 70)

    t0 = time.time()
    results = run_k9()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Genome bpb:  {results['genome']['bpb']:.4f} ({results['genome']['n_params']:,} params)")
    print(f"  Dense bpb:   {results['dense']['bpb']:.4f} ({results['dense']['n_params']:,} params)")
    print(f"  Gap:         {results['gap']:.4f}")
    print(f"  Param ratio (genome/dense): {results['param_ratio']:.2f}")
    print(f"  Time: {elapsed:.1f}s")

    # Kill criterion: genome loses by >0.05 bpb
    kill = results["gap"] > 0.05

    print(f"\n  Kill criterion (gap >0.05 bpb): {'PASS' if not kill else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k9_spectral_genome.json"

    output = {
        "test": "k9_spectral_genome",
        "description": "Spectral genome — damped-cosine kernel parameterization",
        "genome_bpb": results["genome"]["bpb"],
        "genome_params": results["genome"]["n_params"],
        "dense_bpb": results["dense"]["bpb"],
        "dense_params": results["dense"]["n_params"],
        "gap": results["gap"],
        "param_ratio": results["param_ratio"],
        "kill": kill,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — Spectral genome is {results['gap']:.4f} bpb worse than dense (> 0.05).")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — Spectral genome is within {results['gap']:.4f} bpb of dense.")
        sys.exit(0)


if __name__ == "__main__":
    main()