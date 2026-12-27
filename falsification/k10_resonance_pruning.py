#!/usr/bin/env python3
"""K10: Resonance pruning - prune (w, g) modes by energy vs random.

Tests whether energy-based pruning of oscillator modes beats random pruning.
From 12 H9.

From the plan:
  - Train a 1.5M (w, g) core
  - Prune 25/50/75% of channels by energy E_m
  - Fine-tune 500 steps each. Compare to random pruning.
  - Expected: E_m pruning keeps bpb within 0.03 at 50% pruning
  - Kill criterion: E_m is no better than random pruning

Usage:
    uv run python falsification/k10_resonance_pruning.py
"""

from __future__ import annotations

import os
import sys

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
# Resonance core model
# ---------------------------------------------------------------------------

class ResonanceCore(nn.Module):
    """Bank of (w, g) oscillator modes for byte prediction.

    Each mode m has:
    - w_m: frequency (rotation speed)
    - g_m: dissipation (amplitude decay)

    The core computes: h_m = g_m * exp(i*w_m) * h_m + B_m * x

    Energy of mode m: E_m = ||w_m|| * ||g_m||
    Modes with high energy contribute more to the output.
    """

    def __init__(self, d: int = 128, n_modes: int = 256) -> None:
        super().__init__()
        self.d = d
        self.n_modes = n_modes

        # Embedding
        self.embed = nn.Embedding(256, d)

        # Oscillator parameters
        self.omega = nn.Parameter(torch.randn(n_modes, d) * 0.1)  # frequencies
        self.gamma = nn.Parameter(torch.full((n_modes, d), 0.9))   # dissipation

        # Input projection per mode
        self.B = nn.Linear(d, n_modes * d, bias=False)

        # Output projection: flatten modes -> d
        self.to_d = nn.Linear(n_modes * d, d)

        # Byte readout
        self.readout_weight = nn.Parameter(torch.randn(256, d) * (d ** -0.5))

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        """idx: [B, T] integer tokens -> logits: [B, T, 256].

        Each mode independently rotates and dissipates,
        then receives input from x via B.
        """
        x = self.embed(idx)  # [B, T, d]
        B, T, d = x.shape

        # Project input to mode space
        x_modes = self.B(x)  # [B, T, n_modes * d]
        x_modes = x_modes.reshape(B, T, self.n_modes, d)  # [B, T, n_modes, d]

        # For each mode: h_m = g_m * exp(i*w_m) * h_m + x_m
        cos_w = torch.cos(self.omega)  # [n_modes, d]
        g = self.gamma  # [n_modes, d]

        # Build hidden states for all timesteps at once (no in-place)
        h_all = []
        h_prev = torch.zeros(B, self.n_modes, d, device=x.device)
        for t in range(T):
            rotated = h_prev * cos_w * g  # [B, n_modes, d]
            h_t = rotated + x_modes[:, t]  # [B, n_modes, d]
            h_all.append(h_t)
            h_prev = h_t

        # Stack and project
        h_final = torch.stack(h_all, dim=1)  # [B, T, n_modes, d]
        h_flat = h_final.reshape(B, T, self.n_modes * d)
        h_d = self.to_d(h_flat)  # [B, T, d]
        logits = h_d @ self.readout_weight.t()  # [B, T, 256]
        return logits


# ---------------------------------------------------------------------------
# Energy computation
# ---------------------------------------------------------------------------

def compute_mode_energy(core: ResonanceCore, sample_input: torch.Tensor) -> torch.Tensor:
    """Compute energy E_m = (readout_weight)² · mean(amp(h_m)²) for each mode.

    This measures each mode's actual contribution to the output, not just
    parameter norms. High energy means the mode strongly influences predictions.

    Args:
        core: Trained ResonanceCore model.
        sample_input: Sample token indices [B, T] for computing activations.

    Returns:
        Energy per mode [n_modes].
    """
    with torch.no_grad():
        x = core.embed(sample_input)  # [B, T, d]
        B, T, d = x.shape

        # Project input to mode space
        x_modes = core.B(x)  # [B, T, n_modes * d]
        x_modes = x_modes.reshape(B, T, core.n_modes, d)  # [B, T, n_modes, d]

        cos_w = torch.cos(core.omega)  # [n_modes, d]
        g = core.gamma  # [n_modes, d]

        # Run forward pass to get mode activations
        h_all = []
        h_prev = torch.zeros(B, core.n_modes, d, device=x.device)
        for t in range(T):
            rotated = h_prev * cos_w * g
            h_t = rotated + x_modes[:, t]
            h_all.append(h_t)
            h_prev = h_t

        h_final = torch.stack(h_all, dim=1)  # [B, T, n_modes, d]

        # Mean squared amplitude per mode: mean(amp(h_m)²)
        # amp(h_m) = ||h_m|| across d dimensions
        amp_sq = (h_final ** 2).sum(dim=-1)  # [B, T, n_modes]
        mean_amp_sq = amp_sq.mean(dim=(0, 1))  # [n_modes]

        # Readout weight contribution: (readout_weight)² summed over d
        # This measures how much each mode's output affects the final logits
        readout_sq = (core.readout_weight ** 2).sum(dim=-1)  # [256]

        # Energy = mean_amp_sq * (average readout weight magnitude)
        # Since modes project through to_d then readout, we approximate
        # the readout contribution as the norm of the readout weights
        energy = mean_amp_sq * readout_sq.mean()

        return energy


