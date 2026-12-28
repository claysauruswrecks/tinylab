#!/usr/bin/env python3
"""K9: Spectral genome — damped-cosine kernel parameterization.

From the plan (§12 H8):
  Parameterize each matrix as 16 kernels + rank 16.
  W = Σ_m a_m · C(k_ω,γ_m) + UVᵀ
  Where C(k) is a circulant matrix from a damped-cosine kernel
  k_j = γ^j · cos(ω·j). This gives ~17k parameters instead of 262k
  for width 512. Compare to dense at the same stored parameter count.
  Expected: genome wins by ≥0.03 bpb. Kill: genome loses by >0.05 bpb.

FIXED per the 2026-12-27 falsification audit. The original had:
  1. SpectralGenomeModel and DenseBaseline were POINTWISE 1-byte models:
     `x = x + block(x)` applied the same transform to every position with
     no state passed from t-1 to t, so there was ZERO sequence mixing.
     Both arms only fit 1-byte bigrams, which masked any capacity
     difference (the reported "0.0126 bpb" gap was noise).
  2. Data: one ~474 B block repeated 500x (237 KB), split 50/50 — the
     test half was an exact copy of the train half (overlap 1.000).
  3. train_sub = train_tokens[:10000] discarded most of the data.

Per the audit fix, the genome parameterization (which is sound) now lives
inside a REAL causal sequence model — a small causal self-attention
transformer whose every linear layer is built by a swappable factory:
  - genome arm: factory = SpectralGenomeLinear (kernel + low-rank)
  - dense arm:  factory = nn.Linear
The two arms are matched on STORED-PARAMETER budget (the dense arm's
width is chosen so its total param count is closest to the genome arm's),
trained on real held-out text with all-position supervision, and
compared on bpb. The kernel/low-rank classes are unchanged from the
original (they were not the bug).

Usage:
    uv run python falsification/k9_spectral_genome.py
"""

from __future__ import annotations

import os

os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"

import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import torch
import torch.nn as nn
import torch.nn.functional as F

from falsification.data import load_corpus, overlap_fraction, set_seed

SEED = 42
TRAIN_BYTES = 256 * 1024
TEST_BYTES = 64 * 1024
SEQ_LEN = 64
EPOCHS = 2
LR = 1e-3
N_LAYERS = 2
N_KERNELS = 16
RANK = 16
GENOME_D = 128


# ---------------------------------------------------------------------------
# Damped-cosine kernel spectral genome (UNCHANGED — this was not the bug)
# ---------------------------------------------------------------------------
class DampedCosineKernel(nn.Module):
    """Damped-cosine kernel: k_j = γ^j · cos(ω·j), summed into a circulant."""

    def __init__(self, d: int, n_kernels: int = 16):
        super().__init__()
        self.d = d
        self.n_kernels = n_kernels
        self.omega = nn.Parameter(torch.randn(n_kernels) * 0.5)
        self.gamma = nn.Parameter(torch.rand(n_kernels) * 0.5 + 0.5)
        self.coeffs = nn.Parameter(torch.randn(n_kernels) * 0.1)
        self.register_buffer("j_indices", torch.arange(d).float())

    def build_kernel(self, omega, gamma):
        j = self.j_indices
        return gamma.pow(j) * torch.cos(omega * j)

    def build_circulant(self, kernel):
        indices = (torch.arange(self.d)[:, None] - torch.arange(self.d)[None, :]) % self.d
        return kernel[indices]

    def forward(self):
        W = torch.zeros(self.d, self.d, device=self.coeffs.device, dtype=self.coeffs.dtype)
        for m in range(self.n_kernels):
            kernel = self.build_kernel(self.omega[m], self.gamma[m])
            W = W + self.coeffs[m] * self.build_circulant(kernel)
        return W


