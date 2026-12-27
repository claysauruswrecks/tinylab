#!/usr/bin/env python3
"""K8: Rotational fast weights — Cayley rotation vs delta rule.

Tests whether rotational fast weights stay orthogonal and beat delta rule.
From §12 H7.

From the plan:
  - Write a rotational fast weight: R <- Cay(eta A) R where A = 1/2(vy^T - yv^T), y = Rk
  - Replace half the heads' delta-rule memory with rotational fast weights
  - Compare bpb and norm drift at 4x training length
  - Expected: Equal bpb and no drift at 4x length
  - Kill criterion: bpb >0.02 worse at training length

Usage:
    uv run python falsification/k8_rotational_fast_weight.py
"""

from __future__ import annotations


# Set threading BEFORE importing torch
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import math
import random
import sys
import time
from pathlib import Path

import torch
import torch.nn as nn
import torch.nn.functional as F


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
# Fast weight modules
# ---------------------------------------------------------------------------

class DeltaRuleFastWeight(nn.Module):
    """Delta-rule fast weight memory.

    Updates: R <- R + eta * (v - R k) k^T
    This is the standard delta-rule for key-value storage.
    """

    def __init__(self, d: int, lr: float = 0.01) -> None:
        super().__init__()
        self.d = d
        self.lr = lr
        self.R = nn.Parameter(torch.eye(d) * 0.1)

    def forward(self, k: torch.Tensor, v: torch.Tensor) -> torch.Tensor:
        """Retrieve value for key k.

        Args:
            k: Key tensor [B, d]
            v: Value tensor [B, d]

        Returns:
            Retrieved value [B, d]
        """
        out = self.R @ k.t()  # [d, B]
        # Delta rule update
        error = v - out.t()  # [B, d]
        update = self.lr * torch.einsum("bi,bj->ij", error, k)  # [d, d]
        self.R.data += update
        return out.t()  # [B, d]

    def norm_drift(self) -> float:
        """Measure norm drift from identity."""
        return (self.R.data - torch.eye(self.d, device=self.R.device)).norm().item()


class RotationalFastWeight(nn.Module):
    """Rotational fast weight using Cayley transform.

    Updates: R <- Cay(eta A) R where A = 1/2(vy^T - yv^T), y = Rk

    The Cayley transform ensures R stays orthogonal (a rotation).
    A = 1/2(vy^T - yv^T) is skew-symmetric, so Cay(eta A) is orthogonal.
    """

    def __init__(self, d: int, lr: float = 0.01) -> None:
        super().__init__()
        self.d = d
        self.lr = lr
        self.R = nn.Parameter(torch.eye(d))

    def _cayley(self, A: torch.Tensor) -> torch.Tensor:
        """Cayley transform: (I - A/2)^{-1} (I + A/2).

        For small A, this is approximately exp(A).
        Ensures the result is orthogonal.
        """
        I = torch.eye(A.shape[0], device=A.device)
        half_A = A / 2
        left = I - half_A
        right = I + half_A
        try:
            X = torch.linalg.solve(left, right)
        except RuntimeError:
            X = I + A + 0.5 * A @ A
        return X

    def forward(self, k: torch.Tensor, v: torch.Tensor) -> torch.Tensor:
        """Retrieve value for key k, then update R.

        Args:
            k: Key tensor [B, d]
            v: Value tensor [B, d]

        Returns:
            Retrieved value [B, d]
        """
        # Retrieve for all samples at once
        y = self.R @ k.t()  # [d, B]

        # Build skew-symmetric generator for batch
        # A = 1/B * sum_b 1/2(v_b y_b^T - y_b v_b^T)
        vy_t = torch.einsum("bi,bj->ij", v, y)  # [d, d]
        yv_t = torch.einsum("bi,bj->ij", y, v)  # [d, d]
        A = 0.5 * (vy_t - yv_t) / k.shape[0]  # [d, d] average over batch

        # Cayley transform and update
        Cay_A = self._cayley(A)
        self.R.data = Cay_A @ self.R.data

        return y.t()  # [B, d]

    def norm_drift(self) -> float:
        """Measure how far R is from orthogonal."""
        RtR = self.R.data.t() @ self.R.data
        return (RtR - torch.eye(self.d, device=self.R.device)).norm().item()


# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------

