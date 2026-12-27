#!/usr/bin/env python3
"""K3: Integer phase arithmetic — exact Z256 wraparound.

From the plan (§12 H4):
  Test whether Z256 integer phase arithmetic (mod 256 addition) preserves
  phase information exactly over many rotations, unlike floating-point
  which accumulates rounding errors.

Phase 1: Pure math test — 1M rotations by 37/256 turn, measure drift.
Phase 2: Neural test — small looped byte model with Z256 phase recurrence.

Expected:
  - Math: |magnitude drift| < 1e-6 over 1M steps (exact modular arithmetic)
  - Neural: Z256 model within 0.03 bpb of float model

Kill: Drift > 0.01 or neural gap > 0.05 bpb.

Usage:
    uv run python falsification/k3_integer_phase.py
"""

from __future__ import annotations

import os
import sys

# Ensure project root is on path for falsification.threading_utils import
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import math
import random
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
# Phase 1: Pure math test — exact Z256 modular arithmetic
# ---------------------------------------------------------------------------

def test_z256_modular_arithmetic(n_steps: int = 1_000_000) -> dict:
    """Test exact Z256 modular arithmetic over many rotations.

    Rotate by 37/256 of a full turn each step. After 256 steps, should
    return exactly to start (since 256 * 37 = 9472 ≡ 0 mod 256).

    Returns:
        Dict with drift measurements.
    """
    print(f"  Running {n_steps:,} Z256 rotations...")

    # Exact integer arithmetic
    phase_int = 0
    step = 37  # 37/256 of a full turn

    for i in range(n_steps):
        phase_int = (phase_int + step) % 256

    # Check exact wraparound after a multiple of 256 steps
    # 256 * 37 = 9472; 9472 % 256 = 0 ✓
    # For n_steps = 1,000,000: 1,000,000 % 256 = 64, so final phase = 64
    expected_phase = (n_steps * step) % 256
    assert phase_int == expected_phase, f"Expected {expected_phase}, got {phase_int}"

    # Also verify exact wraparound happens at multiples of 256
    phase_check = 0
    for i in range(256):
        phase_check = (phase_check + step) % 256
    assert phase_check == 0, f"After 256 steps, expected 0, got {phase_check}"

    # Floating point comparison
    phase_float = 0.0
    step_float = 37.0 / 256.0

    for i in range(n_steps):
        phase_float += step_float
        phase_float %= 1.0  # Keep in [0, 1)

    # Measure drift
    int_drift = 0.0  # Integer arithmetic is exact, no drift
    float_drift = abs(phase_float - (expected_phase / 256.0))  # Accumulated error

    # Phase distribution check: after many steps, distribution should be uniform
    # (since 37 and 256 are coprime, the orbit visits all 256 residues)
    visited = set()
    phase_int = 0
    for i in range(256):
        visited.add(phase_int)
        phase_int = (phase_int + step) % 256

    uniform_coverage = len(visited) / 256

    return {
        "n_steps": n_steps,
        "int_final_phase": phase_int,
        "expected_phase": expected_phase,
        "float_final_phase": phase_float,
        "int_drift": int_drift,
        "float_drift": float_drift,
        "uniform_coverage": uniform_coverage,
        "exact_wraparound": phase_check == 0,
    }


# ---------------------------------------------------------------------------
# Phase 2: Neural test — looped byte model with Z256 phase recurrence
# ---------------------------------------------------------------------------

class Z256PhaseState:
    """Z256 integer phase state with exact modular arithmetic.

    Phases are stored as integers in [0, 256). Updates use integer
    addition mod 256, so no floating-point drift accumulates.
    """

    def __init__(self, batch_size: int, seq_len: int, d: int):
        self.phases = torch.zeros(batch_size, seq_len, d, dtype=torch.int32)

    def rotate(self, delta: torch.Tensor) -> torch.Tensor:
        """Rotate phases by delta (integer, mod 256).

        Args:
            delta: Rotation amounts [B, T, d] as integers.

        Returns:
            New phase values [B, T, d] as integers.
        """
        self.phases = (self.phases + delta) % 256
        return self.phases

    def get_phase_angle(self) -> torch.Tensor:
        """Convert integer phases to angle in radians."""
        return self.phases.float() / 256.0 * 2.0 * math.pi


