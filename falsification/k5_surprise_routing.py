#!/usr/bin/env python3
"""K5: Surprise routing — skip the net when memory handles the byte.

Tests whether surprise routing can skip the net for easy bytes.
From §12 H3: the net only needs to think about hard bytes.

From the plan:
  - Run the K4 hybrid at inference
  - For each byte, if the memory's top prediction has p > 0.8, use memory alone
  - Otherwise, blend memory + net
  - Expected: >=35% skip at <=0.01 bpb loss
  - Kill criterion: If loss >0.03 bpb at 25% skip rate, keep the net on every byte

Usage:
    uv run python falsification/k5_surprise_routing.py
"""

from __future__ import annotations


# Set threading BEFORE importing torch
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["NUMEXPR_NUM_THREADS"] = "12"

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

from falsification.memory_model import CountMemory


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
# Neural net model
# ---------------------------------------------------------------------------

class SimpleByteNet(nn.Module):
    """Simple byte prediction network."""

    def __init__(self, d: int = 128, hidden: int = 256) -> None:
        super().__init__()
        self.embed = nn.Embedding(256, d)
        self.fc1 = nn.Linear(d, hidden)
        self.fc2 = nn.Linear(hidden, hidden)
        self.fc3 = nn.Linear(hidden, 256)
        self.relu = nn.ReLU()

    def forward(self, idx: torch.Tensor) -> torch.Tensor:
        x = self.embed(idx)
        x = self.relu(self.fc1(x))
        x = self.relu(self.fc2(x))
        return self.fc3(x)


# ---------------------------------------------------------------------------
# Main test
# ---------------------------------------------------------------------------

