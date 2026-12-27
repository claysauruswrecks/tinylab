#!/usr/bin/env python3
"""K4: Memory + net hybrid — standard model with memory logits.

From the plan (§12 H10):
  Train standard model (d256 l3 w64, ~1.5M params), add memory
  logits as input to logistic mixer. Compare: memory-only, net-only, hybrid.

Expected: Hybrid ≤ min(memory_bpb, net_bpb) − 0.05 bpb.
Kill: Hybrid > max(memory_bpb, net_bpb) or no improvement over best single.

Usage:
    uv run python falsification/k4_hybrid.py
"""

from __future__ import annotations

# Set threading BEFORE importing torch (must happen first)
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import json
import math
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import torch
import torch.nn as nn
import torch.nn.functional as F

# Set PyTorch thread count to use all 12 performance cores
torch.set_num_threads(12)

from tinylab.model.core import Model
from tinylab.config import ModelConfig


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
# Memory model (simple n-gram for baseline)
# ---------------------------------------------------------------------------

class SimpleMemory:
    """Simple n-gram memory for baseline comparison."""

    def __init__(self, order: int = 4):
        self.order = order
        self.counts: dict = {}
        self.total: dict = {}

    def fit(self, data: bytes) -> None:
        from collections import defaultdict
        self.counts = defaultdict(lambda: defaultdict(int))
        self.total = defaultdict(int)

        for i in range(self.order, len(data)):
            ctx = tuple(data[i - self.order : i])
            nxt = data[i]
            self.counts[ctx][nxt] += 1
            self.total[ctx] += 1

    def predict_logits(self, ctx_bytes: tuple[int, ...]) -> torch.Tensor:
        """Predict log-probs for next byte given context."""
        ctx = tuple(ctx_bytes[-self.order :])
        counts = self.counts.get(ctx, {})
        total = self.total.get(ctx, 0)

        logits = torch.zeros(256)
        if total == 0:
            return logits  # Uniform

        for b in range(256):
            c = counts.get(b, 0)
            p = (c + 1) / (total + 256)
            logits[b] = math.log(p)

        return logits

    def evaluate_bpb(self, data: bytes) -> float:
        """Evaluate bpb on held-out data."""
        total_lp = 0.0
        n_tokens = 0

        for i in range(self.order, len(data)):
            ctx = tuple(data[i - self.order : i])
            nxt = data[i]
            logits = self.predict_logits(ctx)
            p = torch.softmax(logits, dim=0)[nxt].item()
            total_lp += math.log(max(p, 1e-30))
            n_tokens += 1

        return -total_lp / (n_tokens * math.log(2)) if n_tokens > 0 else float("inf")


# ---------------------------------------------------------------------------
# Hybrid model: composition model + memory logits
# ---------------------------------------------------------------------------

class HybridModel(nn.Module):
    """Standard model with memory logits mixed in.

    The standard model produces logits from the neural pathway.
    Memory produces logits from n-gram statistics.
    A learned scalar gate blends them: logits = α * net_logits + (1-α) * mem_logits.
    """

    def __init__(self, std_model: Model, memory: SimpleMemory):
        super().__init__()
        self.std_model = std_model
        self.memory = memory
        # Learned gate (sigmoid output in [0, 1])
        self.gate = nn.Parameter(torch.tensor(0.0))  # sigmoid(0) = 0.5

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        """Forward pass.

        Args:
            idx: Input token indices [B, T].

        Returns:
            Blended logits [B, T, 256].
        """
        # Neural pathway (use body + tied_logits interface)
        mask = torch.ones_like(idx)
        h = self.std_model.body(idx, mask)
        net_logits = self.std_model.tied_logits(h)  # [B, T, 256]

        # Memory pathway (per-position n-gram prediction)
        B, T = idx.shape
        mem_logits = torch.zeros(B, T, 256, device=idx.device)
        for b in range(B):
            for t in range(T):
                if t >= self.memory.order:
                    ctx = tuple(idx[b, t - self.memory.order : t].tolist())
                    mem_logits[b, t] = self.memory.predict_logits(ctx)

        # Blend
        alpha = torch.sigmoid(self.gate)
        blended = alpha * net_logits + (1 - alpha) * mem_logits

        return blended


# ---------------------------------------------------------------------------
# Main test
# ---------------------------------------------------------------------------

def create_standard_model() -> Model:
    """Create standard model matching d256 l3 w64 spec."""
    config = ModelConfig(
        d_model=256,
        d_ff=256,
        n_layers=3,
        vocab_size=256,
        d_head=64,
        kv_heads=1,
        q_heads=2,
        window=64,
        layer_types=("swa", "swa", "swa"),
    )
    model = Model(config)
    return model