class SpectralGenomeLinear(nn.Module):
    """Linear layer parameterized by spectral genome: W = Σ a_m C(k) + UVᵀ.

    Handles non-square d_in/d_out by building the circulant on
    d_square = min(d_in, d_out) and padding.
    """

    def __init__(self, d_in: int, d_out: int, n_kernels: int = 16, rank: int = 16):
        super().__init__()
        self.d_in = d_in
        self.d_out = d_out
        d_square = min(d_in, d_out)
        self.circulant = DampedCosineKernel(d_square, n_kernels)
        self.U = nn.Parameter(torch.randn(d_out, rank) * (rank ** -0.5))
        self.V = nn.Parameter(torch.randn(rank, d_in) * (rank ** -0.5))
        self.pad_d_in = d_in - d_square
        self.pad_d_out = d_out - d_square

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        shape = x.shape
        x_flat = x.reshape(-1, self.d_in)
        if self.pad_d_in > 0:
            x_padded = F.pad(x_flat, (0, self.pad_d_in))
        else:
            x_padded = x_flat
        circ_out = x_padded @ self.circulant()
        if self.pad_d_out > 0:
            circ_out = F.pad(circ_out, (0, self.pad_d_out))
        lowrank_out = (x_flat @ self.V.t()) @ self.U.t()
        return (circ_out + lowrank_out).reshape(*shape[:-1], self.d_out)


def dense_factory(d_in: int, d_out: int) -> nn.Module:
    return nn.Linear(d_in, d_out)


def genome_factory(d_in: int, d_out: int) -> nn.Module:
    return SpectralGenomeLinear(d_in, d_out, N_KERNELS, RANK)


# ---------------------------------------------------------------------------
# Real causal sequence model (the fix: genuine cross-time mixing)
# ---------------------------------------------------------------------------
class CausalAttnBlock(nn.Module):
    """Causal self-attention + FFN. Every linear layer comes from `factory`
    so the arm can be genome- or dense-parameterized. Single head."""

    def __init__(self, d: int, factory):
        super().__init__()
        self.d = d
        self.norm1 = nn.LayerNorm(d)
        self.norm2 = nn.LayerNorm(d)
        self.qkv = factory(d, 3 * d)
        self.proj = factory(d, d)
        self.ffn1 = factory(d, d)
        self.ffn2 = factory(d, d)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        B, T, d = x.shape
        q, k, v = self.qkv(self.norm1(x)).chunk(3, dim=-1)
        att = (q @ k.transpose(1, 2)) / math.sqrt(d)
        causal = torch.tril(torch.ones(T, T, device=x.device, dtype=torch.bool))
        att = att.masked_fill(~causal, float("-inf")).softmax(dim=-1)
        x = x + self.proj(att @ v)
        x = x + self.ffn2(F.gelu(self.ffn1(self.norm2(x))))
        return x


class CausalSeqModel(nn.Module):
    """Embedding -> N causal attention blocks -> norm -> readout.

    `factory` builds every linear layer (genome or dense). The readout is
    also built by the factory so ALL weight matrices are parameterized
    consistently across arms.
    """

    def __init__(self, d: int, factory):
        super().__init__()
        self.embed = nn.Embedding(256, d)
        self.blocks = nn.ModuleList(CausalAttnBlock(d, factory) for _ in range(N_LAYERS))
        self.norm = nn.LayerNorm(d)
        self.readout = factory(d, 256)

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)
        for block in self.blocks:
            x = block(x)
        x = self.norm(x)
        return self.readout(x)


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def match_dense_width(genome_params: int) -> int:
    """Pick the dense width whose total param count is closest to the genome arm's."""
    best_d, best_diff = None, None
    for d in range(48, 160, 4):
        torch.manual_seed(SEED)
        p = count_params(CausalSeqModel(d, dense_factory))
        diff = abs(p - genome_params)
        if best_diff is None or diff < best_diff:
            best_d, best_diff = d, diff
    return best_d


# ---------------------------------------------------------------------------
# Train / eval (all positions, real data)
# ---------------------------------------------------------------------------
def iterate_chunks(tokens: torch.Tensor, seq_len: int):
    n = tokens.shape[0]
    for start in range(0, n - seq_len, seq_len):
        yield (tokens[start:start + seq_len].unsqueeze(0),
               tokens[start + 1:start + seq_len + 1].unsqueeze(0))