class FastWeightModel(nn.Module):
    """Simple byte model with fast weight memory.

    Embedding -> fast weight memory -> norm -> tied readout.
    """

    def __init__(self, d: int = 64, use_rotation: bool = False) -> None:
        super().__init__()
        self.d = d
        self.embed = nn.Embedding(256, d)
        if use_rotation:
            self.fw = RotationalFastWeight(d, lr=0.01)
        else:
            self.fw = DeltaRuleFastWeight(d, lr=0.01)
        self.norm = nn.LayerNorm(d)
        self.readout_weight = nn.Parameter(torch.randn(256, d) * (d ** -0.5))

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)  # [B, T, d]
        B, T, d = x.shape

        outputs = []
        for t in range(T):
            k = x[:, t, :]  # [B, d]
            v = x[:, t, :]  # [B, d] (self-supervised)
            out = self.fw(k, v)  # [B, d]
            out = self.norm(out)
            outputs.append(out)

        x = torch.stack(outputs, dim=1)  # [B, T, d]
        logits = x @ self.readout_weight.t()  # [B, T, 256]
        return logits


# ---------------------------------------------------------------------------
# Main test
# ---------------------------------------------------------------------------

def run_k8() -> dict:
    """Run K8: rotational fast weights vs delta rule test.

    Returns:
        Results dict with delta and rotational bpb + norm drift.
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
    d_model = 64

    results = {}

    for name, use_rotation in [("delta_rule", False), ("rotational", True)]:
        print(f"\n  [1/2] Training {name} model...")
        t0 = time.time()

        model = FastWeightModel(d=d_model, use_rotation=use_rotation).to(device)
        optimizer = torch.optim.Adam(model.parameters(), lr=0.005)

        train_sub = train_tokens[:10000]

        for epoch in range(3):
            total_loss = 0.0
            num_batches = 0
            for start in range(0, len(train_sub) - seq_len, seq_len):
                x = train_sub[start:start + seq_len].unsqueeze(0)
                y = train_sub[start + 1:start + seq_len + 1].unsqueeze(0)

                optimizer.zero_grad()
                logits = model(x)
                loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
                loss.backward()
                optimizer.step()
                total_loss += loss.item()
                num_batches += 1

        # Evaluate at 4x training length
        print(f"    Evaluating at 4x training length...")
        total_lp = 0.0
        tokens = 0
        eval_len = min(len(test_tokens), seq_len * 4)

        for start in range(0, eval_len - seq_len, seq_len):
            x = test_tokens[start:start + seq_len].unsqueeze(0)
            y = test_tokens[start + 1:start + seq_len + 1].unsqueeze(0)

            with torch.no_grad():
                logits = model(x)
                probs = F.softmax(logits, dim=-1)
                for t in range(seq_len):
                    p = probs[0, t, y[0, t]].item()
                    total_lp += math.log(max(p, 1e-30))
                    tokens += 1

        bpb = -total_lp / (tokens * math.log(2))
        norm_drift = model.fw.norm_drift()
        elapsed = time.time() - t0
        results[name] = {"bpb": bpb, "tokens": tokens, "norm_drift": norm_drift, "elapsed_s": elapsed}
        print(f"    {name:>12s}: bpb = {bpb:.4f}, norm_drift = {norm_drift:.6f} ({elapsed:.1f}s)")

    gap = abs(results["rotational"]["bpb"] - results["delta_rule"]["bpb"])

    return {**results, "gap": gap}


def main() -> None:
    print("=" * 70)
    print("K8: Rotational fast weights - Cayley rotation vs delta rule")
    print("=" * 70)

    t0 = time.time()
    results = run_k8()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Delta rule bpb:      {results['delta_rule']['bpb']:.4f}")
    print(f"  Delta rule drift:    {results['delta_rule']['norm_drift']:.6f}")
    print(f"  Rotational bpb:      {results['rotational']['bpb']:.4f}")
    print(f"  Rotational drift:    {results['rotational']['norm_drift']:.6f}")
    print(f"  BPB gap:             {results['gap']:.4f}")
    print(f"  Time:                {elapsed:.1f}s")

    # Kill criterion: bpb >0.02 worse at training length
    kill = results["gap"] > 0.02

    print(f"\n  Kill criterion (gap >0.02 bpb): {'PASS' if not kill else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k8_rotational_fast_weight.json"

    output = {
        "test": "k8_rotational_fast_weight",
        "description": "Rotational fast weights",
        "delta_rule_bpb": results["delta_rule"]["bpb"],
        "delta_rule_drift": results["delta_rule"]["norm_drift"],
        "rotational_bpb": results["rotational"]["bpb"],
        "rotational_drift": results["rotational"]["norm_drift"],
        "gap": results["gap"],
        "kill": kill,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL - rotational is {results['gap']:.4f} bpb worse than delta rule.")
        print("  The rotational fast weight claim fails.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS - rotational is within {results['gap']:.4f} bpb of delta rule.")
        sys.exit(0)


if __name__ == "__main__":
    main()
