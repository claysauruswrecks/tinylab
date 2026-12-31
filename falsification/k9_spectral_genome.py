#!/usr/bin/env python3
"""K9: Spectral genome — damped-cosine kernel parameterization.

From the plan (§12 H8, §5 Phase 0b):
  Parameterize each matrix as 16 kernels + rank 16:
  W = Σ_m a_m · C(k_ω,γ_m) + UVᵀ,  k_j = γ^j · cos(ω·j).
  H8: genome wins by >= 0.03 bpb.  Kill: genome loses by > 0.05 bpb.

Phase 0b fix (plan §5): the rule is unchanged (signed gap, 0.05 kill),
but now over 3 seeds and reported through the shared harness with a
three-way verdict instead of a binary one:

      gap = bpb_genome - bpb_dense        (negative = genome better)

      PASS  if mean gap <= -0.03 (genome wins by >= 0.03, §12 H8)
      KILL  if mean gap >  +0.05 (genome loses by > 0.05)
      INCONCLUSIVE in between.

The audit fix (2026-12-27) is kept: the genome parameterization lives
inside a REAL causal self-attention transformer (genuine cross-time
mixing), arms matched on STORED-PARAMETER budget, real held-out text.
The genome/dense kernel classes were not the bug and are unchanged.

3 seeds (harness.SEEDS). --size default 256k (K9 is not on the plan's
1 MiB verdict list; §5 line "1 MiB for K3, K4, K6, K7, K8, K10").

Usage:
    uv run python falsification/k9_spectral_genome.py
"""

from __future__ import annotations

import argparse
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.threading_utils import setup_threading, set_torch_threads

setup_threading(12)  # OMP/MKL/OPENBLAS/NUMEXPR=12 + macOS P-core QoS (before torch)

import math

import torch
import torch.nn as nn
import torch.nn.functional as F

from falsification.data import load_corpus, overlap_fraction, set_seed
from falsification.harness import SEEDS, base_payload, decide, finish, paired_gain

SIZES = {"256k": 256 * 1024, "1m": 1024 * 1024, "4m": 4 * 1024 * 1024}
TEST_BYTES = 64 * 1024
SEQ_LEN = 64
EPOCHS = 2
LR = 1e-3
N_LAYERS = 2
N_KERNELS = 16
RANK = 16
GENOME_D = 128

# Plan §5 K9: unchanged signed 0.05 kill; H8 pass band (genome wins >= 0.03).
PASS_GAIN = 0.03    # genome better than dense by >= 0.03 -> PASS
KILL_GAP = 0.05     # genome worse than dense by > 0.05 -> KILL

# Neural test; long-tier execution not wired in issue #17 — smoke only
# until a later issue adds a long-context variant (plan 2.3).
TIERS = ("smoke",)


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
    """Linear layer parameterized by spectral genome: W = Σ a_m C(k) + UVᵀ."""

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
        x_padded = F.pad(x_flat, (0, self.pad_d_in)) if self.pad_d_in > 0 else x_flat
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
# Real causal sequence model (the audit fix: genuine cross-time mixing)
# ---------------------------------------------------------------------------
class CausalAttnBlock(nn.Module):
    """Causal self-attention + FFN; every linear layer comes from `factory`."""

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
    """Embedding -> N causal attention blocks -> norm -> readout (factory-built)."""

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
    """Dense width whose total param count is closest to the genome arm's."""
    best_d, best_diff = None, None
    for d in range(48, 160, 4):
        torch.manual_seed(0)
        p = count_params(CausalSeqModel(d, dense_factory))
        diff = abs(p - genome_params)
        if best_diff is None or diff < best_diff:
            best_d, best_diff = d, diff
    return best_d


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
            loss = F.cross_entropy(model(x).reshape(-1, 256), y.reshape(-1))
            loss.backward()
            opt.step()
            total += loss.item()
            nb += 1
    model.eval()
    total_lp, ntok = 0.0, 0
    with torch.no_grad():
        for x, y in iterate_chunks(test_tokens, SEQ_LEN):
            lp = F.log_softmax(model(x).reshape(-1, 256), dim=-1).gather(
                1, y.reshape(-1, 1)).squeeze(1)
            total_lp += lp.sum().item()
            ntok += y.numel()
    return {"bpb": -total_lp / (ntok * math.log(2)), "avg_loss": total / max(nb, 1)}


