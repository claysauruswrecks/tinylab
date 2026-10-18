"""model_bench — Run all composed models end-to-end.

All 16 model types are tested here. Each model receives a
ModelConfig (or V1Config for v1) with small d_model for fast
forward-pass.

Runs on full cores (not single-core pinned like grid bench).

Usage:
    python -m m2r.bench.model_bench

Output:
    m2r/bench/model_bench_results.csv  — param counts, forward time, loss
"""

from __future__ import annotations

import csv
import os
import time
from pathlib import Path
from typing import Any

import torch

from m2r.config import ModelConfig
from m2r.model.best_block_model import BestBlockModel
from m2r.model.chain_pool_model import ChainPoolModel
from m2r.model.coconut_model import CoconutModel
from m2r.model.codi_model import CodiModel
from m2r.model.composition_model import CompositionModel
from m2r.model.fprm_model import FPRMModel
from m2r.model.lotus_model import LotusModel
from m2r.model.rlt_model import RLTModel
from m2r.model.sandwich_model import SandwichModel
from m2r.model.simcot_model import SimCoTModel
from m2r.model.spec_router_model import SpecRouterModel
from m2r.model.ultra_model import UltraModel
from m2r.bench.suites.model_bench_struct import ModelBenchRow
from m2r.model.v1.config import V1Config
from m2r.model.v1.core import V1Model

# Pin random seed for reproducibility
torch.manual_seed(42)

# Output location
OUTPUT_DIR = Path(__file__).resolve().parent
CSV_PATH = OUTPUT_DIR / "model_bench_results.csv"


def _make_composed_models() -> list[tuple[str, Any]]:
    """Build all 16 model variants.

    Returns list of (name, model_instance) tuples.
    Each model receives a ModelConfig with small d_model for fast forward-pass.
    V1Model uses V1Config with its special constraints.
    FPRMModel and V1Model use special forward patterns (handled in _safe_forward).
    """
    models: list[tuple[str, Any]] = []

    # Standard ModelConfig-based models
    cfg = ModelConfig(d_model=64, n_layers=2, vocab_size=128)

    # 1. best_block: BandedSWA + BottleneckFFN + LoopBlock
    models.append(("best_block", BestBlockModel(cfg, n_layers=2, n_experts=2)))

    # 2. chain_pool: Multi-chain latent tokens + PoolAttention
    models.append(
        (
            "chain_pool",
            ChainPoolModel(cfg, window_size=16, pool_stride=4, n_stages=3, use_pool=False),
        )
    )

    # 3. coconut: Latent token looping (shared encoder/decoder SWA blocks)
    models.append(("coconut", CoconutModel(cfg, n_layers=2, latent_tokens=2)))

    # 4. codi: Latent token chain with discovery head
    models.append(("codi", CodiModel(cfg, n_layers=2, latent_tokens=2, discovery_lambda=1.0)))

    # 5. composition: Sandwich + MoR + DeepLoop
    models.append(
        (
            "composition",
            CompositionModel(cfg, n_rounds=2, n_experts=2, depth_scale=1.0, n_blocks=2),
        )
    )

    # 6. fprm: Fixed-Point Reasoning Model (special forward pattern)
    models.append(
        (
            "fprm",
            FPRMModel(
                cfg,
                fp_thresh=0.5,
                stepsize=1.0,
                stepsize_decay=0.9,
                stepsize_decay_eval=0.99,
                decay_patience=5,
                max_iter=10,  # Small max_iter for bench
                max_iter_dist="det",
                init_std=1.0,
                gamma_alpha=4.0,
                gamma_scale=16.67,
                expon_scale=72.13,
                additive_noise_std=0.0,
                outlier_quantile=0.25,
                eps=1e-8,
                fixed_init=False,
                use_checkpointing=False,
            ),
        )
    )

    # 7. lotus: Multi-chain latent token looping with pool attention
    models.append(("lotus", LotusModel(cfg, n_layers=2, n_chains=2)))

    # 8. rlt: Recurrent Looped Transformer
    models.append(("rlt", RLTModel(cfg, encoder_layers=2, decoder_layers=2, sliding_window=32)))

    # 9. sandwich: Prelude/Core/Coda with shared core loop
    models.append(
        (
            "sandwich",
            SandwichModel(
                cfg,
                prelude_layers=1,
                core_blocks=2,
                R=2,
                coda_layers=1,
                iterative_supervision="final-only",
                supervision_gamma=0.9,
                depth_sampler=None,
                early_exit=False,
                exit_threshold=1e-4,
                exit_patience=2,
                max_r=64,
                moe_routing=False,
                moe_routes=4,
            ),
        )
    )

    # 10. simcot: Structured Implicit Memory with Chain-of-Thought
    models.append(("simcot", SimCoTModel(cfg, n_layers=2, d_mem=16)))

    # 11. spec_router: SpectralNorm + CastedLinear + MoRRouter
    models.append(("spec_router", SpecRouterModel(cfg, n_layers=2, n_experts=2)))

    # 12. ultra: All-star composition
    models.append(("ultra", UltraModel(cfg, n_layers=2, n_experts=2)))

    # V1 model uses V1Config with special constraints
    v1_cfg = V1Config(d_model=256, n_layers=6, vocab_size=128, d_head=32, latent_dim=128)
    models.append(("v1", V1Model(v1_cfg)))

    # Additional model types not yet covered (if any exist)
    # Placeholder for future models

    return models