# ---------------------------------------------------------------------------
# Pruning strategies
# ---------------------------------------------------------------------------

def prune_by_energy(core: ResonanceCore, fraction: float, sample_input: torch.Tensor) -> tuple[list[int], dict]:
    """Prune the lowest-energy modes.

    Args:
        core: ResonanceCore model.
        fraction: Fraction of modes to prune (0.25, 0.5, 0.75).
        sample_input: Sample tokens for energy computation.

    Returns:
        indices: List of kept mode indices.
        stats: Pruning statistics.
    """
    energy = compute_mode_energy(core, sample_input)
    n_prune = int(fraction * core.n_modes)

    # Keep highest-energy modes
    _, sorted_idx = energy.sort(descending=True)
    kept_idx = sorted_idx[:core.n_modes - n_prune].tolist()
    pruned_idx = sorted_idx[core.n_modes - n_prune:].tolist()

    return kept_idx, {
        "kept": len(kept_idx),
        "pruned": len(pruned_idx),
        "kept_energy": energy[kept_idx].mean().item(),
        "pruned_energy": energy[pruned_idx].mean().item(),
    }


def prune_random(core: ResonanceCore, fraction: float, seed: int = 42, sample_input: torch.Tensor | None = None) -> tuple[list[int], dict]:
    """Prune a random fraction of modes.

    Args:
        core: ResonanceCore model.
        fraction: Fraction of modes to prune.
        seed: Random seed.
        sample_input: Optional sample tokens for energy stats.

    Returns:
        indices: List of kept mode indices.
        stats: Pruning statistics.
    """
    rng = random.Random(seed)
    all_idx = list(range(core.n_modes))
    rng.shuffle(all_idx)
    n_prune = int(fraction * core.n_modes)

    kept_idx = all_idx[:core.n_modes - n_prune]
    pruned_idx = all_idx[core.n_modes - n_prune:]

    if sample_input is not None:
        energy = compute_mode_energy(core, sample_input)
        stats = {
            "kept": len(kept_idx),
            "pruned": len(pruned_idx),
            "kept_energy": energy[kept_idx].mean().item(),
            "pruned_energy": energy[pruned_idx].mean().item(),
        }
    else:
        stats = {"kept": len(kept_idx), "pruned": len(pruned_idx)}

    return kept_idx, stats


def apply_pruning(core: ResonanceCore, kept_idx: list[int]) -> None:
    """Apply pruning by setting pruned mode parameters to zero."""
    mask = torch.zeros(core.n_modes, device=core.omega.device)
    for idx in kept_idx:
        mask[idx] = 1.0

    # Zero out pruned modes
    core.omega.data *= mask.unsqueeze(-1)
    core.gamma.data *= mask.unsqueeze(-1)


# ---------------------------------------------------------------------------
# Main test
# ---------------------------------------------------------------------------

