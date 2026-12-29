#!/usr/bin/env python3
"""K10: Resonance pruning — energy-based mode pruning with complex states.

From the plan (§12 H9):
  Each resonance mode has an energy E_m = mean amplitude^2 x ||to_d block||.
  Prune the lowest-energy modes. Expected: E_m pruning keeps bpb within
  0.03 at 50% pruning. Kill: E_m is no better than random pruning.
  (Citation corrected 2026-12-29: the old docstring said §12 H10 / §14 K13;
  resonance pruning is §12 H9, and §14 K13 is V9.)

FIXED per the 2026-12-27 falsification audit. The original had:
  1. The "rotation" was real-valued: `h * cos(omega) * gamma` — scaling a
     real state by cos is amplitude decay, NOT a rotation. Fixed: the
     state is COMPLEX (h_re, h_im) and the update is a true complex
     rotation  h' = g * exp(i*omega) * h + Bx  (cos AND sin terms).
  2. Pruning removed NOTHING: zeroing a mode's state still left its B
     (input) and to_d (output) weights connected, so pruned modes kept
     injecting/reading signal. Fixed: a permanent mode_mask zeroes both
     the B input block and the to_d output block of every pruned mode, so
     pruned modes contribute exactly nothing (true parameter reduction).
  3. The bpb threshold used `abs(change) > 0.03`, so a mode pruning that
     IMPROVED bpb by >0.03 (regularization) was KILLed. Fixed: signed —
     fail only if energy_50_change > +0.03 (degradation); improvement
     passes.
  4. Energy ignored the readout: E_m was mean amplitude^2 only. Fixed:
     E_m = mean amplitude^2(m) x ||to_d block(m)||, so a loud mode that
     the readout ignores is not kept.

The "no better than random" kill (best_improvement <= 0) was already
directionally correct and is kept.

Usage:
    uv run python falsification/k10_resonance_pruning.py
"""

from __future__ import annotations

import os

os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"

import copy
import json
import math
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from falsification.data import load_corpus, overlap_fraction, set_seed

SEED = 42
D_MODEL = 256
N_MODES = 32
D_STATE = 48           # per-mode state width
TRAIN_BYTES = 256 * 1024
TEST_BYTES = 64 * 1024
SEQ_LEN = 64
EPOCHS = 2
FT_EPOCHS = 1
LR = 1e-3
PRUNE_FRACS = (0.25, 0.50, 0.75)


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
    # Use the model's actual n_modes, not the module global: keeps this
    # function correct if N_MODES is ever changed after construction.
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
               n_modes: int) -> torch.Tensor:
    """keep_mask: True for kept modes. Prune the lowest-energy (or random) frac."""
    n_prune = int(round(frac * n_modes))
    keep = torch.ones(n_modes, dtype=torch.bool)
    if method == "energy":
        order = np.argsort(energy)          # ascending energy
        prune_idx = order[:n_prune]
    else:
        rng = np.random.default_rng(SEED)
        prune_idx = rng.choice(n_modes, size=n_prune, replace=False)
    keep[torch.tensor(prune_idx)] = False
    return keep


