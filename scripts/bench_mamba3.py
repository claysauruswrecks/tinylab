#!/usr/bin/env python3
"""Benchmark Mamba-3 feature combinations for throughput impact.

Usage:
    python scripts/bench_mamba3.py [--steps N] [--seq-len LEN]

Measures training throughput (tok/s) for each feature combination.
"""

from __future__ import annotations

import argparse
import json
import os
import time

import torch

# Multi-core threading: use all available cores for CPU throughput.
os.environ.setdefault("OMP_NUM_THREADS", str(os.cpu_count()))
os.environ.setdefault("MKL_NUM_THREADS", str(os.cpu_count()))

from tinylab.config import Config, ModelConfig
from tinylab.train import build_model


def benchmark_train_step(config, model, seq_len=256, steps=10):
    """Run training steps and measure tok/s and loss."""
    model.train()
    x = torch.randint(0, config.model.vocab_size, (1, seq_len))
    total_tokens = 0
    total_time = 0
    losses = []

    for i in range(steps):
        start = time.time()
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
        optimizer.zero_grad()
        loss = model.loss(x, x, None)
        loss.backward()
        optimizer.step()
        elapsed = time.time() - start
        total_tokens += x.numel()
        total_time += elapsed
        losses.append(loss.item())
        if i == 0:
            print(f"  Step {i}: loss={loss.item():.4f}")

    tok_s = total_tokens / total_time if total_time > 0 else 0
    return tok_s, sum(losses) / len(losses)


def count_params(model):
    return sum(p.numel() for p in model.parameters())


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=str, default=None)
    parser.add_argument("--steps", type=int, default=10)
    parser.add_argument("--seq-len", type=int, default=256)
    args = parser.parse_args()

    configs = [
        ("baseline", {}),
        ("trapezoidal", {"mamba3_trapezoidal": True}),
        ("mimo_r2", {"mamba3_mimo_rank": 2}),
        ("bc_norm", {"mamba3_bc_norm": True}),
        ("all", {"mamba3_mimo_rank": 2, "mamba3_trapezoidal": True, "mamba3_bc_norm": True}),
    ]

    results = []

    for name, overrides in configs:
        print(f"\n=== {name} ===")
        mc = ModelConfig(**overrides)
        config = Config(model=mc)
        model = build_model(config, "composition")
        params = count_params(model)
        print(f"  Params: {params:,}")

        # Benchmark training
        tok_s, loss = benchmark_train_step(config, model, seq_len=args.seq_len, steps=args.steps)
        print(f"  Train tok/s: {tok_s:.1f}")
        print(f"  Avg loss: {loss:.4f}")

        results.append({
            "name": name,
            "params": params,
            "train_tok_s": tok_s,
            "avg_loss": loss,
            "overrides": overrides,
        })

    # Save results
    output = "bench_mamba3_results.json"
    with open(output, "w") as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to {output}")


if __name__ == "__main__":
    main()
