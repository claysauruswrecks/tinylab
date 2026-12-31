#!/usr/bin/env python3
"""K10: Resonance pruning — energy-based mode pruning with complex states.

From the plan (§12 H9, §5 Phase 0b): each resonance mode has an energy
E_m = mean amplitude^2 x ||to_d block||. Prune the lowest-energy modes.
H9 prediction: E_m pruning keeps bpb within 0.03 at 50% pruning, and
beats random pruning.

Phase 0b fix (plan §5). The 2026-12-28 run PASSed if energy beat random
ANYWHERE (best_improvement > 0), at 256 KiB where EVERY pruning improved
bpb by 0.08-0.11 — i.e. the unpruned baseline was overfit, so "beating
it" was meaningless. This revision:

  - Runs at 1 MiB (the plan's verdict size) so the baseline is fixed
    before judging pruning.
  - Per seed, gain_50 = bpb_random@50% - bpb_energy@50% (positive =
    energy better than random). 3 seeds via harness.SEEDS.
  - PASS if mean gain_50 >= 0.005 and above noise AND energy@50% is
    within 0.03 of the unpruned baseline (§12 H9).
  - KILL if mean gain_50 < 0.001 (energy no better than random).
  - INCONCLUSIVE otherwise. Never PASS by default.

The complex-state core, true (masked) pruning, signed degradation and
readout-aware energy are the 2026-12-27 audit fixes and are kept.

Usage:
    uv run python falsification/k10_resonance_pruning.py              # verdict: 1 MiB
    uv run python falsification/k10_resonance_pruning.py --size 256k  # comparability
"""

from __future__ import annotations

import argparse
import copy
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from falsification.threading_utils import setup_threading, set_torch_threads

setup_threading(12)  # OMP/MKL/OPENBLAS/NUMEXPR=12 + macOS P-core QoS (before torch)

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from falsification.data import load_corpus, overlap_fraction, set_seed
from falsification.harness import SEEDS, base_payload, decide, finish, paired_gain

SIZES = {"256k": 256 * 1024, "1m": 1024 * 1024, "4m": 4 * 1024 * 1024}
TEST_BYTES = 64 * 1024
D_MODEL = 256
N_MODES = 32
D_STATE = 48           # per-mode state width
SEQ_LEN = 64
EPOCHS = 2
FT_EPOCHS = 1
LR = 1e-3
PRUNE_FRACS = (0.25, 0.50, 0.75)

# Plan §5 K10 verdict thresholds on gain_50 = bpb_random@50 - bpb_energy@50.
PASS_GAIN = 0.005      # PASS if mean gain_50 >= 0.005 and above noise
KILL_GAIN = 0.001      # KILL if mean gain_50 < 0.001
BASELINE_TOL = 0.03    # energy@50% must be within 0.03 of unpruned baseline

# Neural test; long-tier execution not wired in issue #17 — smoke only
# until a later issue adds a long-context variant (plan 2.3).
TIERS = ("smoke",)


class ResonanceCore(nn.Module):
    """Complex per-mode resonance states with prunable modes.

    State per mode m: complex h = h_re + i*h_im, shape [B, n_modes, d].
    Update (true complex rotation with decay):
        h' = g * exp(i*omega) * h + B_m(x)
    Readout: to_d maps the masked [h_re, h_im] of all modes -> d_model.

    A pruned mode (mode_mask[m]=0) has its B input block and to_d output
    block zeroed, so it contributes nothing (permanent pruning).
    """

    def __init__(self, d_model: int = D_MODEL, n_modes: int = N_MODES,
                 d: int = D_STATE):
        super().__init__()
        self.d_model = d_model
        self.n_modes = n_modes
        self.d = d
        self.B = nn.Linear(d_model, n_modes * 2 * d)      # per-mode complex input
        self.to_d = nn.Linear(n_modes * 2 * d, d_model)   # per-mode complex output
        self.omega = nn.Parameter(torch.randn(n_modes, d) * 0.5)
        self.gamma = nn.Parameter(torch.full((n_modes, d), 2.0))  # sigmoid -> decay
        self.register_buffer("mode_mask", torch.ones(n_modes))
        self.mode_amp2 = None  # [n_modes], filled during forward

    def reset_state(self):
        z = lambda: torch.zeros(1, self.n_modes, self.d, device=self.mode_mask.device)
        self.h_re = z()
        self.h_im = z()

    def prune(self, keep_mask: torch.Tensor):
        """keep_mask [n_modes] bool: True = keep, False = prune (permanent)."""
        self.mode_mask.copy_(keep_mask.float())

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # x: [B, T, d_model] (already embedded)
        B, T, _ = x.shape
        x_modes = self.B(x).view(B, T, self.n_modes, 2, self.d)
        x_modes = x_modes * self.mode_mask[None, None, :, None, None]  # mask input
        x_re, x_im = x_modes[..., 0, :], x_modes[..., 1, :]

        cos_w = torch.cos(self.omega)
        sin_w = torch.sin(self.omega)
        g = torch.sigmoid(self.gamma)
        mask_hd = self.mode_mask.repeat_interleave(2 * self.d)  # [n_modes*2d]

        self.reset_state()
        amp2_sum = torch.zeros(self.n_modes, device=x.device)
        out = []
        for t in range(T):
            h_re, h_im = self.h_re, self.h_im
            new_re = g * (cos_w * h_re - sin_w * h_im) + x_re[:, t]
            new_im = g * (sin_w * h_re + cos_w * h_im) + x_im[:, t]
            self.h_re, self.h_im = new_re, new_im
            amp2_sum += (new_re ** 2 + new_im ** 2).sum(dim=(0, 2))
            h_cat = torch.stack([new_re, new_im], dim=2).reshape(B, self.n_modes * 2 * self.d)
            h_cat = h_cat * mask_hd  # mask readout input (pruned modes -> 0)
            out.append(self.to_d(h_cat))
        self.mode_amp2 = amp2_sum / (B * T)  # [n_modes] mean amplitude^2
        return torch.stack(out, dim=1)  # [B, T, d_model]


class ResonanceModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.embed = nn.Embedding(256, D_MODEL)
        self.core = ResonanceCore()
        self.head = nn.Linear(D_MODEL, 256)

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        return self.head(self.core(self.embed(idx)))


def count_params(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def mode_energy(model: ResonanceModel, tokens: torch.Tensor) -> np.ndarray:
    """E_m = mean amplitude^2(m) x ||to_d block(m)||, measured on `tokens`."""
    model.eval()
    with torch.no_grad():
        model(tokens[:SEQ_LEN].unsqueeze(0))  # populate core.mode_amp2
    amp2 = model.core.mode_amp2.detach().cpu().numpy()
    W = model.core.to_d.weight.detach()  # [d_model, n_modes*2d]
    two_d = 2 * D_STATE
    n_modes = model.core.n_modes
    norms = np.array([W[:, m * two_d:(m + 1) * two_d].norm().item()
                      for m in range(n_modes)])
    return amp2 * norms


def iterate_chunks(tokens: torch.Tensor, seq_len: int):
    n = tokens.shape[0]
    for start in range(0, n - seq_len, seq_len):
        yield (tokens[start:start + seq_len].unsqueeze(0),
               tokens[start + 1:start + seq_len + 1].unsqueeze(0))


def train_model(model: ResonanceModel, tokens: torch.Tensor, epochs: int) -> float:
    opt = torch.optim.Adam(model.parameters(), lr=LR)
    total, nb = 0.0, 0
    for _ in range(epochs):
        for x, y in iterate_chunks(tokens, SEQ_LEN):
            opt.zero_grad()
            loss = F.cross_entropy(model(x).reshape(-1, 256), y.reshape(-1))
            loss.backward()
            opt.step()
            total += loss.item()
            nb += 1
    return total / max(nb, 1)


@torch.no_grad()
def eval_bpb(model: ResonanceModel, tokens: torch.Tensor) -> float:
    model.eval()
    total_lp, ntok = 0.0, 0
    for x, y in iterate_chunks(tokens, SEQ_LEN):
        logits = model(x)
        lp = F.log_softmax(logits.reshape(-1, 256), dim=-1).gather(1, y.reshape(-1, 1)).squeeze(1)
        total_lp += lp.sum().item()
        ntok += y.numel()
    return -total_lp / (ntok * math.log(2))


def prune_mask(energy: np.ndarray, frac: float, method: str,
               n_modes: int, seed: int) -> torch.Tensor:
    """keep_mask: True for kept modes. Prune the lowest-energy (or random) frac."""
    n_prune = int(round(frac * n_modes))
    keep = torch.ones(n_modes, dtype=torch.bool)
    if method == "energy":
        order = np.argsort(energy)          # ascending energy
        prune_idx = order[:n_prune]
    else:
        rng = np.random.default_rng(seed)
        prune_idx = rng.choice(n_modes, size=n_prune, replace=False)
    keep[torch.tensor(prune_idx)] = False
    return keep


def _prune_and_eval(baseline: ResonanceModel, energy: np.ndarray, frac: float,
                    method: str, train_tokens, test_tokens, seed: int) -> float:
    torch.manual_seed(seed)
    model = copy.deepcopy(baseline)
    keep = prune_mask(energy, frac, method, baseline.core.n_modes, seed)
    model.core.prune(keep)
    train_model(model, train_tokens, FT_EPOCHS)
    return eval_bpb(model, test_tokens)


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
            "k10_resonance_pruning",
            {"test": "k10_resonance_pruning",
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
    parser = argparse.ArgumentParser(description="K10 resonance pruning (gain_50)")
    parser.add_argument("--size", choices=sorted(SIZES), default="1m",
                        help="train size: 256k (comparability), 1m (verdict), 4m (confirm)")
    parser.add_argument("--seeds", type=int, default=len(SEEDS))
    args = parser.parse_args()
    train_bytes = SIZES[args.size]
    seeds = list(SEEDS[: args.seeds])

    print("=" * 70)
    print(f"K10: Resonance pruning — gain_50  (size={args.size}, seeds={seeds})")
    print("=" * 70)

    t0 = time.time()
    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:train_bytes]
    test = corpus[train_bytes:train_bytes + TEST_BYTES]
    frac_overlap = overlap_fraction(train, test)
    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)
    print(f"  Train {len(train):,} / test {len(test):,} | overlap {frac_overlap:.4f}")

    per_seed = []
    for seed in seeds:
        print(f"\n  --- seed {seed} ---")
        set_seed(seed)
        torch.manual_seed(seed)
        np.random.seed(seed)
        baseline = ResonanceModel()
        n_params = count_params(baseline)
        train_model(baseline, train_tokens, EPOCHS)
        baseline_bpb = eval_bpb(baseline, test_tokens)
        energy = mode_energy(baseline, train_tokens)

        # Verdict fracs (50%) for every seed; 25%/75% reported too.
        row = {"seed": seed, "baseline_bpb": baseline_bpb, "n_params": n_params}
        for frac in PRUNE_FRACS:
            row[f"energy_{frac}"] = _prune_and_eval(
                baseline, energy, frac, "energy", train_tokens, test_tokens, seed)
            row[f"random_{frac}"] = _prune_and_eval(
                baseline, energy, frac, "random", train_tokens, test_tokens, seed)
        row["gain_50"] = row["random_0.5"] - row["energy_0.5"]
        row["energy_50_change"] = row["energy_0.5"] - baseline_bpb
        per_seed.append(row)
        print(f"    baseline={baseline_bpb:.4f} | energy@50={row['energy_0.5']:.4f} "
              f"| random@50={row['random_0.5']:.4f} | gain_50={row['gain_50']:+.4f} "
              f"| energy_50_change={row['energy_50_change']:+.4f}")

    elapsed = time.time() - t0

    def mean(key):
        vals = [r[key] for r in per_seed]
        return sum(vals) / len(vals)

    mean_gain_50 = mean("gain_50")
    mean_energy_change = mean("energy_50_change")
    gain = paired_gain([r["random_0.5"] for r in per_seed],
                       [r["energy_0.5"] for r in per_seed])
    verdict, reason = decide(gain, pass_at=PASS_GAIN, kill_below=KILL_GAIN)
    if verdict == "PASS" and mean_energy_change > BASELINE_TOL:
        verdict, reason = "INCONCLUSIVE", (
            f"gain_50 {mean_gain_50:+.4f} good but energy@50% degrades "
            f"{mean_energy_change:+.4f} > {BASELINE_TOL} vs baseline")

    print(f"\n{'=' * 70}")
    print("AGGREGATE (seed means)")
    print("=" * 70)
    print(f"  mean gain_50 (random - energy): {mean_gain_50:+.4f} bpb "
          f"(std {gain['std']:.4f}, above_noise={gain['above_noise']})")
    print(f"  mean energy_50_change vs baseline: {mean_energy_change:+.4f} bpb")
    print(f"  PASS if gain_50 >= {PASS_GAIN} + noise + energy@50 within {BASELINE_TOL} | "
          f"KILL if gain_50 < {KILL_GAIN}")

    payload = base_payload(
        "k10_resonance_pruning",
        "Energy vs random resonance-mode pruning; gain_50 verdict at 1 MiB "
        "(plan §5 fix: was best_improvement>0 at overfit 256 KiB baseline)",
        ["§12 H9"],
        seeds, train_bytes, TEST_BYTES, corpus=corpus,
    )
    payload |= {
        "size": args.size,
        "per_seed": [{k: (round(v, 4) if isinstance(v, float) else v)
                      for k, v in r.items()} for r in per_seed],
        "mean_gain_50": mean_gain_50,
        "mean_energy_50_change": mean_energy_change,
        "gain_std": gain["std"],
        "above_noise": gain["above_noise"],
        "thresholds": {"pass_gain": PASS_GAIN, "kill_gain": KILL_GAIN,
                       "baseline_tol": BASELINE_TOL},
        "overlap_fraction": round(frac_overlap, 4),
        "note": ("gain_50 = bpb_random@50% - bpb_energy@50% (positive = energy "
                 "better). At 256 KiB every pruning improves bpb (overfit "
                 "baseline); 1 MiB fixes it before judging."),
        "elapsed_s": elapsed,
    }
    finish("k10_resonance_pruning", payload, verdict, reason)


if __name__ == "__main__":
    main()