def main() -> None:
    print("=" * 70)
    print("K10: Resonance pruning — energy vs random, complex states")
    print("=" * 70)
    set_seed(SEED)
    torch.manual_seed(SEED)
    np.random.seed(SEED)

    corpus = load_corpus(100, 2600, 2701, 1342)
    train = corpus[:TRAIN_BYTES]
    test = corpus[TRAIN_BYTES:TRAIN_BYTES + TEST_BYTES]
    frac_overlap = overlap_fraction(train, test)
    print(f"  Train {len(train):,} / test {len(test):,} bytes | "
          f"overlap (32-byte windows): {frac_overlap:.4f}")
    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    t0 = time.time()

    # Train the unpruned baseline.
    print("\n  Training baseline (unpruned)...")
    torch.manual_seed(SEED)
    baseline = ResonanceModel()
    n_params = count_params(baseline)
    base_loss = train_model(baseline, train_tokens, EPOCHS)
    baseline_bpb = eval_bpb(baseline, test_tokens)
    print(f"    baseline: params={n_params:,} loss={base_loss:.3f} "
          f"bpb={baseline_bpb:.4f} ({time.time() - t0:.1f}s)")

    # Measure per-mode energy on the trained baseline.
    energy = mode_energy(baseline, train_tokens)
    print(f"    energy: min={energy.min():.3e} max={energy.max():.3e}")

    results = {"baseline": baseline_bpb}
    for frac in PRUNE_FRACS:
        for method in ("energy", "random"):
            torch.manual_seed(SEED)
            model = copy.deepcopy(baseline)
            keep = prune_mask(energy, frac, method, baseline.core.n_modes)
            model.core.prune(keep)
            active = int(keep.sum().item())
            ft_loss = train_model(model, train_tokens, FT_EPOCHS)
            bpb = eval_bpb(model, test_tokens)
            results[f"{method}_{frac}"] = bpb
            print(f"    {method} @{frac:.0%} ({active}/{baseline.core.n_modes} modes): "
                  f"bpb={bpb:.4f} (Δ={bpb - baseline_bpb:+.4f})")

    elapsed = time.time() - t0

    # Comparisons.
    energy_50_change = results["energy_0.5"] - baseline_bpb      # signed
    improvements = {f: results[f"random_{f}"] - results[f"energy_{f}"]
                    for f in PRUNE_FRACS}                          # >0 = energy better
    best_improvement = max(improvements.values())

    # Kill criteria.
    kill_no_improvement = best_improvement <= 0          # energy must beat random
    kill_bpb_threshold = energy_50_change > 0.03         # SIGNED (audit fix #3)
    kill = kill_no_improvement or kill_bpb_threshold

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Baseline bpb:        {baseline_bpb:.4f}  ({n_params:,} params)")
    for f in PRUNE_FRACS:
        print(f"  energy @{f:.0%}: {results[f'energy_{f}']:.4f}  |  "
              f"random @{f:.0%}: {results[f'random_{f}']:.4f}  |  "
              f"improvement: {improvements[f]:+.4f}")
    print(f"  energy_50_change (signed): {energy_50_change:+.4f} bpb")
    print(f"  best_improvement (energy vs random): {best_improvement:+.4f} bpb")
    print(f"  Kill (energy no better than random): {kill_no_improvement}")
    print(f"  Kill (energy_50 degradation > 0.03): {kill_bpb_threshold}")
    print(f"\n  Time: {elapsed:.1f}s")

    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    output = {
        "test": "k10_resonance_pruning",
        "description": "Energy-based resonance mode pruning, complex states (audit-fixed)",
        "seed": SEED,
        "baseline_bpb": baseline_bpb,
        "n_params": n_params,
        "results": {k: round(v, 4) for k, v in results.items()},
        "energy_50_change": energy_50_change,
        "improvements": {str(k): round(v, 4) for k, v in improvements.items()},
        "best_improvement": best_improvement,
        "kill_no_improvement": kill_no_improvement,
        "kill_bpb_threshold": kill_bpb_threshold,
        "kill": kill,
        "overlap_fraction": round(frac_overlap, 4),
        "elapsed_s": round(elapsed, 1),
    }
    results_file = results_dir / "k10_resonance_pruning.json"
    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — energy pruning is not better than random "
              f"(best improvement {best_improvement:+.4f}) or 50% pruning "
              f"degrades by {energy_50_change:+.4f} bpb (> 0.03).")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — energy pruning beats random by "
              f"{best_improvement:+.4f} bpb and 50% pruning change is "
              f"{energy_50_change:+.4f} bpb (<= 0.03).")
        sys.exit(0)


if __name__ == "__main__":
    main()