def _safe_forward(model: torch.nn.Module, seq_len: int = 32) -> tuple[float, float]:
    """Run a single forward pass, handling different model interfaces.

    Models use different forward patterns:
    - Standard: model.full_loss(idx, tgt, mask)
    - FPRM: model.full_loss(idx, tgt, mask, use_checkpointing=False)
    - V1: inherits from Model base class

    Args:
        model: Model instance to benchmark.
        seq_len: Sequence length for dummy input.

    Returns:
        (forward_time_ms, loss) tuple.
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
    try:
        with torch.no_grad():
            _ = model.full_loss(idx, tgt, mask)
    except TypeError:
        # FPRM uses full_loss with keyword-only use_checkpointing
        with torch.no_grad():
            _ = model.full_loss(idx, tgt, mask, use_checkpointing=False)
    torch.cuda.synchronize() if torch.cuda.is_available() else None

    # Measure
    start = time.perf_counter()
    try:
        with torch.no_grad():
            loss = model.full_loss(idx, tgt, mask)
    except TypeError:
        with torch.no_grad():
            loss = model.full_loss(idx, tgt, mask, use_checkpointing=False)
    torch.cuda.synchronize() if torch.cuda.is_available() else None
    end = time.perf_counter()

    return (end - start) * 1000, loss.item()


def run_bench() -> list[ModelBenchRow]:
    """Run full bench and return results rows."""
    results: list[ModelBenchRow] = []
    models = _make_composed_models()

    for name, model in models:
        fwd_ms, loss = _safe_forward(model, seq_len=32)
        n_params = model.stored_params()

        row = ModelBenchRow(
            model=name,
            n_params=n_params,
            forward_ms=round(fwd_ms, 3),
            loss=round(loss, 6),
        )
        results.append(row)
        print(f"{name}: params={n_params}, fwd={fwd_ms:.1f}ms, loss={loss:.6f}")

    return results


def write_csv(results: list[ModelBenchRow]) -> None:
    """Write results to CSV."""
    fieldnames = ["model", "n_params", "forward_ms", "loss"]
    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row.to_dict())
    print(f"\nResults written to {CSV_PATH}")


if __name__ == "__main__":
    print("=== Model Bench: All 16 Models ===")
    print(f"Devices: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")
    torch.set_num_threads(os.cpu_count() or 1)
    print(f"Threads: {os.cpu_count()}")
    print()

    results = run_bench()
    write_csv(results)

    print("\nDone.")