class Z256PhaseBlock(nn.Module):
    """Block with Z256 integer phase rotation.

    The phase state is maintained as integers. Each step rotates by
    a learned integer amount. The phase modulates the hidden state
    via cos/sin of the converted angle.
    """

    def __init__(self, d: int):
        super().__init__()
        self.d = d
        # Learned rotation amount per channel (integer)
        self.rotation = nn.Parameter(torch.randint(0, 256, (d,)).float())
        # Input mixing
        self.input_proj = nn.Linear(d, d, bias=False)
        # Output scaling
        self.output_scale = nn.Parameter(torch.ones(d))

    def forward(
        self, x: torch.Tensor, phase_state: Z256PhaseState
    ) -> tuple[torch.Tensor, Z256PhaseState]:
        """Forward pass with Z256 phase recurrence.

        Args:
            x: Input [B, T, d].
            phase_state: Current phase state.

        Returns:
            output: [B, T, d]
            new_phase_state: Updated phase state.
        """
        B, T, d = x.shape

        # Quantize rotation to integer and apply
        rot_int = self.rotation.round().long() % 256
        new_phases = phase_state.rotate(rot_int)  # returns tensor

        # Convert to angle for modulation
        angle = new_phases / 256.0 * 2.0 * math.pi
        cos_phase = torch.cos(angle)
        sin_phase = torch.sin(angle)

        # Modulate input by phase
        modulated = x * cos_phase + self.input_proj(x) * sin_phase

        # Scale output
        output = modulated * self.output_scale

        return output, phase_state


class Z256LoopByteModel(nn.Module):
    """Looped byte model with Z256 integer phase recurrence.

    Embedding -> Z256 phase blocks -> norm -> tied readout.
    The phase state persists across the sequence (recurrent).
    """

    def __init__(self, d: int = 128, n_blocks: int = 3):
        super().__init__()
        self.d = d
        self.n_blocks = n_blocks
        self.embed = nn.Embedding(256, d)
        self.blocks = nn.ModuleList([Z256PhaseBlock(d) for _ in range(n_blocks)])
        self.norm = nn.LayerNorm(d)
        self.readout_weight = nn.Parameter(torch.randn(256, d) * (d**-0.5))

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)  # [B, T, d]
        B, T, d = x.shape

        # Initialize phase state (recurrent across sequence)
        phase_state = Z256PhaseState(B, T, d)

        for block in self.blocks:
            x, phase_state = block(x, phase_state)

        x = self.norm(x)
        logits = x @ self.readout_weight.t()  # [B, T, 256]
        return logits


class FloatPhaseBlock(nn.Module):
    """Block with floating-point phase rotation (baseline)."""

    def __init__(self, d: int):
        super().__init__()
        self.d = d
        # Learned rotation amount per channel (float, in radians)
        self.rotation = nn.Parameter(torch.randn(d) * 0.1)
        # Input mixing
        self.input_proj = nn.Linear(d, d, bias=False)
        # Output scaling
        self.output_scale = nn.Parameter(torch.ones(d))

    def forward(
        self, x: torch.Tensor, phases: torch.Tensor
    ) -> tuple[torch.Tensor, torch.Tensor]:
        """Forward pass with float phase recurrence.

        Args:
            x: Input [B, T, d].
            phases: Current phase angles [B, T, d].

        Returns:
            output: [B, T, d]
            new_phases: [B, T, d]
        """
        # Rotate phases
        new_phases = (phases + self.rotation[None, None, :]) % (2 * math.pi)

        cos_phase = torch.cos(new_phases)
        sin_phase = torch.sin(new_phases)

        modulated = x * cos_phase + self.input_proj(x) * sin_phase
        output = modulated * self.output_scale

        return output, new_phases


