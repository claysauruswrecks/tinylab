"""Suite 21: MoE Routing Quality Benchmark.

Measures MoE routing quality across 4 axes:
  1. Expert load balance (std/mean of expert utilization)
  2. Router entropy (higher = more uniform routing)
  3. Routing latency (ms per batch)
  4. Quality loss impact (loss diff with/without routing)

Tests MoRRouter with varying expert counts.

Usage:
    uv run python -m tinylab.bench.suites.moe_routing_quality --n-experts 2 4 8
    uv run python -m tinylab.bench.suites.moe_routing_quality --smoke
"""

from __future__ import annotations

import time
from typing import Any

import torch
import torch.nn.functional as F

from ...model.mor_router import MoRRouter


name: str = "moe_routing_quality"
description: str = "MoE routing quality: load balance, entropy, latency, loss impact"


def run(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run MoE routing quality benchmarks and return results dict."""
    if config is None:
        config = {}

    d_model = config.get("d_model", 32)
    batch_size = config.get("batch_size", 4)
    seq_len = config.get("seq_len", 64)
    n_steps = config.get("n_steps", 5)
    n_experts_list = config.get("n_experts_list", [2, 4, 8])

    results: dict[str, Any] = {}

    for n_experts in n_experts_list:
        expert_results: dict[str, Any] = {}
        expert_results["n_experts"] = n_experts
        expert_results["status"] = "pass"

        try:
            # --- Axis 1: Load balance ---
            # Measure expert utilization distribution
            router = MoRRouter(d_model=d_model, n_levels=n_experts).to("cpu")
            x = torch.randn(batch_size, seq_len, d_model)

            # Track expert assignments across steps
            expert_counts = torch.zeros(n_experts)
            for _ in range(n_steps):
                assignments = router.assign(x)
                # assignments shape: (batch, seq, n_levels) — top-1 per token
                # Count how many tokens go to each level (expert)
                for b in range(batch_size):
                    for s in range(seq_len):
                        top_level = torch.argmax(assignments[b, s]).item()
                        expert_counts[top_level] += 1

            total = expert_counts.sum().item()
            if total > 0:
                utilization = expert_counts / total
                mean_util = utilization.mean().item()
                std_util = utilization.std().item()
                load_balance = round(std_util / (mean_util + 1e-8), 4)  # coeff of variation
            else:
                load_balance = float("nan")

            expert_results["load_balance_coeff_variation"] = load_balance

            # --- Axis 2: Router entropy ---
            # Higher entropy = more uniform routing
            router.eval()
            with torch.no_grad():
                probs = F.softmax(router(x), dim=-1)
                entropy = -(probs * torch.log(probs + 1e-10)).sum(dim=-1).mean().item()
            expert_results["router_entropy"] = round(entropy, 4)

            # --- Axis 3: Routing latency ---
            router.train()
            t0 = time.perf_counter()
            for _ in range(n_steps):
                _ = router.assign(x)
                _ = router.head(x)
            routing_ms = round((time.perf_counter() - t0) / n_steps * 1000, 3)
            expert_results["routing_latency_ms"] = routing_ms

            # --- Axis 4: Quality loss impact ---
            # Compare routing output vs identity (does routing hurt reconstruction?)
            router.eval()
            with torch.no_grad():
                routed_out = router.head(x)
                identity_loss = F.mse_loss(routed_out, x).item()
            expert_results["reconstruction_loss"] = round(identity_loss, 6)

        except Exception as e:
            expert_results["status"] = "error"
            expert_results["error"] = str(e)

        results[f"n_experts_{n_experts}"] = expert_results

    return results
