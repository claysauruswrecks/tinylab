"""model_bench — Run all composed models end-to-end.

Composed models: best_block, chain_pool, spec_router, ultra.
Each model receives a ModelConfig and builds its internal architecture.

Runs on full cores (not single-core pinned like grid bench).

Usage:
    python -m m2r.bench.model_bench

Output:
    m2r/m2r/bench/model_bench_results.csv  — param counts, forward time, loss
"""

from __future__ import annotations

import csv
import os
import time
from pathlib import Path
from typing import Any

import torch

from ..config import ModelConfig
from ..model.best_block_model import BestBlockModel
from ..model.chain_pool_model import ChainPoolModel
from ..model.spec_router_model import SpecRouterModel
from ..model.ultra_model import UltraModel

# Pin random seed for reproducibility
torch.manual_seed(42)

# Output location
OUTPUT_DIR = Path(__file__).resolve().parent
CSV_PATH = OUTPUT_DIR / "model_bench_results.csv"


def _make_composed_models() -> list[tuple[str, Any]]:
    """Build all composed model variants.

    Returns list of (name, model_instance) tuples.
    Each model receives a ModelConfig with small d_model for fast forward-pass.
    """
    models: list[tuple[str, Any]] = []

    cfg = ModelConfig(d_model=64, n_layers=2, vocab_size=128)

    # best_block: BandedSWA + BottleneckFFN + LoopBlock
    models.append(
        (
            "best_block",
            BestBlockModel(cfg, n_layers=2, n_experts=2),
        )
    )

    # chain_pool: Multi-chain latent tokens + PoolAttention + AdaptiveSoftmaxHead
    # use_pool=False so sequence length stays equal to input (fair comparison)
    models.append(
        (
            "chain_pool",
            ChainPoolModel(cfg, window_size=16, pool_stride=4, n_stages=3, use_pool=False),
        )
    )

    # spec_router: SpectralNorm + CastedLinear + MoRRouter
    models.append(
        (
            "spec_router",
            SpecRouterModel(cfg, n_layers=2, n_experts=2),
        )
    )

    # ultra: All-star composition
    models.append(
        (
            "ultra",
            UltraModel(cfg, n_layers=2, n_experts=2),
        )
    )

    return models


def _dummy_forward(model: torch.nn.Module, seq_len: int = 32) -> tuple[float, float]:
    """Run a single forward pass on dummy data.

    Returns (forward_time_ms, loss).
    """
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = model.to(device)
    model.eval()

    B, T = 1, seq_len
    idx = torch.randint(0, model.c.vocab_size, (B, T), device=device)
    tgt = torch.randint(0, model.c.vocab_size, (B, T), device=device)

    # Build causal mask
    mask = torch.tril(torch.ones(T, T, device=device, dtype=torch.bool))
    mask = mask.unsqueeze(0)  # [B, T, T]

    # Warmup
    with torch.no_grad():
        _ = model.full_loss(idx, tgt, mask)
    torch.cuda.synchronize() if torch.cuda.is_available() else None

    # Measure
    start = time.perf_counter()
    with torch.no_grad():
        loss = model.full_loss(idx, tgt, mask)
    torch.cuda.synchronize() if torch.cuda.is_available() else None
    end = time.perf_counter()

    return (end - start) * 1000, loss.item()


def run_bench() -> list[dict[str, Any]]:
    """Run full bench and return results rows."""
    results: list[dict[str, Any]] = []
    models = _make_composed_models()

    for name, model in models:
        fwd_ms, loss = _dummy_forward(model, seq_len=32)
        n_params = model.stored_params()

        row = {
            "model": name,
            "n_params": n_params,
            "forward_ms": round(fwd_ms, 3),
            "loss": round(loss, 6),
        }
        results.append(row)
        print(f"{name}: params={n_params}, fwd={fwd_ms:.1f}ms, loss={loss:.6f}")

    return results


def write_csv(results: list[dict[str, Any]]) -> None:
    """Write results to CSV."""
    fieldnames = ["model", "n_params", "forward_ms", "loss"]
    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)
    print(f"\nResults written to {CSV_PATH}")


if __name__ == "__main__":
    print("=== Model Bench: Composed Models ===")
    print(f"Devices: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")
    torch.set_num_threads(os.cpu_count() or 1)
    print(f"Threads: {os.cpu_count()}")
    print()

    results = run_bench()
    write_csv(results)

    print("\nDone.")