def run_k5() -> dict:
    """Run K5: surprise routing test.

    Returns:
        Results dict with routing statistics.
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

    # ------------------------------------------------------------------
    # 1. Train memory
    # ------------------------------------------------------------------
    print("\n  [1/5] Training memory...")
    t0 = time.time()

    memory = CountMemory(max_contexts=200000, max_orders=6, smoothing=1.0)
    context: list[int] = []
    for byte in train:
        if context:
            memory.record(context, byte)
        context.append(byte)
        if len(context) > 64:
            context = context[-64:]

    print(f"    Memory trained in {time.time()-t0:.1f}s")

    # ------------------------------------------------------------------
    # 2. Train net
    # ------------------------------------------------------------------
    print("\n  [2/5] Training net...")
    t0 = time.time()

    net = SimpleByteNet(d=128, hidden=256).to(device)
    optimizer = torch.optim.Adam(net.parameters(), lr=0.005)

    train_sub = train_tokens[:10000]

    for epoch in range(3):
        total_loss = 0.0
        num_batches = 0
        for start in range(0, len(train_sub) - seq_len, seq_len):
            x = train_sub[start:start + seq_len].unsqueeze(0)
            y = train_sub[start + 1:start + seq_len + 1].unsqueeze(0)

            optimizer.zero_grad()
            logits = net(x)
            loss = F.cross_entropy(logits.reshape(-1, 256), y.reshape(-1))
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            num_batches += 1

    print(f"    Net trained in {time.time()-t0:.1f}s")

    # ------------------------------------------------------------------
    # 3. Evaluate baseline hybrid (always use both)
    # ------------------------------------------------------------------
    print("\n  [3/5] Baseline hybrid (no routing)...")
    t0 = time.time()

    total_lp_hybrid = 0.0
    hybrid_tokens = 0

    for start in range(0, len(test_tokens) - seq_len, seq_len):
        x = test_tokens[start:start + seq_len].unsqueeze(0)
        y = test_tokens[start + 1:start + seq_len + 1].unsqueeze(0)

        with torch.no_grad():
            net_probs = F.softmax(net(x), dim=-1)

        # Get memory probs
        for t in range(seq_len):
            ctx = list(test[start + t - min(t, 64):start + t])
            mem_probs = memory.predict(ctx)

            # Blend: 50/50 mixture
            blended = 0.5 * torch.tensor(mem_probs) + 0.5 * net_probs[0, t]
            p = blended[y[0, t]].item()
            total_lp_hybrid += math.log(max(p, 1e-30))
            hybrid_tokens += 1

    hybrid_bpb = -total_lp_hybrid / (hybrid_tokens * math.log(2))
    print(f"    Hybrid bpb: {hybrid_bpb:.4f} ({time.time()-t0:.1f}s)")

    # ------------------------------------------------------------------
    # 4. Evaluate with surprise routing at different thresholds
    # ------------------------------------------------------------------
    print("\n  [4/5] Testing surprise routing at different thresholds...")

    thresholds = [0.5, 0.6, 0.7, 0.8, 0.9]
    routing_results = {}

    for threshold in thresholds:
        total_lp = 0.0
        tokens = 0
        skipped = 0
        routed = 0

        for start in range(0, len(test_tokens) - seq_len, seq_len):
            x = test_tokens[start:start + seq_len].unsqueeze(0)
            y = test_tokens[start + 1:start + seq_len + 1].unsqueeze(0)

            with torch.no_grad():
                net_probs = F.softmax(net(x), dim=-1)

            for t in range(seq_len):
                ctx = list(test[start + t - min(t, 64):start + t])
                mem_probs = memory.predict(ctx)

                # Check if memory is confident enough to skip the net
                top_mem_p = max(mem_probs)
                if top_mem_p > threshold:
                    # Skip net: use memory alone
                    p = mem_probs[y[0, t].item()]
                    skipped += 1
                else:
                    # Route to hybrid: blend memory + net
                    blended = 0.5 * torch.tensor(mem_probs) + 0.5 * net_probs[0, t]
                    p = blended[y[0, t]].item()
                    routed += 1

                total_lp += math.log(max(p, 1e-30))
                tokens += 1

        routing_bpb = -total_lp / (tokens * math.log(2))
        skip_rate = skipped / tokens * 100
        bpb_change = routing_bpb - hybrid_bpb

        routing_results[threshold] = {
            "bpb": routing_bpb,
            "bpb_change": bpb_change,
            "skip_rate": skip_rate,
            "skipped": skipped,
            "routed": routed,
            "tokens": tokens,
        }

        print(f"    threshold={threshold:.1f}: bpb={routing_bpb:.4f}, "
              f"change={bpb_change:+.4f}, skip={skip_rate:.1f}%")

    # ------------------------------------------------------------------
    # 5. Find best routing config
    # ------------------------------------------------------------------
    print("\n  [5/5] Finding best routing configuration...")

    # Find the threshold that gives >=35% skip at <=0.01 bpb loss
    best_config = None
    for threshold, r in routing_results.items():
        if r["skip_rate"] >= 35 and r["bpb_change"] <= 0.01:
            if best_config is None or r["bpb_change"] < best_config["bpb_change"]:
                best_config = {**r, "threshold": threshold}

    # Also check if any config meets the kill criterion (<=25% skip at >0.03 bpb loss)
    kill_config = None
    for threshold, r in routing_results.items():
        if r["skip_rate"] >= 25 and r["bpb_change"] > 0.03:
            kill_config = {**r, "threshold": threshold}
            break

    return {
        "hybrid_bpb": hybrid_bpb,
        "routing_results": routing_results,
        "best_config": best_config,
        "kill_config": kill_config,
    }


def main() -> None:
    print("=" * 70)
    print("K5: Surprise routing — skip the net when memory handles it")
    print("=" * 70)

    t0 = time.time()
    results = run_k5()
    elapsed = time.time() - t0

    print(f"\n{'=' * 70}")
    print("RESULTS SUMMARY")
    print("=" * 70)
    print(f"  Hybrid baseline bpb: {results['hybrid_bpb']:.4f}")

    best = results["best_config"]
    kill = results["kill_config"]

    if best:
        print(f"\n  Best routing config:")
        print(f"    Threshold:     {best['threshold']:.1f}")
        print(f"    Skip rate:     {best['skip_rate']:.1f}%")
        print(f"    BPB change:    {best['bpb_change']:+.4f}")
    else:
        print(f"\n  No config meets >=35% skip at <=0.01 bpb loss.")

    if kill:
        print(f"\n  Kill criterion met (>0.03 bpb at 25% skip):")
        print(f"    Threshold:     {kill['threshold']:.1f}")
        print(f"    Skip rate:     {kill['skip_rate']:.1f}%")
        print(f"    BPB change:    {kill['bpb_change']:+.4f}")

    print(f"\n  Time: {elapsed:.1f}s")

    # Kill verdict: if loss >0.03 bpb at 25% skip rate
    kill_verdict = kill is not None

    print(f"\n  Kill criterion (loss >0.03 at 25% skip): {'PASS' if not kill_verdict else 'KILL'}")

    # Save results
    results_dir = Path(__file__).parent / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    results_file = results_dir / "k5_surprise_routing.json"

    output = {
        "test": "k5_surprise_routing",
        "description": "Surprise compute routing",
        "hybrid_bpb": results["hybrid_bpb"],
        "routing_results": {
            str(k): {
                "bpb": v["bpb"],
                "bpb_change": v["bpb_change"],
                "skip_rate": v["skip_rate"],
                "skipped": v["skipped"],
                "routed": v["routed"],
                "tokens": v["tokens"],
            }
            for k, v in results["routing_results"].items()
        },
        "best_config": best,
        "kill_config": kill,
        "kill": kill_verdict,
        "elapsed_s": elapsed,
    }

    with open(results_file, "w") as f:
        json.dump(output, f, indent=2)
    print(f"\n  Results saved to {results_file}")

    if kill_verdict:
        print(f"\n  VERDICT: KILL — routing causes >0.03 bpb loss at 25% skip rate.")
        print("  The 'net only thinks about hard bytes' claim fails.")
        sys.exit(1)
    else:
        print(f"\n  VERDICT: PASS — routing works within acceptable bounds.")
        sys.exit(0)


if __name__ == "__main__":
    main()