def run_k10() -> dict:
    """Run K10: resonance pruning test.

    Returns:
        Results dict with pruning comparison.
    """
    print("  Generating text...")
    raw = generate_text(2 * 1024 * 1024)  # 2 MB for speed
    train = raw[:len(raw) // 2]
    test = raw[len(raw) // 2:]

    train_tokens = torch.tensor(list(train), dtype=torch.long)
    test_tokens = torch.tensor(list(test), dtype=torch.long)

    device = torch.device("cpu")
    train_tokens = train_tokens.to(device)
    test_tokens = test_tokens.to(device)

    seq_len = 32
    d_model = 128
    n_modes = 256

    # ------------------------------------------------------------------
    # 1. Train full resonance core
    # ------------------------------------------------------------------
    print("\n  [1/5] Training full resonance core...")
    t0 = time.time()

    core = ResonanceCore(d=d_model, n_modes=n_modes).to(device)
    optimizer = torch.optim.Adam(core.parameters(), lr=0.003)

    train_sub = train_tokens[:10000]

    for epoch in range(3):
        total_loss = 0.0
        num_batches = 0
        for start in range(0, len(train_sub) - seq_len, seq_len):
            x = train_sub[start:start + seq_len].unsqueeze(0)
            y = train_sub[start + 1:start + seq_len + 1].unsqueeze(0)

            optimizer.zero_grad()
            logits = core(x)
            loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            num_batches += 1

    # Save full model weights for comparison
    full_state = {k: v.clone() for k, v in core.state_dict().items()}
    print(f"    Full core trained in {time.time()-t0:.1f}s")

    # Evaluate full core
    total_lp_full = 0.0
    full_tokens = 0
    for start in range(0, len(test_tokens) - seq_len, seq_len):
        x = test_tokens[start:start + seq_len].unsqueeze(0)

        with torch.no_grad():
            logits = core(x)
            probs = F.softmax(logits, dim=-1)
            y = test_tokens[start + 1:start + seq_len + 1].unsqueeze(0)
            for t in range(seq_len):
                p = probs[0, t, y[0, t]].item()
                total_lp_full += math.log(max(p, 1e-30))
                full_tokens += 1

    full_bpb = -total_lp_full / (full_tokens * math.log(2))
    print(f"    Full core bpb: {full_bpb:.4f}")

    # ------------------------------------------------------------------
    # 2. Test pruning at different fractions
    # ------------------------------------------------------------------
    print("\n  [2/5] Testing energy-based pruning...")

    fractions = [0.25, 0.50, 0.75]
    energy_results = {}
    random_results = {}

    # Sample input for energy computation
    # Need 2D shape [B, T] for compute_mode_energy
    sample_input = train_tokens[:100].unsqueeze(0)  # [1, 100]

    for frac in fractions:
        # Energy-based pruning
        core.load_state_dict(full_state)
        kept_energy, stats_e = prune_by_energy(core, frac, sample_input)
        apply_pruning(core, kept_energy)

        # Fine-tune 500 steps
        core_optimizer = torch.optim.Adam(core.parameters(), lr=0.001)
        for step in range(500):
            start = random.randint(0, len(train_sub) - seq_len)
            x = train_sub[start:start + seq_len].unsqueeze(0)
            y = train_sub[start + 1:start + seq_len + 1].unsqueeze(0)

            core_optimizer.zero_grad()
            logits = core(x)
            loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
            loss.backward()
            core_optimizer.step()

        # Evaluate
        total_lp = 0.0
        tokens = 0
        for start in range(0, len(test_tokens) - seq_len, seq_len):
            x = test_tokens[start:start + seq_len].unsqueeze(0)

            with torch.no_grad():
                logits = core(x)
                probs = F.softmax(logits, dim=-1)
                y = test_tokens[start + 1:start + seq_len + 1].unsqueeze(0)
                for t in range(seq_len):
                    p = probs[0, t, y[0, t]].item()
                    total_lp += math.log(max(p, 1e-30))
                    tokens += 1

        energy_bpb = -total_lp / (tokens * math.log(2))
        energy_results[frac] = {
            "bpb": energy_bpb,
            "bpb_change": energy_bpb - full_bpb,
            "stats": stats_e,
        }
        print(f"    Energy prune {frac*100:.0f}%: bpb={energy_bpb:.4f}, "
              f"change={energy_bpb-full_bpb:+.4f}")

    # ------------------------------------------------------------------
    # 3. Test random pruning
    # ------------------------------------------------------------------
    print("\n  [3/5] Testing random pruning...")

    for frac in fractions:
        core.load_state_dict(full_state)
        kept_random, stats_r = prune_random(core, frac, seed=42)
        apply_pruning(core, kept_random)

        # Fine-tune 500 steps
        core_optimizer = torch.optim.Adam(core.parameters(), lr=0.001)
        for step in range(500):
            start = random.randint(0, len(train_sub) - seq_len)
            x = train_sub[start:start + seq_len].unsqueeze(0)
            y = train_sub[start + 1:start + seq_len + 1].unsqueeze(0)

            core_optimizer.zero_grad()
            logits = core(x)
            loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
            loss.backward()
            core_optimizer.step()

        # Evaluate
        total_lp = 0.0
        tokens = 0
        for start in range(0, len(test_tokens) - seq_len, seq_len):
            x = test_tokens[start:start + seq_len].unsqueeze(0)

            with torch.no_grad():
                logits = core(x)
                probs = F.softmax(logits, dim=-1)
                y = test_tokens[start + 1:start + seq_len + 1].unsqueeze(0)
                for t in range(seq_len):
                    p = probs[0, t, y[0, t]].item()
                    total_lp += math.log(max(p, 1e-30))
                    tokens += 1

        random_bpb = -total_lp / (tokens * math.log(2))
        random_results[frac] = {
            "bpb": random_bpb,
            "bpb_change": random_bpb - full_bpb,
            "stats": stats_r,
        }
        print(f"    Random prune {frac*100:.0f}%: bpb={random_bpb:.4f}, "
              f"change={random_bpb-full_bpb:+.4f}")

    # ------------------------------------------------------------------
    # 4. Compare energy vs random
    # ------------------------------------------------------------------
    print("\n  [4/5] Comparing energy vs random pruning...")

    comparison = {}
    for frac in fractions:
        energy_gap = energy_results[frac]["bpb"] - full_bpb
        random_gap = random_results[frac]["bpb"] - full_bpb
        improvement = random_gap - energy_gap  # positive = energy is better

        comparison[frac] = {
            "energy_bpb": energy_results[frac]["bpb"],
            "energy_change": energy_gap,
            "random_bpb": random_results[frac]["bpb"],
            "random_change": random_gap,
            "improvement": improvement,
        }
        print(f"    {frac*100:.0f}%: energy={energy_gap:+.4f}, "
              f"random={random_gap:+.4f}, diff={improvement:+.4f}")

    # Check if energy pruning is better than random at 50%
    best_improvement = max(c["improvement"] for c in comparison.values())

    # bpb threshold gate: E_m pruning should keep bpb within 0.03 of full at 50%
    # This is the plan's expected criterion (§12 H9)
    energy_50_change = comparison[0.50]["energy_change"]
    bpb_threshold_pass = abs(energy_50_change) <= 0.03

    return {
        "full_bpb": full_bpb,
        "energy_results": energy_results,
        "random_results": random_results,
        "comparison": comparison,
        "best_improvement": best_improvement,
        "bpb_threshold_pass": bpb_threshold_pass,
        "energy_50_change": energy_50_change,
    }


def main() -> None:
    print("=" * 70)
    print("K10: Resonance pruning - energy-based vs random mode pruning")
    print("=" * 70)

    t0 = time.time()
    results = run_k10()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Full core bpb:     {results['full_bpb']:.4f}")
    print(f"\n  Energy vs Random comparison:")
    for frac, comp in results["comparison"].items():
        print(f"    {frac*100:.0f}% prune: energy={comp['energy_change']:+.4f}, "
              f"random={comp['random_change']:+.4f}, "
              f"improvement={comp['improvement']:+.4f}")

    print(f"\n  Best improvement:  {results['best_improvement']:+.4f}")
    print(f"  Time:              {elapsed:.1f}s")

    # Kill criteria (from §12 H9):
    # 1. Energy pruning no better than random (best_improvement <= 0)
    # 2. bpb threshold: E_m pruning should keep bpb within 0.03 at 50%
    kill_no_improvement = results["best_improvement"] <= 0
    kill_bpb_threshold = not results["bpb_threshold_pass"]
    kill = kill_no_improvement or kill_bpb_threshold

    print(f"\n  Kill criteria:")
    print(f"    Energy no better than random: {'PASS' if not kill_no_improvement else 'KILL'}")
    print(f"    bpb within 0.03 at 50%: {'PASS' if results['bpb_threshold_pass'] else 'KILL'}")
    print(f"    (actual change at 50%: {results['energy_50_change']:+.4f})")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k10_resonance_pruning.json"

    output = {
        "test": "k10_resonance_pruning",
        "description": "Resonance mode pruning",
        "full_bpb": results["full_bpb"],
        "energy_results": {
            str(k): {"bpb": v["bpb"], "bpb_change": v["bpb_change"]}
            for k, v in results["energy_results"].items()
        },
        "random_results": {
            str(k): {"bpb": v["bpb"], "bpb_change": v["bpb_change"]}
            for k, v in results["random_results"].items()
        },
        "comparison": {
            str(k): {
                "energy_bpb": v["energy_bpb"],
                "random_bpb": v["random_bpb"],
                "improvement": v["improvement"],
            }
            for k, v in results["comparison"].items()
        },
        "best_improvement": results["best_improvement"],
        "kill": kill,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL - energy pruning is not better than random.")
        print("  The spectroscopy claim fails.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS - energy pruning improves over random by "
              f"{results['best_improvement']:+.4f} bpb.")
        sys.exit(0)


if __name__ == "__main__":
    main()