def train_model(
    model: nn.Module,
    train_tokens: torch.Tensor,
    test_tokens: torch.Tensor,
    seq_len: int = 64,
    epochs: int = 2,
    lr: float = 0.001,
) -> dict:
    """Train model and evaluate bpb."""
    device = next(model.parameters()).device
    optimizer = torch.optim.Adam(model.parameters(), lr=lr)

    train_sub = train_tokens[:20000]

    for epoch in range(epochs):
        total_loss = 0.0
        num_batches = 0
        for start in range(0, len(train_sub) - seq_len, seq_len):
            x = train_sub[start : start + seq_len].unsqueeze(0)
            y = train_sub[start + 1 : start + seq_len + 1].unsqueeze(0)

            optimizer.zero_grad()
            # Handle both standard Model (body+tied_logits) and HybridModel (forward)
            if hasattr(model, 'body') and hasattr(model, 'tied_logits'):
                mask = torch.ones_like(x)
                h = model.body(x, mask)
                logits = model.tied_logits(h[:, -1, :])
                loss = F.cross_entropy(logits, y[:, -1])
            else:
                # HybridModel has forward(idx) -> logits
                logits = model(x)
                loss = F.cross_entropy(logits[:, -1, :], y[:, -1])
            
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
            if hasattr(model, 'body') and hasattr(model, 'tied_logits'):
                mask = torch.ones_like(x)
                h = model.body(x, mask)
                logits = model.tied_logits(h[:, -1, :])
            else:
                logits = model(x)[:, -1, :]
            
            probs = F.softmax(logits, dim=-1)
            p = probs[0, y[0, -1]].item()
            total_lp += math.log(max(p, 1e-30))
            tokens += 1

    bpb = -total_lp / (tokens * math.log(2))
    return {"bpb": bpb, "tokens": tokens}


def run_k4() -> dict:
    """Run K4: Memory + net hybrid test.

    Returns:
        Results dict with memory-only, net-only, and hybrid bpb.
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

    results = {}

    # 1. Memory-only baseline
    print("\n  [1/3] Memory-only baseline...")
    memory = SimpleMemory(order=4)
    memory.fit(train)
    mem_bpb = memory.evaluate_bpb(test)
    print(f"    Memory bpb = {mem_bpb:.4f}")
    results["memory_only"] = {"bpb": mem_bpb}

    # 2. Net-only baseline (standard model)
    print("\n  [2/3] Net-only baseline (standard model)...")
    t0 = time.time()
    std_model = create_standard_model()
    std_model = std_model.to(device)
    n_params = sum(p.numel() for p in std_model.parameters())
    print(f"    Standard model params: {n_params:,}")

    net_results = train_model(std_model, train_tokens, test_tokens)
    net_elapsed = time.time() - t0
    print(f"    Net bpb = {net_results['bpb']:.4f} ({net_elapsed:.1f}s)")
    results["net_only"] = {**net_results, "n_params": n_params}

    # 3. Hybrid
    print("\n  [3/3] Hybrid (standard model + memory)...")
    t0 = time.time()
    # Re-create standard model (fresh init for fair comparison)
    std_model2 = create_standard_model()
    std_model2 = std_model2.to(device)
    memory2 = SimpleMemory(order=4)
    memory2.fit(train)

    hybrid_model = HybridModel(std_model2, memory2)
    hybrid_model = hybrid_model.to(device)

    hybrid_results = train_model(hybrid_model, train_tokens, test_tokens)
    hybrid_elapsed = time.time() - t0
    print(f"    Hybrid bpb = {hybrid_results['bpb']:.4f} ({hybrid_elapsed:.1f}s)")
    results["hybrid"] = {**hybrid_results, "n_params": n_params}

    # Analysis
    best_single = min(mem_bpb, net_results["bpb"])
    improvement = best_single - hybrid_results["bpb"]

    return {
        **results,
        "best_single_bpb": best_single,
        "improvement": improvement,
    }


def main() -> None:
    print("=" * 70)
    print("K4: Memory + net hybrid — standard model with memory logits")
    print("=" * 70)

    t0 = time.time()
    results = run_k4()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Memory-only bpb:  {results['memory_only']['bpb']:.4f}")
    print(f"  Net-only bpb:     {results['net_only']['bpb']:.4f}")
    print(f"  Hybrid bpb:       {results['hybrid']['bpb']:.4f}")
    print(f"  Best single:      {results['best_single_bpb']:.4f}")
    print(f"  Improvement:      {results['improvement']:.4f}")
    print(f"  Time: {elapsed:.1f}s")

    # Kill criteria:
    # 1. Hybrid > max(memory_bpb, net_bpb) — hybrid is worse than worst single
    # 2. No improvement over best single (improvement <= 0)
    max_single = max(results["memory_only"]["bpb"], results["net_only"]["bpb"])
    kill = results["hybrid"]["bpb"] > max_single or results["improvement"] <= 0

    print(f"\n  Kill criteria:")
    print(f"    Hybrid > worst single: {'PASS' if results['hybrid']['bpb'] <= max_single else 'KILL'}")
    print(f"    Improvement > 0: {'PASS' if results['improvement'] > 0 else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k4_hybrid.json"

    output = {
        "test": "k4_hybrid",
        "description": "Memory + net hybrid — standard model with memory logits",
        "memory_only_bpb": results["memory_only"]["bpb"],
        "net_only_bpb": results["net_only"]["bpb"],
        "hybrid_bpb": results["hybrid"]["bpb"],
        "best_single_bpb": results["best_single_bpb"],
        "improvement": results["improvement"],
        "n_params": results["net_only"].get("n_params", 0),
        "kill": kill,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill:
        print(f"\n  VERDICT: KILL — Hybrid does not improve over single components.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — Hybrid improves by {results['improvement']:.4f} bpb.")
        sys.exit(0)


if __name__ == "__main__":
    main()