def main() -> None:
    # Issue #17 task 3b guard: run_all delivers the requested tier through
    # the FALSIFICATION_TIER env variable (plan section 2.2). This test
    # declares smoke only (TIERS above), so a request for any other tier
    # is not applicable: write the result with tier_status "not_applicable"
    # and exit 3 (INCONCLUSIVE), never 0 (plan section 2.3). The guard runs
    # before any corpus or training work.
    requested = [t.strip() for t in os.environ.get("FALSIFICATION_TIER", "smoke").split(",")]
    requested = [t for t in requested if t] or ["smoke"]
    if requested != ["smoke"]:
        first_long = next((t for t in requested if t != "smoke"), "smoke")
        finish(
            "k9_spectral_genome",
            {"test": "k9_spectral_genome",
             "requested_tiers": requested,
             "declared_tiers": list(TIERS)},
            "INCONCLUSIVE",
            "requested tier(s) " + ",".join(requested) + " are not declared "
            "by this test; neural test — long-tier execution not wired in "
            "issue #17, smoke only until a later issue adds a long-context "
            "variant (plan 2.3)",
            tier=first_long,
            tier_status="not_applicable",
        )
    parser = argparse.ArgumentParser(description="K9 spectral genome (3 seeds)")
    parser.add_argument("--size", choices=sorted(SIZES), default="256k",
                        help="train size (K9 verdict stays 256k per plan §5)")
    parser.add_argument("--seeds", type=int, default=len(SEEDS))
    args = parser.parse_args()
    train_bytes = SIZES[args.size]
    seeds = list(SEEDS[: args.seeds])

    print("=" * 70)
    print(f"K9: Spectral genome — signed gap  (size={args.size}, seeds={seeds})")
    print("=" * 70)

    t0 = time.time()
    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:train_bytes]
    test = corpus[train_bytes:train_bytes + TEST_BYTES]
    frac = overlap_fraction(train, test)
    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)
    print(f"  Train {len(train):,} / test {len(test):,} | overlap {frac:.4f}")

    # Param-budget match is structural (seed-independent) — compute once.
    torch.manual_seed(0)
    genome_params = count_params(CausalSeqModel(GENOME_D, genome_factory))
    dense_d = match_dense_width(genome_params)
    torch.manual_seed(0)
    dense_params = count_params(CausalSeqModel(dense_d, dense_factory))
    print(f"  genome params={genome_params:,} (d={GENOME_D}) | "
          f"dense matched d={dense_d} params={dense_params:,}")

    per_seed = []
    for seed in seeds:
        print(f"\n  --- seed {seed} ---")
        set_seed(seed)
        torch.manual_seed(seed)
        tg = time.time()
        genome_model = CausalSeqModel(GENOME_D, genome_factory)
        genome_res = train_and_eval(genome_model, train_tokens, test_tokens)
        torch.manual_seed(seed)
        td = time.time()
        dense_model = CausalSeqModel(dense_d, dense_factory)
        dense_res = train_and_eval(dense_model, train_tokens, test_tokens)
        gap = genome_res["bpb"] - dense_res["bpb"]  # signed; negative = genome better
        per_seed.append({
            "seed": seed,
            "genome_bpb": genome_res["bpb"],
            "dense_bpb": dense_res["bpb"],
            "gap": gap,
            "genome_params": genome_params,
            "dense_params": dense_params,
            "genome_s": round(time.time() - tg, 1),
            "dense_s": round(time.time() - td, 1),
        })
        print(f"    genome={genome_res['bpb']:.4f} | dense={dense_res['bpb']:.4f} | "
              f"gap={gap:+.4f}")

    elapsed = time.time() - t0
    gaps = [r["gap"] for r in per_seed]
    mean_gap = sum(gaps) / len(gaps)
    std_gap = (sum((g - mean_gap) ** 2 for g in gaps) / (len(gaps) - 1)) ** 0.5 \
        if len(gaps) > 1 else float("inf")

    # gain = -gap = dense - genome (positive = genome better). decide():
    # PASS if mean gain >= PASS_GAIN + noise; KILL if mean gain < -KILL_GAP.
    gain = paired_gain([r["dense_bpb"] for r in per_seed],
                       [r["genome_bpb"] for r in per_seed])
    verdict, reason = decide(gain, pass_at=PASS_GAIN, kill_below=-KILL_GAP)

    print(f"\n{'=' * 70}")
    print("AGGREGATE (seed means)")
    print("=" * 70)
    print(f"  signed gap (genome - dense): {mean_gap:+.4f} bpb (std {std_gap:.4f})")
    print(f"  PASS if gap <= -{PASS_GAIN} | KILL if gap > +{KILL_GAP}")

    payload = base_payload(
        "k9_spectral_genome",
        "Spectral-genome kernel parameterization in a causal transformer; "
        "3 seeds + three-way verdict (plan §5)",
        ["§12 H8"],
        seeds, train_bytes, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "size": args.size,
        "per_seed": [{k: (round(v, 4) if isinstance(v, float) else v)
                      for k, v in r.items()} for r in per_seed],
        "mean_gap": mean_gap,
        "std_gap": std_gap,
        "genome_params": genome_params,
        "dense_params": dense_params,
        "dense_d": dense_d,
        "param_ratio": round(genome_params / dense_params, 3),
        "overlap_fraction": round(frac, 4),
        "thresholds": {"pass_gain": PASS_GAIN, "kill_gap": KILL_GAP},
        "note": "gap = bpb_genome - bpb_dense (negative = genome better).",
        "elapsed_s": round(elapsed, 1),
    }
    finish("k9_spectral_genome", payload, verdict, reason)


if __name__ == "__main__":
    main()