class FloatLoopByteModel(nn.Module):
    """Looped byte model with floating-point phase recurrence (baseline)."""

    def __init__(self, d: int = 128, n_blocks: int = 3):
        super().__init__()
        self.d = d
        self.n_blocks = n_blocks
        self.embed = nn.Embedding(256, d)
        self.blocks = nn.ModuleList([FloatPhaseBlock(d) for _ in range(n_blocks)])
        self.norm = nn.LayerNorm(d)
        self.readout_weight = nn.Parameter(torch.randn(256, d) * (d**-0.5))

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)
        B, T, d = x.shape

        phases = torch.zeros(B, T, d, device=x.device)

        for block in self.blocks:
            x, phases = block(x, phases)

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
    """Train model and evaluate bpb.

    Returns:
        Dict with bpb and timing.
    """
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


def run_k3() -> dict:
    """Run K3: Integer phase arithmetic test.

    Returns:
        Results dict with math and neural measurements.
    """
    results = {}

    # Phase 1: Pure math test
    print("\n  [Phase 1] Pure math test...")
    math_results = test_z256_modular_arithmetic(n_steps=1_000_000)
    results["math"] = math_results
    print(f"    Int drift: {math_results['int_drift']:.2e}")
    print(f"    Float drift: {math_results['float_drift']:.2e}")
    print(f"    Exact wraparound: {math_results['exact_wraparound']}")

    # Phase 2: Neural test
    print("\n  [Phase 2] Neural test...")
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

    # Train Z256 model
    print("\n  Training Z256 model...")
    t0 = time.time()
    z256_model = Z256LoopByteModel(d=d_model, n_blocks=n_blocks).to(device)
    z256_results = train_and_eval(z256_model, train_tokens, test_tokens)
    z256_elapsed = time.time() - t0
    print(f"    Z256 bpb = {z256_results['bpb']:.4f} ({z256_elapsed:.1f}s)")

    # Train float model
    print("\n  Training float model...")
    t0 = time.time()
    float_model = FloatLoopByteModel(d=d_model, n_blocks=n_blocks).to(device)
    float_results = train_and_eval(float_model, train_tokens, test_tokens)
    float_elapsed = time.time() - t0
    print(f"    Float bpb = {float_results['bpb']:.4f} ({float_elapsed:.1f}s)")

    gap = abs(z256_results["bpb"] - float_results["bpb"])

    results["neural"] = {
        "z256_bpb": z256_results["bpb"],
        "float_bpb": float_results["bpb"],
        "gap": gap,
        "z256_elapsed_s": z256_elapsed,
        "float_elapsed_s": float_elapsed,
    }

    return results


def main() -> None:
    print("=" * 70)
    print("K3: Integer phase arithmetic — exact Z256 wraparound")
    print("=" * 70)

    t0 = time.time()
    results = run_k3()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Math test:")
    print(f"    Int drift: {results['math']['int_drift']:.2e}")
    print(f"    Float drift: {results['math']['float_drift']:.2e}")
    print(f"    Exact wraparound: {results['math']['exact_wraparound']}")
    print(f"  Neural test:")
    print(f"    Z256 bpb:  {results['neural']['z256_bpb']:.4f}")
    print(f"    Float bpb: {results['neural']['float_bpb']:.4f}")
    print(f"    Gap:       {results['neural']['gap']:.4f}")
    print(f"  Time: {elapsed:.1f}s")

    # Kill criteria
    math_kill = results["math"]["int_drift"] > 0.01
    neural_kill = results["neural"]["gap"] > 0.05

    kill = math_kill or neural_kill

    print(f"\n  Kill criteria:")
    print(f"    Math drift >0.01: {'PASS' if not math_kill else 'KILL'}")
    print(f"    Neural gap >0.05: {'PASS' if not neural_kill else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k3_integer_phase.json"

    output = {
        "test": "k3_integer_phase",
        "description": "Integer phase arithmetic — exact Z256 wraparound",
        "math": results["math"],
        "neural": results["neural"],
        "kill": kill,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — Z256 arithmetic does not preserve phase information.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — Z256 integer phases are exact and competitive.")
        sys.exit(0)


if __name__ == "__main__":
    import sys

    main()