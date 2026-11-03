#!/usr/bin/env python3
"""Benchmark all model families: tok/s, loss/step, L3 cache, inference speed.

Reads model families from m2r.catalog and measures all 4 axes
for each family at configurable sequence lengths.

Usage:
    uv run -m m2r.bench.suites.bench_all_families --seq-len 512 1024 2048
    uv run -m m2r.bench.suites.bench_all_families --seq-len 512 --smoke
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

import torch

from .bench_all_families_struct import BenchSeqResult
from .suite_results import BenchAllFamilyResult


name: str = "bench_all_families"
description: str = "Benchmark all model families across all 4 axes"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark all model families across all 4 axes")
    parser.add_argument(
        "--seq-len",
        nargs="+",
        type=int,
        default=[512, 1024, 2048],
        help="Sequence lengths to benchmark",
    )
    parser.add_argument(
        "--d-model",
        type=int,
        default=64,
        help="Model hidden dim (min 64 for some families)",
    )
    parser.add_argument("--n-layers", type=int, default=2, help="Number of layers")
    parser.add_argument("--smoke", action="store_true", help="Use tiny dims (d=64, layers=1, seq=128)")
    parser.add_argument("--steps", type=int, default=5, help="Training steps per model")
    parser.add_argument("--output-dir", default="bench", help="Output directory")
    parser.add_argument("--compile", action="store_true", help="Enable torch.compile")
    return parser.parse_args()


def _warmup(
    model: torch.nn.Module,
    idx: torch.Tensor,
    mask: torch.Tensor | None,
    body_fn: Any,
    steps: int = 2,
) -> None:
    """Run a few forward passes to stabilize timing."""
    model.eval()
    with torch.no_grad():
        for _ in range(steps):
            out = body_fn(model, idx, mask)
            if isinstance(out, torch.Tensor) and out.requires_grad:
                out.mean().backward()


def _measure_forward(
    model: torch.nn.Module,
    idx: torch.Tensor,
    mask: torch.Tensor | None,
    body_fn: Any,
    steps: int = 20,
) -> tuple[float, float]:
    """Measure forward pass latency. Returns (avg_ms, loss)."""
    model.eval()
    t0 = time.perf_counter()
    out = None
    for _ in range(steps):
        out = body_fn(model, idx, mask)
    elapsed_ms = (time.perf_counter() - t0) / steps * 1000

    # Compute loss for axis 2
    if isinstance(out, torch.Tensor) and out.numel() > 0:
        out_mean = out.float().mean()
        if out_mean.is_floating_point():
            loss = torch.nn.functional.mse_loss(out_mean, torch.zeros((), device=out.device))
        else:
            loss = torch.tensor(0.0, device=out.device)
    else:
        loss = torch.tensor(0.0)

    return elapsed_ms, float(loss.item())


def _estimate_l3_mb(model: torch.nn.Module) -> float:
    """Estimate L3 cache pressure from param + activation size."""
    param_bytes = sum(p.numel() * p.element_size() for p in model.parameters())
    # Rough activation estimate: 2x param size for gradients + optimizer states
    return (param_bytes * 3) / 1e6


def _measure_inference(
    model: torch.nn.Module,
    idx: torch.Tensor,
    mask: torch.Tensor | None,
    steps: int = 20,
) -> float:
    """Measure body() + tied_logits() forward latency in ms."""
    model.eval()
    t0 = time.perf_counter()
    for _ in range(steps):
        with torch.no_grad():
            h = model.body(idx, mask) if mask is not None else model.body(idx, None)
            _ = model.tied_logits(h)
    return (time.perf_counter() - t0) / steps * 1000


def _measure_backward(
    model: torch.nn.Module,
    idx: torch.Tensor,
    mask: torch.Tensor | None,
    body_fn: Any,
    steps: int = 5,
) -> float:
    """Measure backward pass latency. Returns avg_ms."""
    model.train()
    t0 = time.perf_counter()
    for _ in range(steps):
        model.zero_grad()
        out = body_fn(model, idx, mask)
        loss = out.sum()
        loss.backward()
    return (time.perf_counter() - t0) / steps * 1000


def _body_with_mask(model, idx, mask):
    """Helper: call model.body() with or without mask."""
    if mask is not None:
        return model.body(idx, mask)
    return model.body(idx, None)


def run(config: dict[str, Any] | None = None, compile_model: bool = False) -> dict[str, BenchAllFamilyResult]:
    """Run all-family benchmarks and return results struct dict keyed by family name."""
    if config is None:
        config = {}

    seq_lens = config.get("seq_lens", [512, 1024, 2048])
    d_model = config.get("d_model", 64)
    n_layers = config.get("n_layers", 2)
    n_steps = config.get("n_steps", 5)
    batch_size = 1
    vocab_size = 512

    compile_label = " (compiled)" if compile_model else ""
    print(f"[bench_all_families] Compile: {'ON' if compile_model else 'OFF'}")

    # Model families to benchmark
    families = [
        "v0",
        "v1",
        "v2",
        "hybrid",
        "sandwich",
        "composition",
        "rlt",
        "coconut",
        "lotus",
        "codi",
        "simcot",
        "fprm",
        "best_block",
        "chain_pool",
        "spec_router",
        "ultra",
    ]

    all_results: dict[str, BenchAllFamilyResult] = {}

    for family_name in families:
        try:
            overrides = {"fp_thresh": 0.01, "max_iter": 10} if family_name in ("fprm", "v0-fprm") else {}
            model, mask = build_model(
                family_name,
                d_model=d_model,
                n_layers=n_layers,
                cfg_overrides=overrides,
            )
        except Exception as e:
            all_results[family_name] = BenchAllFamilyResult(
                family=family_name,
                d_model=d_model,
                n_layers=n_layers,
                status="error",
                error=str(e),
            )
            continue

        # Apply torch.compile if requested
        if compile_model:
            torch.compiler.reset()
            model = torch.compile(model, mode="reduce-overhead")

        # Gather per-seq-len results
        idx = torch.randint(0, vocab_size, (batch_size, max(seq_lens)))
        seq_results: dict[str, BenchSeqResult] = {}

        for seq_len in seq_lens:
            seq_idx = idx[:, :seq_len]

            # Axis 1: Forward throughput (tok/s)
            fwd_ms, fwd_loss = _measure_forward(model, seq_idx, mask, _body_with_mask, steps=n_steps)

            # Axis 4: Inference speed (body + tied_logits)
            inf_ms = _measure_inference(model, seq_idx, mask, steps=n_steps)

            # Axis 2b: Backward throughput
            bwd_ms = _measure_backward(model, seq_idx, mask, _body_with_mask, steps=max(1, n_steps // 4))
            bwd_tok_s = round((batch_size * seq_len) / (bwd_ms / 1000), 1) if bwd_ms > 0 else 0

            tok_s = round((batch_size * seq_len) / (fwd_ms / 1000), 1) if fwd_ms > 0 else 0
            inference_tok_s = round((batch_size * seq_len) / (inf_ms / 1000), 1) if inf_ms > 0 else 0
            lps = round(fwd_loss, 6)

            seq_results[f"seq_{seq_len}"] = BenchSeqResult(
                forward_ms=round(fwd_ms, 3),
                tok_s=tok_s,
                loss_step=lps,
                l3_cache_mb=round(_estimate_l3_mb(model), 2),
                inference_ms=round(inf_ms, 3),
                inference_tok_s=inference_tok_s,
                backward_ms=round(bwd_ms, 3),
                backward_tok_s=bwd_tok_s,
                tps_lps_ratio=round(tok_s / lps, 2) if lps > 0 else 0,
                seq_len=seq_len,
            )

        all_results[family_name] = BenchAllFamilyResult(
            family=family_name,
            d_model=d_model,
            n_layers=n_layers,
            status="ok",
            model_type=type(model).__name__,
            seq_results=seq_results,
        )

    return all_results


def build_model(
    family_name: str,
    d_model: int,
    n_layers: int,
    cfg_overrides: dict | None = None,
) -> tuple[Any, Any]:
    """Build a model instance for the given family.

    Returns (model, mask_or_none). Mask is None for v1+ models that
    compute their own mask internally.
    """

    cfg_overrides = cfg_overrides or {}

    # --- fprm family (must come before v0, since v0-fprm matches v0) ---
    if family_name in ("fprm", "v0-fprm"):
        from ...model.fprm_model import FPRMModel
        from ...config import ModelConfig

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
        )
        model = FPRMModel(cfg, **cfg_overrides)
        return model, None

    # --- v0 family (ModelConfig + swa_mask) ---
    if family_name in (
        "v0",
        "v0-allswa",
        "v0-allswa-1l",
        "v0-allswa-2l",
        "v0-allswa-2l-d128",
        "v0-allswa-2l-d192",
        "v0-allswa-2l-f1024",
        "v0-allswa-2l-w128",
        "v0-allswa-2l-w128-f1024",
        "v0-allswa-2l-w64",
        "v0-allswa-3l",
        "v0-allswa-3l-w128",
        "v0-allswa-4l",
        "v0-allswa-6l-d192",
        "v0-d192",
        "v0-looped-sandwich",
    ):
        from ...config import ModelConfig
        from ...model.core import Model
        from ...model.swa import swa_mask

        layer_types = ("lin", "swa", "swa", "lin", "swa", "lin")[:n_layers]
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=layer_types,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = Model(cfg)
        return model, mask

    # --- v1 family (V1Config + V1Model) ---
    if family_name == "v1":
        from ...model.v1.config import V1Config
        from ...model.v1.core import V1Model

        layer_types = ("vectorized_lin", "banded_swa") * (n_layers // 2 + 1)
        cfg = V1Config(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=layer_types[:n_layers],
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = V1Model(cfg)
        return model, None

    # --- v2 family (LinearAttentionBlock, no SWA — config layer_types unused) ---
    if family_name == "v2":
        from ...config import ModelConfig
        from ...model.core import V2Model

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = V2Model(cfg)
        return model, None

    # --- hybrid family ---
    if family_name == "hybrid":
        from ...config import ModelConfig
        from ...model.core import HybridModel

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa", "lin") * (n_layers // 2 + 1),
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = HybridModel(cfg)
        return model, None

    # --- sandwich (looped) family ---
    if family_name in ("sandwich", "v0-looped-sandwich"):
        from ...config import ModelConfig
        from ...model.sandwich_model import SandwichModel
        from ...model.swa import swa_mask

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = SandwichModel(cfg)
        return model, mask

    # --- composition family ---
    if family_name == "composition":
        from ...config import ModelConfig
        from ...model.composition_model import CompositionModel
        from ...model.swa import swa_mask

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = CompositionModel(cfg)
        return model, mask

    # --- rlt family ---
    if family_name in ("rlt", "v0-rlt"):
        from ...config import ModelConfig
        from ...model.rlt_model import RLTModel
        from ...model.swa import swa_mask

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = RLTModel(cfg)
        return model, mask

    # --- coconut family ---
    if family_name in ("coconut", "v0-coconut"):
        from ...config import ModelConfig
        from ...model.coconut_model import CoconutModel
        from ...model.swa import swa_mask

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = CoconutModel(cfg, n_layers=n_layers, latent_tokens=1)
        return model, mask

    # --- lotus family ---
    if family_name == "lotus":
        from ...config import ModelConfig
        from ...model.lotus_model import LotusModel
        from ...model.swa import swa_mask

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = LotusModel(cfg)
        return model, mask

    # --- codi family ---
    if family_name == "codi":
        from ...config import ModelConfig
        from ...model.codi_model import CodiModel
        from ...model.swa import swa_mask

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = CodiModel(cfg)
        return model, mask

    # --- simcot family ---
    if family_name == "simcot":
        from ...config import ModelConfig
        from ...model.simcot_model import SimCoTModel
        from ...model.swa import swa_mask

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = SimCoTModel(cfg)
        return model, mask

    # --- composed models (best_block, chain_pool, spec_router, ultra) ---
    if family_name in ("best_block", "best-block"):
        from ...config import ModelConfig
        from ...model.best_block_model import BestBlockModel

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = BestBlockModel(cfg)
        return model, None

    if family_name in ("chain_pool", "chain-pool"):
        from ...config import ModelConfig
        from ...model.chain_pool_model import ChainPoolModel

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = ChainPoolModel(cfg)
        return model, None

    if family_name in ("spec_router", "spec-router"):
        from ...config import ModelConfig
        from ...model.spec_router_model import SpecRouterModel

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = SpecRouterModel(cfg)
        return model, None

    if family_name == "ultra":
        from ...config import ModelConfig
        from ...model.ultra_model import UltraModel

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = UltraModel(cfg)
        return model, None

    raise ValueError("Unknown family: " + family_name)


if __name__ == "__main__":
    args = parse_args()

    if args.smoke:
        seq_lens = [128]
        d_model = 64
        n_layers = 1
        n_steps = 3
    else:
        seq_lens = args.seq_len
        d_model = args.d_model
        n_layers = args.n_layers
        n_steps = args.steps

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    config = {
        "seq_lens": seq_lens,
        "d_model": d_model,
        "n_layers": n_layers,
        "n_steps": n_steps,
    }

    results = run(config, compile_model=args.compile)

    # Write JSONL output
    suffix = "_compiled" if args.compile else ""
    output_file = output_dir / f"all_families{suffix}.jsonl"
    with open(output_file, "w", encoding="utf-8") as f:
        for family_name, family_data in results.items():
            # Recursively convert dataclass to JSON-serializable dict
            f.write(json.dumps(family_data.to_dict(), default=lambda o: o.to_dict() if hasattr(o, "to_dict") else str(o)) + "\n")

    print(f"Benchmark complete. Results written to {output_file}")
    print(f"Families: {len(results)}")
    print(f"Sequence lengths: {seq_lens}")
    print(f"d_model={d_model}, n_layers={n_layers}")