def train_and_eval(model: nn.Module, train_tokens, test_tokens) -> dict:
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    total, nb = 0.0, 0
    for _ in range(EPOCHS):
        for x, y in iterate_chunks(train_tokens, SEQ_LEN):
            opt.zero_grad()
            logits = model(x)
            loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
            loss.backward()
            opt.step()
            total += loss.item()
            nb += 1
    model.eval()
    total_lp, ntok = 0.0, 0
    with torch.no_grad():
        for x, y in iterate_chunks(test_tokens, SEQ_LEN):
            logits = model(x)
            lp = F.log_softmax(logits.reshape(-1, 256), dim=-1).gather(1, y.reshape(-1, 1)).squeeze(1)
            total_lp += lp.sum().item()
            ntok += y.numel()
    return {"bpb": -total_lp / (ntok * math.log(2)), "avg_loss": total / max(nb, 1)}


def main() -> None:
    print("=" * 70)
    print("K9: Spectral genome — kernel parameterization in a causal model")
    print("=" * 70)
    set_seed(SEED)
    torch.manual_seed(SEED)

    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:TRAIN_BYTES]
    test = corpus[TRAIN_BYTES:TRAIN_BYTES + TEST_BYTES]
    frac = overlap_fraction(train, test)
    print(f"  Train {len(train):,} / test {len(test):,} bytes | "
          f"overlap (32-byte windows): {frac:.4f}")
    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    t0 = time.time()

    # Genome arm at d=128.
    print(f"\n  [genome] d={GENOME_D}, {N_LAYERS} causal layers, kernel+low-rank...")
    torch.manual_seed(SEED)
    genome_model = CausalSeqModel(GENOME_D, genome_factory)
    genome_params = count_params(genome_model)
    print(f"    genome params: {genome_params:,}")
    tg = time.time()
    genome_res = train_and_eval(genome_model, train_tokens, test_tokens)
    print(f"    genome bpb={genome_res['bpb']:.4f} ({time.time() - tg:.1f}s)")

    # Dense arm matched to the genome param budget.
    dense_d = match_dense_width(genome_params)
    print(f"\n  [dense] matched width d={dense_d} (closest to {genome_params:,} params)...")
    torch.manual_seed(SEED)
    dense_model = CausalSeqModel(dense_d, dense_factory)
    dense_params = count_params(dense_model)
    print(f"    dense params: {dense_params:,}")
    td = time.time()
    dense_res = train_and_eval(dense_model, train_tokens, test_tokens)
    print(f"    dense bpb={dense_res['bpb']:.4f} ({time.time() - td:.1f}s)")

    gap = genome_res["bpb"] - dense_res["bpb"]  # positive = genome worse
    param_ratio = genome_params / dense_params
    elapsed = time.time() - t0

    # Kill criterion (verbatim from the plan): genome loses by >0.05 bpb.
    kill = gap > 0.05

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Genome: bpb={genome_res['bpb']:.4f} | params={genome_params:,} (d={GENOME_D})")
    print(f"  Dense:  bpb={dense_res['bpb']:.4f} | params={dense_params:,} (d={dense_d})")
    print(f"  Gap (genome - dense): {gap:+.4f} bpb "
          f"({'genome WORSE' if gap > 0 else 'genome better/equal'})")
    print(f"  Param ratio (genome/dense): {param_ratio:.2f}")
    print(f"  Kill criterion (genome worse by >0.05): {'PASS' if not kill else 'KILL'}")
    print(f"\n  Time: {elapsed:.1f}s")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    output = {
        "test": "k9_spectral_genome",
        "description": "Spectral genome kernel parameterization in a causal model (audit-fixed)",
        "seed": SEED,
        "genome_bpb": genome_res["bpb"],
        "genome_params": genome_params,
        "genome_d": GENOME_D,
        "dense_bpb": dense_res["bpb"],
        "dense_params": dense_params,
        "dense_d": dense_d,
        "gap": gap,
        "param_ratio": round(param_ratio, 3),
        "overlap_fraction": round(frac, 4),
        "kill": kill,
        "elapsed_s": round(elapsed, 1),
    }
    results_file = results_dir / "k9_spectral_genome.json"
    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — spectral genome is {gap:+.4f} bpb worse than "
              f"the matched-budget dense model (> 0.05).")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — spectral genome is within 0.05 bpb of the "
              f"matched-budget dense model ({gap:+.4f}).")
        sys.exit(0)


if __name__ == "__main__":
    main()