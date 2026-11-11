#!/usr/bin/env python3
"""Benchmark all model families: tok/s, loss/step, L3 cache, inference speed.

Reads model families from tinylab.catalog and measures all 4 axes
for each family at configurable sequence lengths and dimensions.

Supports tiered sweeps, streaming output, timestamped output dirs,
and parallel execution across families.

Usage:
    uv run -m tinylab.bench.suites.bench_all_families --seq-len 512 1024 2048
    uv run -m tinylab.bench.suites.bench_all_families --seq-len 512 --smoke
    uv run -m tinylab.bench.suites.bench_all_families --tier full --compile
    uv run -m tinylab.bench.suites.bench_all_families --d-model 128 256 --n-layers 2 6
    uv run -m tinylab.bench.suites.bench_all_families --workers 4 --tier quick
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from contextlib import nullcontext
from typing import Any

import torch

from .bench_all_families_struct import BenchSeqResult
from .suite_results import BenchAllFamilyResult


name: str = "bench_all_families"
description: str = "Benchmark all model families across all 4 axes"


# Tiered sweep configurations (from train-all parameter space)
TIERS = {
    "smoke": {
        "d_models": [64],
        "n_layers": [1],
        "seq_lens": [128],
        "windows": [256],  # SWA chunk size
        "n_steps": 3,
        "families": None,  # all families
        "nope_layers": [0],
        "n_experts": [0],
        "rope_base": [10000.0],
        "act": ["relu2"],
    },
    "quick": {
        "d_models": [64, 128],
        "n_layers": [1, 2],
        "seq_lens": [64, 128, 256, 512],
        "windows": [64, 128, 256],  # catalog sweep values
        "n_steps": 5,
        "families": None,
        "nope_layers": [0, 1],
        "n_experts": [0, 4],
        "rope_base": [10000.0, 1000.0],
        "act": ["relu2", "silu"],
    },
    "full": {
        "d_models": [64, 128, 256],
        "n_layers": [1, 2, 4, 6, 12],
        "seq_lens": [64, 128, 256, 512, 1024, 2048, 4096],
        "windows": [64, 128, 256],
        "n_steps": 5,
        "families": None,
        "nope_layers": [0, 1, 2],
        "n_experts": [0, 4, 8],
        "rope_base": [10000.0, 1000.0, 100.0],
        "act": ["relu2", "silu"],
    },
    "production": {
        "d_models": [128, 256, 512],
        "n_layers": [1, 2, 4],
        "seq_lens": [512, 1024, 2048],
        "windows": [256],
        "n_steps": 5,
        "families": None,
        "nope_layers": [0],
        "n_experts": [0],
        "rope_base": [10000.0],
        "act": ["relu2"],
    },
    "production_reasoning": {
        # Reasoning models: deep stacks, long context, wide windows.
        # Lean sweep: 3×3×3×3×3 = 243 configs × 8 families = 1,944 runs.
        # Context extension uses a single "mode" axis (3 values) instead of
        # cross-producting 4 separate axes (which exploded to 103k/family).
        "d_models": [512, 1024, 2048],
        "n_layers": [6, 8, 12],
        "seq_lens": [8192, 16384, 32768],
        "windows": [512, 1024, 2048],
        "n_steps": 3,
        "families": ["v0", "v0-allswa", "v0-rlt", "sandwich", "coconut", "fprm", "simcot", "v1"],
        "nope_layers": [0],
        "n_experts": [0],
        "rope_base": [10000.0],
        "act": ["relu2"],
        # Context extension: one axis with 3 modes (baseline + 2 NTK variants).
        # Each mode sets yarn_factor + yarn_mode internally.
        "yarn_mode": ["baseline", "ntk_2x", "ntk_by_parts_2x"],
    },
    "all_families": {
        # All 34 families at production-reasoning dimensions.
        # Primary sweep: d=512, l=6, seq=8192, w=512.
        # One clean baseline per family — fast iteration.
        "d_models": [512],
        "n_layers": [6],
        "seq_lens": [8192],
        "windows": [512],
        "n_steps": 3,
        "families": None,  # all families
        "nope_layers": [0],
        "n_experts": [0],
        "rope_base": [10000.0],
        "act": ["relu2"],
        "yarn_mode": ["baseline"],
    },
    "production_reasoning_131k": {
        # 131k context: all families with global token mixing at production dimensions.
        # Global mixing = LinearAttention, ChainPool, HybridModel (pure or partial).
        # d=512 only: fits on 16GB RAM machines (d=1024 needs 32GB+, d=2048 needs 64GB+).
        # Selection criteria: fastest model with global effects, >=6 layers,
        # >=1000 tok/s training (CPU), >=50 tok/s inference.
        "d_models": [512],
        "n_layers": [6, 8, 12],
        "seq_lens": [131072],
        "windows": [512],
        "n_steps": 3,
        "families": None,  # all families — filtered for global mixing in run()
        "nope_layers": [0],
        "n_experts": [0],
        "rope_base": [10000.0],
        "act": ["relu2"],
        "yarn_mode": ["baseline"],
        "global_mixing_only": True,
    },
}

# All families to benchmark (expanded from 16 to cover train-all)
ALL_FAMILIES = [
    # Core families
    "v0",
    "v1",
    "v2",
    "hybrid",
    # Global attention families
    "composition",
    "simcot",
    "coconut",
    "lotus",
    "codi",
    # Specialized families
    "fprm",
    "rlt",
    "sandwich",
    "best_block",
    "chain_pool",
    "spec_router",
    "ultra",
    # All-SWA variants (pure SWA, no linear)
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
    # d=192 variants
    "v0-d192",
    # Coconut/Sandwich/RLT variants at larger d
    "v0-coconut",
    "v0-looped-sandwich",
    "v0-rlt",
    "v0-fprm",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark all model families across all 4 axes")
    parser.add_argument(
        "--seq-len",
        nargs="+",
        type=int,
        default=None,
        help="Sequence lengths to benchmark (overrides --tier)",
    )
    parser.add_argument(
        "--d-model",
        nargs="+",
        type=int,
        default=None,
        help="Model hidden dims to sweep (overrides --tier)",
    )
    parser.add_argument(
        "--n-layers",
        nargs="+",
        type=int,
        default=None,
        help="Number of layers to sweep (overrides --tier)",
    )
    parser.add_argument(
        "--window",
        nargs="+",
        type=int,
        default=None,
        help="Sliding window size to sweep (overrides --tier)",
    )
    parser.add_argument(
        "--nope-layers",
        nargs="+",
        type=int,
        default=None,
        help="Number of NoPE layers to sweep (overrides --tier)",
    )
    parser.add_argument(
        "--n-experts",
        nargs="+",
        type=int,
        default=None,
        help="Number of MoE experts to sweep (overrides --tier)",
    )
    parser.add_argument(
        "--rope-base",
        nargs="+",
        type=float,
        default=None,
        help="RoPE base frequency to sweep (overrides --tier)",
    )
    parser.add_argument(
        "--act",
        nargs="+",
        type=str,
        default=None,
        help="Activation function to sweep (overrides --tier)",
    )
    parser.add_argument(
        "--yarn-factor",
        nargs="+",
        type=float,
        default=None,
        help="YaRN frequency scaling factor to sweep (overrides --tier)",
    )
    parser.add_argument(
        "--yarn-temp",
        nargs="+",
        type=float,
        default=None,
        help="YaRN temperature scaling to sweep (overrides --tier)",
    )
    parser.add_argument(
        "--yarn-mode",
        nargs="+",
        type=str,
        default=None,
        choices=["ntk", "ntk_by_parts", "baseline", "ntk_2x", "ntk_by_parts_2x"],
        help="YaRN mode to sweep (overrides --tier); aliases: baseline, ntk_2x, ntk_by_parts_2x",
    )
    parser.add_argument(
        "--extension-mode",
        nargs="+",
        type=str,
        default=None,
        choices=["auto", "training", "inference", "both"],
        help="Extension mode to sweep (overrides --tier)",
    )
    parser.add_argument(
        "--dtype",
        nargs="+",
        type=str,
        default=None,
        choices=["float32", "bfloat16", "float16", "float8_e4m3fn", "float8_e5m2"],
        help="Torch dtype for activations (default: float32). float8 variants need torch.compile.",
    )
    parser.add_argument(
        "--yarn-factor-ext",
        nargs="+",
        type=float,
        default=None,
        help="YaRN factor for extension comparison sweep",
    )
    parser.add_argument(
        "--yarn-temp-ext",
        nargs="+",
        type=float,
        default=None,
        help="YaRN temp for extension comparison sweep",
    )
    parser.add_argument(
        "--yarn-mode-ext",
        nargs="+",
        type=str,
        default=None,
        choices=["ntk", "ntk_by_parts"],
        help="YaRN mode for extension comparison sweep",
    )
    parser.add_argument(
        "--extension-mode-ext",
        nargs="+",
        type=str,
        default=None,
        choices=["auto", "training", "inference", "both"],
        help="Extension mode for extension comparison sweep",
    )
    parser.add_argument(
        "--tier",
        choices=list(TIERS.keys()),
        default="quick",
        help="Sweep tier (default: quick)",
    )
    parser.add_argument("--smoke", action="store_true", help="Use smoke config (d=64, layers=1, seq=128)")
    parser.add_argument("--steps", type=int, default=5, help="Training steps per model")
    parser.add_argument("--output-dir", default="bench", help="Output directory")
    parser.add_argument("--compile", action="store_true", help="Enable torch.compile")
    parser.add_argument(
        "--families",
        nargs="+",
        default=None,
        help="Specific families to benchmark (default: all)",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of parallel workers (1=serial, 0=all cores)",
    )
    parser.add_argument(
        "--checkpoint",
        action="store_true",
        help="Use gradient checkpointing for backward pass (saves ~50% activation memory, ~2x slower)",
    )
    parser.add_argument(
        "--early-stop-timeout",
        type=int,
        default=600,
        help="Early-stop timeout in seconds. Abort a family if 0 configs completed after this time, or if no progress for this long (default: 600)",
    )
    return parser.parse_args()


def _warmup(
    model: torch.nn.Module,
    idx: torch.Tensor,
    mask: torch.Tensor | None,
    body_fn: Any,
    steps: int = 3,
) -> None:
    """Run a few forward+backward passes to stabilize timing and GPU state."""
    model.train()
    for _ in range(steps):
        model.zero_grad()
        out = body_fn(model, idx, mask)
        out.sum().backward()
    model.eval()


def _measure_forward(
    model: torch.nn.Module,
    idx: torch.Tensor,
    mask: torch.Tensor | None,
    body_fn: Any,
    steps: int = 5,
) -> tuple[float, float]:
    """Measure forward pass latency. Returns (avg_ms, loss)."""
    model.eval()
    dtype = next(model.parameters()).dtype
    use_autocast = dtype in (torch.bfloat16, torch.float16)
    ctx = torch.autocast("cpu", dtype=dtype) if use_autocast else nullcontext()

    t0 = time.perf_counter()
    out = None
    with torch.no_grad(), ctx:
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
    steps: int = 5,
) -> float:
    """Measure body() + tied_logits() forward latency in ms."""
    model.eval()
    dtype = next(model.parameters()).dtype
    use_autocast = dtype in (torch.bfloat16, torch.float16)
    ctx = torch.autocast("cpu", dtype=dtype) if use_autocast else nullcontext()

    t0 = time.perf_counter()
    with torch.no_grad(), ctx:
        for _ in range(steps):
            h = model.body(idx, mask) if mask is not None else model.body(idx, None)
            _ = model.tied_logits(h)
    return (time.perf_counter() - t0) / steps * 1000


def _measure_backward(
    model: torch.nn.Module,
    idx: torch.Tensor,
    mask: torch.Tensor | None,
    body_fn: Any,
    steps: int = 2,
) -> float:
    """Measure backward pass latency. Returns avg_ms."""
    model.train()
    dtype = next(model.parameters()).dtype
    use_autocast = dtype in (torch.bfloat16, torch.float16)
    ctx = torch.autocast("cpu", dtype=dtype) if use_autocast else nullcontext()

    t0 = time.perf_counter()
    for _ in range(steps):
        model.zero_grad()
        with ctx:
            out = body_fn(model, idx, mask)
            loss = out.sum()
        loss.backward()
    return (time.perf_counter() - t0) / steps * 1000


def _body_with_mask(model, idx, mask):
    """Helper: call model.body() with or without mask."""
    if mask is not None:
        return model.body(idx, mask)
    return model.body(idx, None)


def _body_with_checkpoint(model, idx, mask):
    """Wrap model.body() with gradient checkpointing to save activation memory.

    Activations are recomputed during backward instead of stored.
    This trades compute for memory — roughly 2x slower but 40-60% less peak RAM.
    """
    return torch.utils.checkpoint.checkpoint(
        _body_with_mask, model, idx, mask, use_reentrant=False,
    )


def _build_config(d_model: int, n_layers: int) -> dict:
    """Build default ModelConfig with safe defaults for all families."""
    return {
        "d_model": d_model,
        "n_layers": n_layers,
        "d_ff": max(d_model * 4, 256),
        "q_heads": max(1, d_model // 64),
        "kv_heads": 1,
        "vocab_size": 512,
        "readout": "tied",
        "act": "relu2",
    }


def _str_to_torch_dtype(s: str) -> torch.dtype:
    """Convert a string like 'float32' to torch.dtype."""
    mapping = {
        "float32": torch.float32,
        "float16": torch.float16,
        "bfloat16": torch.bfloat16,
        "float8_e4m3fn": torch.float8_e4m3fn,
        "float8_e5m2": torch.float8_e5m2,
    }
    return mapping[s]


def _flush():
    """Flush stdout and stderr to ensure real-time output."""
    sys.stdout.flush()
    sys.stderr.flush()


def _build_family_config(args: argparse.Namespace, tier: dict, family_name: str | None = None, use_checkpoint: bool = False) -> dict:
    """Build the sweep config dict for a single family (or all families)."""
    seq_lens = args.seq_len if args.seq_len else tier["seq_lens"]
    d_models = args.d_model if args.d_model else tier["d_models"]
    n_layers_list = [int(x) for x in args.n_layers] if args.n_layers else tier["n_layers"]
    windows = args.window if args.window else tier["windows"]
    nope_layers_list = [int(x) for x in args.nope_layers] if args.nope_layers else tier["nope_layers"]
    n_experts_list = [int(x) for x in args.n_experts] if args.n_experts else tier["n_experts"]
    rope_base_list = [float(x) for x in args.rope_base] if args.rope_base else tier["rope_base"]
    act_list = args.act if args.act else tier["act"]
    n_steps = args.steps

    # Context extension configs (only in tiers that define them)
    yarn_mode_list = list(args.yarn_mode) if args.yarn_mode else tier.get("yarn_mode", ["ntk"])
    
    # Resolve yarn_mode aliases to actual yarn_factor and yarn_mode values
    resolved_yarn_factors = []
    resolved_yarn_modes = []
    for mode in yarn_mode_list:
        if mode == "baseline":
            resolved_yarn_factors.append(1.0)
            resolved_yarn_modes.append("ntk")
        elif mode == "ntk_2x":
            resolved_yarn_factors.append(2.0)
            resolved_yarn_modes.append("ntk")
        elif mode == "ntk_by_parts_2x":
            resolved_yarn_factors.append(2.0)
            resolved_yarn_modes.append("ntk_by_parts")
        else:
            # Default: use as-is
            resolved_yarn_factors.append(1.0)
            resolved_yarn_modes.append(mode)
    
    yarn_factor_list = [float(x) for x in args.yarn_factor] if args.yarn_factor else resolved_yarn_factors
    yarn_temp_list = [float(x) for x in args.yarn_temp] if args.yarn_temp else tier.get("yarn_temp", [1.0])
    yarn_mode_list = resolved_yarn_modes if not args.yarn_mode else list(args.yarn_mode)
    extension_mode_list = list(args.extension_mode) if args.extension_mode else tier.get("extension_mode", ["auto"])

    # Dtype sweep
    dtype_str = args.dtype[0] if args.dtype else None
    dtype_list = [dtype_str] if dtype_str else ["float32"]

    # Extension comparison sweep (separate from baseline)
    has_ext_sweep = "yarn_factor_ext" in tier
    yarn_factor_ext_list = [float(x) for x in args.yarn_factor_ext] if args.yarn_factor_ext else tier.get("yarn_factor_ext", [1.0])
    yarn_temp_ext_list = [float(x) for x in args.yarn_temp_ext] if args.yarn_temp_ext else tier.get("yarn_temp_ext", [1.0])
    yarn_mode_ext_list = list(args.yarn_mode_ext) if args.yarn_mode_ext else tier.get("yarn_mode_ext", ["ntk"])
    extension_mode_ext_list = list(args.extension_mode_ext) if args.extension_mode_ext else tier.get("extension_mode_ext", ["auto"])

    # Normalize single values to lists for list-indexing later
    if isinstance(d_models, int):
        d_models = [d_models]
    if isinstance(windows, int):
        windows = [windows]
    if isinstance(seq_lens, int):
        seq_lens = [seq_lens]
    if isinstance(n_layers_list, int):
        n_layers_list = [n_layers_list]
    if isinstance(nope_layers_list, int):
        nope_layers_list = [nope_layers_list]
    if isinstance(n_experts_list, int):
        n_experts_list = [n_experts_list]
    if isinstance(rope_base_list, (int, float)):
        rope_base_list = [float(rope_base_list)]
    if isinstance(act_list, str):
        act_list = [act_list]

    families = args.families if args.families else tier["families"]
    if families is None:
        families = ALL_FAMILIES
    if family_name is not None:
        families = [family_name]

    # Filter for global mixing families if requested (production_reasoning_131k tier)
    if tier.get("global_mixing_only", False):
        # Families that use LinearAttention or ChainPool (global token mixing).
        # SWA-only families cannot sustain 131k context efficiently.
        _GLOBAL_MIXING = {
            "v0",
            "v0-allswa-1l",
            "v0-allswa-2l",
            "v0-allswa-3l",
            "v0-allswa-4l",
            "v0-d192",
            "v2",
            "hybrid",
            "chain_pool",
            "chain-pool",
        }
        families = [f for f in families if f in _GLOBAL_MIXING]

    return {
        "seq_lens": seq_lens,
        "d_models": d_models,
        "n_layers": n_layers_list,
        "windows": windows,
        "nope_layers": nope_layers_list,
        "n_experts": n_experts_list,
        "rope_base": rope_base_list,
        "act": act_list,
        "n_steps": n_steps,
        "families": families,
        "compile": args.compile,
        "yarn_factor": yarn_factor_list,
        "yarn_temp": yarn_temp_list,
        "yarn_mode": yarn_mode_list,
        "extension_mode": extension_mode_list,
        "dtype": dtype_list,
        # Extension comparison sweep (if defined)
        "has_ext_sweep": has_ext_sweep,
        "yarn_factor_ext": yarn_factor_ext_list,
        "yarn_temp_ext": yarn_temp_ext_list,
        "yarn_mode_ext": yarn_mode_ext_list,
        "extension_mode_ext": extension_mode_ext_list,
        "use_checkpoint": use_checkpoint,
        "global_mixing_only": tier.get("global_mixing_only", False),
    }


class _EarlyStopException(Exception):
    """Raised when early-stop timeout fires during benchmarking."""
    pass


def run(config: dict[str, Any] | None = None, compile_model: bool = False, use_checkpoint: bool = False) -> dict[str, BenchAllFamilyResult]:
    """Run all-family benchmarks and return results struct dict keyed by family name.

    Args:
        config: Dict with keys: d_models, n_layers, seq_lens, n_steps, families
        compile_model: If True, wrap models in torch.compile
        use_checkpoint: If True, use gradient checkpointing for backward pass
                       (saves ~50% activation memory, ~2x slower)
    """
    if config is None:
        config = {}

    d_models = config.get("d_models", [64])
    n_layers_list = config.get("n_layers", [2])
    if isinstance(n_layers_list, int):
        n_layers_list = [n_layers_list]
    seq_lens = config.get("seq_lens", [512])
    if isinstance(seq_lens, int):
        seq_lens = [seq_lens]
    windows = config.get("windows", [256])
    if isinstance(windows, int):
        windows = [windows]
    nope_layers_list = config.get("nope_layers", [0])
    if isinstance(nope_layers_list, int):
        nope_layers_list = [nope_layers_list]
    n_experts_list = config.get("n_experts", [0])
    if isinstance(n_experts_list, int):
        n_experts_list = [n_experts_list]
    rope_base_list = config.get("rope_base", [10000.0])
    if isinstance(rope_base_list, (int, float)):
        rope_base_list = [float(rope_base_list)]
    act_list = config.get("act", ["relu2"])
    if isinstance(act_list, str):
        act_list = [act_list]
    n_steps = config.get("n_steps", 5)
    yarn_factor_list = config.get("yarn_factor", [1.0])
    if isinstance(yarn_factor_list, (int, float)):
        yarn_factor_list = [float(yarn_factor_list)]
    yarn_temp_list = config.get("yarn_temp", [1.0])
    if isinstance(yarn_temp_list, (int, float)):
        yarn_temp_list = [float(yarn_temp_list)]
    yarn_mode_list = config.get("yarn_mode", ["ntk"])
    if isinstance(yarn_mode_list, str):
        yarn_mode_list = [yarn_mode_list]

    # Resolve production_reasoning yarn_mode aliases into concrete (factor, mode) pairs.
    # This collapses 4 axes (factor x temp x mode x extension_mode) into one axis.
    _yarn_mode_resolution = {
        "baseline": (1.0, "ntk"),
        "ntk_2x": (2.0, "ntk"),
        "ntk_by_parts_2x": (2.0, "ntk_by_parts"),
    }
    # Only re-resolve when yarn_mode_list contains alias keys (not explicit values).
    # When user passes --yarn-factor explicitly, those values must be preserved.
    has_alias = any(ym in _yarn_mode_resolution for ym in yarn_mode_list)
    if has_alias:
        resolved_yarn = []
        for ym in yarn_mode_list:
            if ym in _yarn_mode_resolution:
                resolved_yarn.append(_yarn_mode_resolution[ym])
            else:
                # Backward compat: if a raw (factor, mode) tuple or string is passed, keep it
                resolved_yarn.append((1.0, ym))
        yarn_factor_list = [float(r[0]) for r in resolved_yarn]
        yarn_mode_list = [r[1] for r in resolved_yarn]
    extension_mode_list = config.get("extension_mode", ["auto"])
    if isinstance(extension_mode_list, str):
        extension_mode_list = [extension_mode_list]

    # Dtype
    dtype_str = config.get("dtype", ["float32"])
    if isinstance(dtype_str, str):
        dtype_str = [dtype_str]
    dtype = dtype_str[0] if dtype_str else "float32"
    torch_dtype = _str_to_torch_dtype(dtype)

    # Extension comparison sweep (separate from baseline)
    has_ext_sweep = config.get("has_ext_sweep", False)
    yarn_factor_ext_list = config.get("yarn_factor_ext", [1.0])
    yarn_temp_ext_list = config.get("yarn_temp_ext", [1.0])
    yarn_mode_ext_list = config.get("yarn_mode_ext", ["ntk"])
    extension_mode_ext_list = config.get("extension_mode_ext", ["auto"])
    if isinstance(d_models, int):
        d_models = [d_models]
    batch_size = 1
    vocab_size = 512
    families = config.get("families", ALL_FAMILIES)
    # Filter for global mixing families if requested (production_reasoning_131k tier)
    if config.get("global_mixing_only", False):
        _GLOBAL_MIXING = {
            "v0",
            "v0-allswa-1l",
            "v0-allswa-2l",
            "v0-allswa-3l",
            "v0-allswa-4l",
            "v0-d192",
            "v2",
            "hybrid",
            "chain_pool",
            "chain-pool",
        }
        families = [f for f in families if f in _GLOBAL_MIXING]
    compile_model = config.get("compile", compile_model)
    use_checkpoint = config.get("use_checkpoint", use_checkpoint)

    compile_label = " (compiled)" if compile_model else ""
    print(f"[bench_all_families] Compile: {'ON' if compile_model else 'OFF'}")
    print(f"[bench_all_families] d_models={d_models} n_layers={n_layers_list} seq_lens={seq_lens} windows={windows}")
    print(f"[bench_all_families] nope_layers={nope_layers_list} n_experts={n_experts_list} rope_base={rope_base_list} act={act_list}")
    print(f"[bench_all_families] yarn_factor={yarn_factor_list} yarn_temp={yarn_temp_list} yarn_mode={yarn_mode_list} extension_mode={extension_mode_list}")
    print(f"[bench_all_families] dtype={dtype}")
    print(f"[bench_all_families] checkpoint={use_checkpoint}")
    print(f"[bench_all_families] families={len(families)}")
    _flush()

    all_results: dict[str, BenchAllFamilyResult] = {}

    # Early-stopping: skip a family if it takes longer than this without progress (seconds).
    # Default: 600s (10 min). Set to 0 to disable.
    _EARLY_STOP_TIMEOUT = config.get("early_stop_timeout", 600)

    for family_name in families:
        family_start = time.time()
        try:
            overrides = {"fp_thresh": 0.01, "max_iter": 10} if family_name in ("fprm", "v0-fprm") else {}
            # Build models for each d_model/n_layers/window combo
            seq_results: dict[str, BenchSeqResult] = {}
            configs_run = 0  # track how many configs completed
            last_progress = family_start  # track last successful config time

            for d_model in d_models:
                for n_layers in n_layers_list:
                    for window in windows:
                        for nope_layers in nope_layers_list:
                            for n_experts in n_experts_list:
                                for rope_base in rope_base_list:
                                    for act in act_list:
                                        for yarn_factor in yarn_factor_list:
                                            for yarn_temp in yarn_temp_list:
                                                for yarn_mode in yarn_mode_list:
                                                    for extension_mode in extension_mode_list:
                                                        # Early-stop: check before every build_model call
                                                        if _EARLY_STOP_TIMEOUT > 0:
                                                            elapsed = time.time() - family_start
                                                            no_progress = (configs_run == 0 and elapsed > _EARLY_STOP_TIMEOUT)
                                                            # Stuck: total elapsed exceeds expected max per-config time
                                                            # for all configs attempted so far + current one.
                                                            expected_max = _EARLY_STOP_TIMEOUT * (configs_run + 1)
                                                            stuck = (configs_run > 0 and elapsed > expected_max)
                                                            if no_progress or stuck:
                                                                reason = "0 configs" if no_progress else f"elapsed {elapsed:.0f}s > expected max {expected_max:.0f}s"
                                                                print(f"[bench_all_families] {family_name}: EARLY STOP — "
                                                                      f"{elapsed:.0f}s total, {reason}, aborting family")
                                                                _flush()
                                                                raise _EarlyStopException()
                                                        # For families that have hardcoded window overrides (v0-allswa-2l-w128 etc.),
                                                        # skip if the window doesn't match the variant's override
                                                        cfg_overrides = {
                                                            **{k: v for k, v in overrides.items() if k not in ("act",)},
                                                            "window": window,
                                                            "nope_layers": nope_layers,
                                                            "n_experts": n_experts,
                                                            "rope_base": rope_base,
                                                            "act": act,
                                                            "yarn_factor": yarn_factor,
                                                            "yarn_temp": yarn_temp,
                                                            "yarn_mode": yarn_mode,
                                                            "extension_mode": extension_mode,
                                                        }
                                                        skip_hardcoded = family_name in (
                                                            "v0-allswa-2l-w128", "v0-allswa-2l-w128-f1024",
                                                            "v0-allswa-2l-w64", "v0-allswa-3l-w128"
                                                        )
                                                        # Timeout guard for entire config (build + measurements).
                                                        # Prevents a single config from blocking forever.
                                                        def _timeout_handler(signum, frame):
                                                            raise TimeoutError("config exceeded timeout")
                                                        old_handler = signal.signal(signal.SIGALRM, _timeout_handler)
                                                        signal.setitimer(signal.ITIMER_REAL, _EARLY_STOP_TIMEOUT)
                                                        try:
                                                            model, mask = build_model(
                                                                family_name,
                                                                d_model=d_model,
                                                                n_layers=n_layers,
                                                                cfg_overrides=cfg_overrides if not skip_hardcoded else {
                                                                    **{k: v for k, v in overrides.items() if k not in ("act",)},
                                                                },
                                                            )
                                                            # Cast model to target dtype for memory savings
                                                            model = model.to(torch_dtype)

                                                            # Apply torch.compile if requested
                                                            if compile_model:
                                                                torch.compiler.reset()
                                                                model = torch.compile(model, mode="reduce-overhead")

                                                            # Build mask for this d_model if needed (some families
                                                            # return None; rebuild mask from the built config)
                                                            if mask is None and family_name in (
                                                                "v0", "v0-allswa", "v0-allswa-1l", "v0-allswa-2l",
                                                                "v0-allswa-2l-d128", "v0-allswa-2l-d192",
                                                                "v0-allswa-2l-f1024", "v0-allswa-2l-w128",
                                                                "v0-allswa-2l-w128-f1024", "v0-allswa-2l-w64",
                                                                "v0-allswa-3l", "v0-allswa-3l-w128",
                                                                "v0-allswa-4l", "v0-allswa-6l-d192",
                                                                "v0-d192", "v0-looped-sandwich", "sandwich",
                                                            ):
                                                                from ...model.swa import swa_mask
                                                                from ...config import ModelConfig
                                                                cfg = _build_config(d_model, n_layers)
                                                                cfg["window"] = window
                                                                cfg["act"] = act
                                                                mc = ModelConfig(**cfg)
                                                                mask = swa_mask(mc, dtype=torch_dtype)
                                                            # Also cast mask to target dtype if it was built in build_model
                                                            elif mask is not None:
                                                                mask = mask.to(torch_dtype)

                                                            # Create fresh idx per seq_len to avoid shape carryover from backward
                                                            for seq_len in seq_lens:
                                                                seq_idx = torch.randint(0, vocab_size, (batch_size, seq_len))

                                                                # Axis 1: Forward throughput (tok/s)
                                                                fwd_ms, fwd_loss = _measure_forward(
                                                                    model, seq_idx, mask, _body_with_mask, steps=n_steps,
                                                                )

                                                                # Axis 4: Inference speed (body + tied_logits)
                                                                inf_ms = _measure_inference(
                                                                    model, seq_idx, mask, steps=n_steps,
                                                                )

                                                                # Axis 2b: Backward throughput — skip for very long sequences
                                                                # where backward hangs in PyTorch CPU autograd (uninterruptible sleep).
                                                                # 131k context backward is not reliable on CPU.
                                                                if seq_len <= 65536:
                                                                    bwd_fn = _body_with_checkpoint if use_checkpoint else _body_with_mask
                                                                    bwd_ms = _measure_backward(
                                                                        model, seq_idx, mask, bwd_fn,
                                                                        steps=max(1, n_steps // 4),
                                                                    )
                                                                    bwd_tok_s = round(
                                                                        (batch_size * seq_len) / (bwd_ms / 1000), 1,
                                                                    ) if bwd_ms > 0 else 0
                                                                else:
                                                                    bwd_ms = 0
                                                                    bwd_tok_s = 0

                                                                tok_s = round(
                                                                    (batch_size * seq_len) / (fwd_ms / 1000), 1,
                                                                ) if fwd_ms > 0 else 0
                                                                inference_tok_s = round(
                                                                    (batch_size * seq_len) / (inf_ms / 1000), 1,
                                                                ) if inf_ms > 0 else 0
                                                                lps = round(fwd_loss, 6)

                                                                key = f"seq_{seq_len}_d{d_model}_l{n_layers}_w{window}_nl{nope_layers}_ne{n_experts}_rb{rope_base}_a{act}_yf{yarn_factor}_yt{yarn_temp}_ym{yarn_mode}_em{extension_mode}"
                                                                if key in seq_results:
                                                                    # Same config already recorded — skip
                                                                    continue

                                                                seq_results[key] = BenchSeqResult(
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
                                                                    d_model=d_model,
                                                                    n_layers=n_layers,
                                                                    window=window,
                                                                    nope_layers=nope_layers,
                                                                    n_experts=n_experts,
                                                                    rope_base=rope_base,
                                                                    act=act,
                                                                    yarn_factor=yarn_factor,
                                                                    yarn_temp=yarn_temp,
                                                                    yarn_mode=yarn_mode,
                                                                    extension_mode=extension_mode,
                                                                )
                                                                configs_run += 1
                                                                last_progress = time.time()

                                                                # Progress log: print after every 2 configs so we see throughput even on slow families
                                                                if configs_run % 2 == 0:
                                                                    fam_elapsed = time.time() - family_start
                                                                    print(f"[bench_all_families] {family_name}: {configs_run} configs done in {fam_elapsed:.0f}s", file=sys.stderr)
                                                                    _flush()
                                                        except TimeoutError:
                                                            print(f"[bench_all_families] {family_name}: config timed out "
                                                                  f"(d={d_model}, l={n_layers}, seq={seq_lens[0]}), skipping")
                                                            _flush()
                                                            continue
                                                        finally:
                                                            signal.setitimer(signal.ITIMER_REAL, 0)
                                                            signal.signal(signal.SIGALRM, old_handler)

            all_results[family_name] = BenchAllFamilyResult(
                family=family_name,
                d_model=d_models[0],
                n_layers=n_layers_list[0],
                status="ok",
                model_type="multiple",
                seq_results=seq_results,
            )

        except Exception as e:
            all_results[family_name] = BenchAllFamilyResult(
                family=family_name,
                d_model=d_models[0],
                n_layers=n_layers_list[0],
                status="error",
                error=str(e),
                seq_results=seq_results,
            )
            continue

    return all_results


def _run_single_family(args_list: list) -> dict[str, Any]:
    """Run benchmark for a single family. Used by parallel executor.

    Uses absolute imports so spawn-based multiprocessing works.

    Args:
        args_list: [family_name, config_dict_as_str, compile_bool, output_dir_str]
    """
    family_name = args_list[0]
    config = json.loads(args_list[1])
    compile_model = args_list[2]
    output_dir_str = args_list[3]
    output_dir = Path(output_dir_str)

    try:
        # Import using absolute paths for spawn compatibility
        from tinylab.model.fprm_model import FPRMModel
        from tinylab.model.sandwich_model import SandwichModel
        from tinylab.model.rlt_model import RLTModel
        from tinylab.model.coconut_model import CoconutModel
        from tinylab.model.lotus_model import LotusModel
        from tinylab.model.codi_model import CodiModel
        from tinylab.model.simcot_model import SimCoTModel
        from tinylab.model.composition_model import CompositionModel
        from tinylab.model.best_block_model import BestBlockModel
        from tinylab.model.chain_pool_model import ChainPoolModel
        from tinylab.model.spec_router_model import SpecRouterModel
        from tinylab.model.ultra_model import UltraModel
        from tinylab.model.v1.config import V1Config
        from tinylab.model.v1.core import V1Model
        from tinylab.model.core import Model, V2Model, HybridModel
        from tinylab.model.swa import swa_mask
        from tinylab.config import ModelConfig as M2RModelConfig
        from tinylab.bench.suites.bench_all_families_struct import BenchSeqResult
        from tinylab.bench.suites.suite_results import BenchAllFamilyResult

        # Rebuild build_model locally with absolute imports
        def _build(args_fam, d_model, n_layers, cfg_overrides=None):
            cfg_overrides = cfg_overrides or {}

            if args_fam in ("fprm", "v0-fprm"):
                final_act = cfg_overrides.pop("act", "relu2")
                window = cfg_overrides.pop("window", 256)
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    window=window, **cfg_overrides,
                )
                return FPRMModel(cfg), None

            if args_fam in (
                "v0", "v0-allswa", "v0-allswa-1l", "v0-allswa-2l",
                "v0-allswa-2l-d128", "v0-allswa-2l-d192",
                "v0-allswa-2l-f1024", "v0-allswa-2l-w128",
                "v0-allswa-2l-w128-f1024", "v0-allswa-2l-w64",
                "v0-allswa-3l", "v0-allswa-3l-w128",
                "v0-allswa-4l", "v0-allswa-6l-d192",
                "v0-d192", "v0-looped-sandwich",
            ):
                if args_fam == "v0-allswa":
                    layer_types = ("swa",) * n_layers
                elif args_fam == "v0-allswa-1l":
                    layer_types = ("lin",) + ("swa",) * (n_layers - 1)
                elif args_fam == "v0-allswa-2l":
                    layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
                elif args_fam == "v0-allswa-2l-d128":
                    layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
                    cfg_overrides = {**cfg_overrides, "d_ff": 128}
                elif args_fam == "v0-allswa-2l-d192":
                    layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
                    cfg_overrides = {**cfg_overrides, "d_ff": 192}
                elif args_fam == "v0-allswa-2l-f1024":
                    layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
                    cfg_overrides["ff_hidden"] = 1024
                elif args_fam == "v0-allswa-2l-w128":
                    layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
                    cfg_overrides["window"] = 128
                elif args_fam == "v0-allswa-2l-w128-f1024":
                    layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
                    cfg_overrides = {**cfg_overrides, "window": 128, "ff_hidden": 1024}
                elif args_fam == "v0-allswa-2l-w64":
                    layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
                    cfg_overrides["window"] = 64
                elif args_fam == "v0-allswa-3l":
                    layer_types = ("lin", "lin", "lin") + ("swa",) * (n_layers - 3)
                elif args_fam == "v0-allswa-3l-w128":
                    layer_types = ("lin", "lin", "lin") + ("swa",) * (n_layers - 3)
                    cfg_overrides["window"] = 128
                elif args_fam == "v0-allswa-4l":
                    layer_types = ("lin",) * 4 + ("swa",) * (n_layers - 4)
                elif args_fam == "v0-allswa-6l-d192":
                    layer_types = ("swa",) * n_layers
                    cfg_overrides["d_ff"] = 192
                elif args_fam == "v0-d192":
                    layer_types = ("lin", "swa", "swa", "lin", "swa", "lin")[:n_layers]
                elif args_fam == "v0-looped-sandwich":
                    layer_types = ("swa",) * n_layers
                else:
                    layer_types = ("lin", "swa", "swa", "lin", "swa", "lin")[:n_layers]

                base_d_ff = max(d_model * 4, 256)
                final_d_ff = cfg_overrides.pop("d_ff", base_d_ff)
                final_act = cfg_overrides.pop("act", "relu2")

                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=final_d_ff, layer_types=layer_types,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                mask = swa_mask(cfg, dtype=torch.float32)
                return Model(cfg), mask

            if args_fam == "v1":
                final_act = cfg_overrides.pop("act", "relu2")
                layer_types = ("vectorized_lin", "banded_swa") * (n_layers // 2 + 1)
                cfg = V1Config(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=layer_types[:n_layers],
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                return V1Model(cfg), None

            if args_fam == "v2":
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                return V2Model(cfg), None

            if args_fam == "hybrid":
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa", "lin") * (n_layers // 2 + 1),
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                return HybridModel(cfg), None

            if args_fam in ("sandwich", "v0-looped-sandwich"):
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                mask = swa_mask(cfg, dtype=torch.float32)
                return SandwichModel(cfg), mask

            if args_fam == "composition":
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                mask = swa_mask(cfg, dtype=torch.float32)
                return CompositionModel(cfg), mask

            if args_fam in ("rlt", "v0-rlt"):
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                mask = swa_mask(cfg, dtype=torch.float32)
                return RLTModel(cfg), mask

            if args_fam in ("coconut", "v0-coconut"):
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                mask = swa_mask(cfg, dtype=torch.float32)
                return CoconutModel(cfg, n_layers=n_layers, latent_tokens=1), mask

            if args_fam == "lotus":
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                mask = swa_mask(cfg, dtype=torch.float32)
                return LotusModel(cfg), mask

            if args_fam == "codi":
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                mask = swa_mask(cfg, dtype=torch.float32)
                return CodiModel(cfg), mask

            if args_fam == "simcot":
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                mask = swa_mask(cfg, dtype=torch.float32)
                return SimCoTModel(cfg), mask

            if args_fam in ("best_block", "best-block"):
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                return BestBlockModel(cfg), None

            if args_fam in ("chain_pool", "chain-pool"):
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                return ChainPoolModel(cfg), None

            if args_fam in ("spec_router", "spec-router"):
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                return SpecRouterModel(cfg), None

            if args_fam == "ultra":
                final_act = cfg_overrides.pop("act", "relu2")
                cfg = M2RModelConfig(
                    d_model=d_model, n_layers=n_layers,
                    d_ff=max(d_model * 4, 256),
                    layer_types=("swa",) * n_layers,
                    q_heads=max(1, d_model // 64), kv_heads=1,
                    vocab_size=512, readout="tied", act=final_act,
                    **cfg_overrides,
                )
                return UltraModel(cfg), None

            raise ValueError("Unknown family: " + args_fam)

        # Rebuild run() inline for the worker
        def _run_family(fam, cfg_dict, do_compile):
            d_models = cfg_dict.get("d_models", [64])
            n_layers_list = cfg_dict.get("n_layers", [2])
            seq_lens = cfg_dict.get("seq_lens", [512])
            windows = cfg_dict.get("windows", [256])
            nope_layers_list = cfg_dict.get("nope_layers", [0])
            n_experts_list = cfg_dict.get("n_experts", [0])
            rope_base_list = cfg_dict.get("rope_base", [10000.0])
            act_list = cfg_dict.get("act", ["relu2"])
            n_steps = cfg_dict.get("n_steps", 5)
            batch_size = 1
            vocab_size = 512

            # Resolve dtype from config
            dtype_str = cfg_dict.get("dtype", ["float32"])
            if isinstance(dtype_str, str):
                dtype_str = [dtype_str]
            dtype = dtype_str[0] if dtype_str else "float32"
            torch_dtype = _str_to_torch_dtype(dtype)

            seq_results = {}
            configs_run = 0
            fam_start = time.time()
            last_progress = fam_start
            _worker_timeout = cfg_dict.get("early_stop_timeout", 600)

            # Extract yarn sweep lists from config
            yarn_factor_list = cfg_dict.get("yarn_factor", [1.0])
            if isinstance(yarn_factor_list, (int, float)):
                yarn_factor_list = [float(yarn_factor_list)]
            yarn_temp_list = cfg_dict.get("yarn_temp", [1.0])
            if isinstance(yarn_temp_list, (int, float)):
                yarn_temp_list = [float(yarn_temp_list)]
            yarn_mode_list = cfg_dict.get("yarn_mode", ["ntk"])
            if isinstance(yarn_mode_list, str):
                yarn_mode_list = [yarn_mode_list]

            for d_model in d_models:
                for n_layers in n_layers_list:
                    for window in windows:
                        for nope_layers in nope_layers_list:
                            for n_exp in n_experts_list:
                                for rb in rope_base_list:
                                    for act in act_list:
                                        for yarn_factor in yarn_factor_list:
                                            for yarn_temp in yarn_temp_list:
                                                for yarn_mode in yarn_mode_list:
                                                    overrides = {"fp_thresh": 0.01, "max_iter": 10} if fam in ("fprm", "v0-fprm") else {}
                                                    # Early-stop check
                                                    if _worker_timeout > 0:
                                                        elapsed = time.time() - fam_start
                                                        no_progress = (configs_run == 0 and elapsed > _worker_timeout)
                                                        stuck = (configs_run > 0 and
                                                                 (time.time() - last_progress) > _worker_timeout)
                                                        if no_progress or stuck:
                                                            reason = "0 configs" if no_progress else f"no progress for {(time.time() - last_progress):.0f}s"
                                                            print(f"[bench_all_families] {fam}: EARLY STOP — {elapsed:.0f}s total, {reason}, aborting")
                                                            break
                                                    model, mask = _build(fam, d_model, n_layers, {
                                                        **{k: v for k, v in overrides.items() if k not in ("act",)},
                                                        "window": window,
                                                        "nope_layers": nope_layers,
                                                        "n_experts": n_exp,
                                                        "rope_base": rb,
                                                        "act": act,
                                                        "yarn_factor": yarn_factor,
                                                        "yarn_temp": yarn_temp,
                                                        "yarn_mode": yarn_mode,
                                                    } if fam not in (
                                                        "v0-allswa-2l-w128", "v0-allswa-2l-w128-f1024",
                                                        "v0-allswa-2l-w64", "v0-allswa-3l-w128"
                                                    ) else {k: v for k, v in overrides.items() if k not in ("act",)})
                                                    # Cast model to target dtype for memory savings
                                                    model = model.to(torch_dtype)
                                                    # Also cast mask to target dtype if it was built in _build
                                                    if mask is not None:
                                                        mask = mask.to(torch_dtype)

                                                    if do_compile:
                                                        torch.compiler.reset()
                                                        model = torch.compile(model, mode="reduce-overhead")

                                                    if mask is None and fam in (
                                                        "v0", "v0-allswa", "v0-allswa-1l", "v0-allswa-2l",
                                                        "v0-allswa-2l-d128", "v0-allswa-2l-d192",
                                                        "v0-allswa-2l-f1024", "v0-allswa-2l-w128",
                                                        "v0-allswa-2l-w128-f1024", "v0-allswa-2l-w64",
                                                        "v0-allswa-3l", "v0-allswa-3l-w128",
                                                        "v0-allswa-4l", "v0-allswa-6l-d192",
                                                        "v0-d192", "v0-looped-sandwich", "sandwich",
                                                    ):
                                                        cfg_base = {
                                                            "d_model": d_model, "n_layers": n_layers,
                                                            "d_ff": max(d_model * 4, 256),
                                                            "q_heads": max(1, d_model // 64),
                                                            "kv_heads": 1, "vocab_size": 512,
                                                            "readout": "tied", "act": act, "window": window,
                                                        }
                                                        mc = M2RModelConfig(**cfg_base)
                                                        mask = swa_mask(mc, dtype=torch_dtype)

                                                    # Create fresh idx per seq_len to avoid shape carryover from backward
                                                    for seq_len in seq_lens:
                                                        seq_idx = torch.randint(0, vocab_size, (batch_size, seq_len))

                                                        # Forward
                                                        model.eval()
                                                        t0 = time.perf_counter()
                                                        out = None
                                                        for _ in range(n_steps):
                                                            if mask is not None:
                                                                out = model.body(seq_idx, mask)
                                                            else:
                                                                out = model.body(seq_idx, None)
                                                        fwd_ms = (time.perf_counter() - t0) / n_steps * 1000
                                                        fwd_loss = 0.0
                                                        if isinstance(out, torch.Tensor) and out.numel() > 0:
                                                            out_mean = out.float().mean()
                                                            if out_mean.is_floating_point():
                                                                fwd_loss = torch.nn.functional.mse_loss(
                                                                    out_mean, torch.zeros((), device=out.device, dtype=out.dtype),
                                                                ).item()
                                                            else:
                                                                fwd_loss = 0.0
                                                        else:
                                                            fwd_loss = 0.0

                                                        # Inference
                                                        t0 = time.perf_counter()
                                                        for _ in range(n_steps):
                                                            with torch.no_grad():
                                                                h = model.body(seq_idx, mask) if mask is not None else model.body(seq_idx, None)
                                                                _ = model.tied_logits(h)
                                                        inf_ms = (time.perf_counter() - t0) / n_steps * 1000

                                                        # Backward — skip for seq_len > 65536 (PyTorch CPU autograd hangs)
                                                        if seq_len <= 65536:
                                                            model.train()
                                                            t0 = time.perf_counter()
                                                            for _ in range(max(1, n_steps // 4)):
                                                                model.zero_grad()
                                                                if mask is not None:
                                                                    out = model.body(seq_idx, mask)
                                                                else:
                                                                    out = model.body(seq_idx, None)
                                                                out.sum().backward()
                                                            bwd_ms = (time.perf_counter() - t0) / max(1, n_steps // 4) * 1000
                                                            bwd_tok_s = round((batch_size * seq_len) / (bwd_ms / 1000), 1) if bwd_ms > 0 else 0
                                                        else:
                                                            bwd_ms = 0
                                                            bwd_tok_s = 0

                                                        tok_s = round((batch_size * seq_len) / (fwd_ms / 1000), 1) if fwd_ms > 0 else 0
                                                        inf_tok_s = round((batch_size * seq_len) / (inf_ms / 1000), 1) if inf_ms > 0 else 0
                                                        bwd_tok_s = round((batch_size * seq_len) / (bwd_ms / 1000), 1) if bwd_ms > 0 else 0
                                                        l3 = round(sum(p.numel() * p.element_size() for p in model.parameters()) * 3 / 1e6, 2)

                                                        key = f"seq_{seq_len}_d{d_model}_l{n_layers}_w{window}_nl{nope_layers}_ne{n_exp}_rb{rb}_a{act}_yf{yarn_factor}_yt{yarn_temp}_ym{yarn_mode}"
                                                        if key in seq_results:
                                                            continue

                                                        seq_results[key] = BenchSeqResult(
                                                            forward_ms=round(fwd_ms, 3), tok_s=tok_s, loss_step=round(fwd_loss, 6),
                                                            l3_cache_mb=l3, inference_ms=round(inf_ms, 3), inference_tok_s=inf_tok_s,
                                                            backward_ms=round(bwd_ms, 3), backward_tok_s=bwd_tok_s,
                                                            tps_lps_ratio=round(tok_s / round(fwd_loss, 6), 2) if round(fwd_loss, 6) > 0 else 0,
                                                            seq_len=seq_len, d_model=d_model, n_layers=n_layers,
                                                            window=window, nope_layers=nope_layers, n_experts=n_exp,
                                                            rope_base=rb, act=act,
                                                            yarn_factor=yarn_factor,
                                                            yarn_temp=yarn_temp,
                                                            yarn_mode=yarn_mode,
                                                        )
                                                        configs_run += 1
                                                        last_progress = time.time()

            return BenchAllFamilyResult(
                family=fam, d_model=d_models[0], n_layers=n_layers_list[0],
                status="ok", model_type="multiple", seq_results=seq_results,
            )

        family_result = _run_family(family_name, config, compile_model)
        d = family_result.to_dict() if hasattr(family_result, "to_dict") else family_result
        return {"family": family_name, "status": "ok", "data": d}
    except Exception as e:
        import traceback
        return {"family": family_name, "status": "error", "error": str(e), "traceback": traceback.format_exc()}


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

        final_act = cfg_overrides.pop("act", "relu2")
        window = cfg_overrides.pop("window", 256)
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
            window=window,
            **cfg_overrides,
        )
        model = FPRMModel(cfg)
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

        # Determine layer_types based on variant
        if family_name == "v0-allswa":
            # All SWA (no linear layers)
            layer_types = ("swa",) * n_layers
        elif family_name == "v0-allswa-1l":
            # 1 linear + rest SWA (1:5 pattern)
            layer_types = ("lin",) + ("swa",) * (n_layers - 1)
        elif family_name == "v0-allswa-2l":
            # 2 linear + rest SWA (2:4 pattern)
            layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
        elif family_name == "v0-allswa-2l-d128":
            layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
            cfg_overrides = {**cfg_overrides, "d_ff": 128}
        elif family_name == "v0-allswa-2l-d192":
            layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
            cfg_overrides = {**cfg_overrides, "d_ff": 192}
        elif family_name == "v0-allswa-2l-f1024":
            layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
            cfg_overrides["ff_hidden"] = 1024
        elif family_name == "v0-allswa-2l-w128":
            layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
            cfg_overrides["window"] = 128
        elif family_name == "v0-allswa-2l-w128-f1024":
            layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
            cfg_overrides = {**cfg_overrides, "window": 128, "ff_hidden": 1024}
        elif family_name == "v0-allswa-2l-w64":
            layer_types = ("lin", "lin") + ("swa",) * (n_layers - 2)
            cfg_overrides["window"] = 64
        elif family_name == "v0-allswa-3l":
            # 3 linear + rest SWA (3:3 pattern)
            layer_types = ("lin", "lin", "lin") + ("swa",) * (n_layers - 3)
        elif family_name == "v0-allswa-3l-w128":
            layer_types = ("lin", "lin", "lin") + ("swa",) * (n_layers - 3)
            cfg_overrides["window"] = 128
        elif family_name == "v0-allswa-4l":
            # 4 linear + rest SWA (4:2 pattern)
            layer_types = ("lin",) * 4 + ("swa",) * (n_layers - 4)
        elif family_name == "v0-allswa-6l-d192":
            layer_types = ("swa",) * n_layers
            cfg_overrides["d_ff"] = 192
        elif family_name == "v0-d192":
            # Standard v0 pattern at d=256 l=6
            layer_types = ("lin", "swa", "swa", "lin", "swa", "lin")[:n_layers]
        elif family_name == "v0-looped-sandwich":
            # Sandwich pattern: swa, swa, swa, swa
            layer_types = ("swa",) * n_layers
        else:
            # Default v0 pattern: lin, swa, swa, lin, swa, lin
            layer_types = ("lin", "swa", "swa", "lin", "swa", "lin")[:n_layers]

        # Allow cfg_overrides["d_ff"] to override the default
        base_d_ff = max(d_model * 4, 256)
        final_d_ff = cfg_overrides.pop("d_ff", base_d_ff)

        # Allow cfg_overrides["act"] to override the default
        final_act = cfg_overrides.pop("act", "relu2")

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=final_d_ff,
            layer_types=layer_types,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = Model(cfg)
        return model, mask

    # --- v1 family (V1Config + V1Model) ---
    if family_name == "v1":
        from ...model.v1.config import V1Config
        from ...model.v1.core import V1Model

        final_act = cfg_overrides.pop("act", "relu2")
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
            act=final_act,
            **cfg_overrides,
        )
        model = V1Model(cfg)
        return model, None

    # --- v2 family (LinearAttentionBlock, no SWA — config layer_types unused) ---
    if family_name == "v2":
        from ...config import ModelConfig
        from ...model.core import V2Model

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
            **cfg_overrides,
        )
        model = V2Model(cfg)
        return model, None

    # --- hybrid family ---
    if family_name == "hybrid":
        from ...config import ModelConfig
        from ...model.core import HybridModel

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa", "lin") * (n_layers // 2 + 1),
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
            **cfg_overrides,
        )
        model = HybridModel(cfg)
        return model, None

    # --- sandwich (looped) family ---
    if family_name in ("sandwich", "v0-looped-sandwich"):
        from ...config import ModelConfig
        from ...model.sandwich_model import SandwichModel
        from ...model.swa import swa_mask

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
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

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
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

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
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

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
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

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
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

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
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

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = SimCoTModel(cfg)
        return model, mask

    # --- composed models (best_block, chain_pool, spec_router, ultra) ---
    if family_name in ("best_block", "best-block"):
        from ...config import ModelConfig
        from ...model.best_block_model import BestBlockModel

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
            **cfg_overrides,
        )
        model = BestBlockModel(cfg)
        return model, None

    if family_name in ("chain_pool", "chain-pool"):
        from ...config import ModelConfig
        from ...model.chain_pool_model import ChainPoolModel

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
            **cfg_overrides,
        )
        model = ChainPoolModel(cfg)
        return model, None

    if family_name in ("spec_router", "spec-router"):
        from ...config import ModelConfig
        from ...model.spec_router_model import SpecRouterModel

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
            **cfg_overrides,
        )
        model = SpecRouterModel(cfg)
        return model, None

    if family_name == "ultra":
        from ...config import ModelConfig
        from ...model.ultra_model import UltraModel

        final_act = cfg_overrides.pop("act", "relu2")
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act=final_act,
            **cfg_overrides,
        )
        model = UltraModel(cfg)
        return model, None

    raise ValueError("Unknown family: " + family_name)


if __name__ == "__main__":
    # Use spawn on macOS — fork corrupts torch/cuBLAS state in child processes
    import multiprocessing as _mp
    _mp.set_start_method("spawn", force=True)
    
    args = parse_args()

    if args.smoke:
        tier = "smoke"
    elif args.tier:
        tier = args.tier
    else:
        tier = "quick"

    t = TIERS[tier]

    # Build timestamped output directory (avoids clobbering previous runs)
    utc_ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    run_dir = Path(args.output_dir) / utc_ts
    run_dir.mkdir(parents=True, exist_ok=True)

    # Create/update symlink to latest run
    symlink_dir = Path(args.output_dir)
    latest_link = symlink_dir / "latest"
    try:
        if latest_link.exists() or latest_link.is_symlink():
            latest_link.unlink()
        latest_link.symlink_to(run_dir.name)
    except OSError:
        # Windows or permission issue — skip symlink
        pass

    # Build per-family configs — filter for global mixing families if tier requires it
    _GLOBAL_MIXING = {
        "v0",
        "v0-allswa-1l",
        "v0-allswa-2l",
        "v0-allswa-3l",
        "v0-allswa-4l",
        "v0-d192",
        "v2",
        "hybrid",
        "chain_pool",
        "chain-pool",
    }
    families = args.families if args.families else t["families"]
    if families is None:
        families = ALL_FAMILIES
    if t.get("global_mixing_only", False):
        families = [f for f in families if f in _GLOBAL_MIXING]

    family_configs = []
    for family_name in families:
        config = _build_family_config(args, t, family_name, use_checkpoint=args.checkpoint)
        config["early_stop_timeout"] = args.early_stop_timeout
        family_configs.append((family_name, json.dumps(config), args.compile, str(run_dir)))

    total_families = len(family_configs)

    # Determine worker count before printing
    if args.workers == 0:
        n_workers = os.cpu_count() or 1
    else:
        n_workers = args.workers

    print(f"[bench_all_families] Run dir: {run_dir}")
    print(f"[bench_all_families] Symlink: {latest_link} -> {run_dir.name}")
    print(f"[bench_all_families] Families: {total_families}, Workers: {n_workers}")
    _flush()

    # Run benchmarks — serial or parallel
    all_results: dict[str, BenchAllFamilyResult] = {}
    start_time = time.time()

    # Open the output JSONL file early for incremental writes
    suffix = "_compiled" if args.compile else ""
    output_file = run_dir / f"all_families{suffix}.jsonl"
    output_fh = open(output_file, "w", encoding="utf-8")

    def _write_family(name: str, data: BenchAllFamilyResult) -> None:
        """Write one family's result to the JSONL file immediately."""
        output_fh.write(json.dumps(data.to_dict(), default=lambda o: o.to_dict() if hasattr(o, "to_dict") else str(o)) + "\n")
        output_fh.flush()

    if n_workers <= 1:
        # Serial execution
        for i, (family_name, config_str, compile_model, _) in enumerate(family_configs):
            config = json.loads(config_str)
            family_start = time.time()
            print(f"\n{'='*60}")
            print(f"[{i+1}/{total_families}] Running family: {family_name}")
            print(f"{'='*60}")
            _flush()

            try:
                results = run(config, compile_model=compile_model)
                family_result = results.get(family_name)
                if family_result is not None:
                    all_results[family_name] = family_result
                    _write_family(family_name, family_result)
                    n_configs = len(family_result.seq_results) if family_result.seq_results else 0
                    print(f"[{i+1}/{total_families}] {family_name}: OK ({n_configs} configs)")
                else:
                    print(f"[{i+1}/{total_families}] {family_name}: ERROR (no result)")
            except Exception as e:
                print(f"[{i+1}/{total_families}] {family_name}: FAILED ({e})")
                all_results[family_name] = BenchAllFamilyResult(
                    family=family_name,
                    d_model=config.get("d_models", [64])[0],
                    n_layers=config.get("n_layers", [2])[0],
                    status="error",
                    error=str(e),
                )
                _write_family(family_name, all_results[family_name])

            elapsed = time.time() - family_start
            print(f"  Completed in {elapsed:.1f}s")
            _flush()

    else:
        # Parallel execution
        print(f"\n[bench_all_families] Launching {n_workers} parallel workers...")
        _flush()

        with ProcessPoolExecutor(max_workers=n_workers) as executor:
            future_to_family = {}
            for family_name, config_str, compile_model, _ in family_configs:
                future = executor.submit(
                    _run_single_family,
                    [family_name, config_str, compile_model, str(run_dir)],
                )
                future_to_family[future] = family_name

            for future in as_completed(future_to_family):
                family_name = future_to_family[future]
                try:
                    result = future.result()
                except Exception as exc:
                    print(f"\n[ERROR] {family_name}: {exc}")
                    _flush()
                    all_results[family_name] = BenchAllFamilyResult(
                        family=family_name,
                        d_model=t["d_models"][0],
                        n_layers=t["n_layers"][0],
                        status="error",
                        error=str(exc),
                    )
                    _write_family(family_name, all_results[family_name])
                    continue

                print(f"[PARALLEL] {family_name}: got result, status={result.get('status')}")
                _flush()

                if result["status"] == "ok":
                    # Reconstruct from dict — seq_results values may be dicts (from JSON) or BenchSeqResult objects
                    d = result["data"]
                    sr = d.get("seq_results", {})
                    if isinstance(sr, dict):
                        reconstructed = {}
                        for k, v in sr.items():
                            if isinstance(v, BenchSeqResult):
                                reconstructed[k] = v
                            elif isinstance(v, dict):
                                reconstructed[k] = BenchSeqResult(**v)
                            else:
                                # Already converted by JSON serializer fallback
                                reconstructed[k] = BenchSeqResult(**v)
                        seq_results = reconstructed
                    else:
                        seq_results = {}
                    family_result = BenchAllFamilyResult(
                        family=d["family"],
                        d_model=d.get("d_model", t["d_models"][0]),
                        n_layers=d.get("n_layers", t["n_layers"][0]),
                        status="ok",
                        model_type="multiple",
                        seq_results=seq_results,
                    )
                    all_results[family_name] = family_result
                    _write_family(family_name, family_result)
                    print(f"\n[PASS] {family_name}: {len(seq_results)} configs")
                else:
                    print(f"\n[FAIL] {family_name}: {result.get('error', 'unknown')}")
                    family_result = BenchAllFamilyResult(
                        family=family_name,
                        d_model=t["d_models"][0],
                        n_layers=t["n_layers"][0],
                        status="error",
                        error=result.get("error", "unknown"),
                    )
                    all_results[family_name] = family_result
                    _write_family(family_name, family_result)
                _flush()

    elapsed_total = time.time() - start_time
    print(f"\n{'='*60}")
    print(f"SUMMARY")
    print(f"{'='*60}")

    ok_count = 0
    fail_count = 0
    for family_name in families:
        result = all_results.get(family_name)
        if result and result.status == "ok":
            n_configs = len(result.seq_results) if hasattr(result, "seq_results") else 0
            print(f"  {family_name:30s} OK   ({n_configs} configs)")
            ok_count += 1
        else:
            err = result.error if result else "missing"
            print(f"  {family_name:30s} FAIL ({err})")
            fail_count += 1

    print(f"\n{ok_count}/{total_families} families succeeded ({fail_count} failed)")
    print(f"Total wall time: {elapsed_total:.1f}s")

    # Close the JSONL file (already written incrementally)
    output_fh.close()
    print(f"\nBenchmark complete. Results written to {output_file}")
    print(f"Latest symlink: {latest_link}")
    _flush()
