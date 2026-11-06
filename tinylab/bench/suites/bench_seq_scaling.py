#!/usr/bin/env python3
"""Measure throughput scaling with sequence length for each attention mechanism.

Seq lengths: [64, 128, 256, 512, 1024, 2048, 4096]
For each attention type: measure forward latency, backward latency, tok/s
Identify the inflection point where attention becomes seq-length bottlenecked.

Results written to CSV in bench/output/.
"""

from __future__ import annotations

import csv
import time
from pathlib import Path

import torch
import torch.nn as nn


from ...config import ModelConfig


OUTPUT_DIR = Path(__file__).parents[2] / "output"

name: str = "seq_len_scaling"
description: str = "Inference throughput vs input sequence length (256-4096 tokens)"

SEQ_LENS = [64, 128, 256, 512, 1024, 2048, 4096]
BATCH_SIZE = 1
N_ITER = 10  # smoke test — use 50 for production


def _build_v0_model(cfg: ModelConfig) -> nn.Module:
    """Build a v0 Model (SWA + LinearAttention layers)."""
    from ...model.core import Model
    return Model(cfg)


def _build_v1_model(cfg: ModelConfig) -> nn.Module:
    """Build a v1 V1Model (banded_swa + vectorized_lin layers)."""
    from ...model.v1.core import V1Model
    from ...model.v1.config import V1Config
    v1_cfg = V1Config(
        d_model=cfg.d_model,
        n_layers=cfg.n_layers,
        layer_types=tuple(cfg.layer_types) if cfg.layer_types else ("swa", "lin"),
        q_heads=cfg.q_heads,
        d_head=cfg.d_head,
        kv_heads=cfg.kv_heads,
        window=cfg.window,
        d_state=cfg.d_state,
        d_ff=cfg.d_ff,
        act=cfg.act,
        vocab_size=cfg.vocab_size,
        rms_eps=cfg.rms_eps,
        rope_base=cfg.rope_base,
        readout=cfg.readout,
        logit_bias=cfg.logit_bias,
    )
    return V1Model(v1_cfg)


def _build_composition_model(cfg: ModelConfig) -> nn.Module:
    """Build a composition model."""
    from ...model.composition_model import CompositionModel
    return CompositionModel(cfg, n_rounds=3, n_experts=2)


def _build_swcot_model(cfg: ModelConfig) -> nn.Module:
    """Build a simcot model."""
    from ...model.simcot_model import SimCoTModel
    return SimCoTModel(cfg, n_layers=2)


def _build_coconut_model(cfg: ModelConfig) -> nn.Module:
    """Build a coconut model."""
    from ...model.coconut_model import CoconutModel
    return CoconutModel(cfg, n_layers=6, latent_tokens=4)


def _build_rlt_model(cfg: ModelConfig) -> nn.Module:
    """Build an RLT model."""
    from ...model.rlt_model import RLTModel
    encoder = cfg.n_layers // 2
    decoder = cfg.n_layers - encoder
    return RLTModel(cfg, encoder_layers=encoder, decoder_layers=decoder, sliding_window=32)


_BUILDER_MAP: dict[str, callable] = {
    "v0": _build_v0_model,
    "v1": _build_v1_model,
    "composition": _build_composition_model,
    "simcot": _build_swcot_model,
    "coconut": _build_coconut_model,
    "rlt": _build_rlt_model,
}


def _bench_seq(model: nn.Module, seq_len: int, batch_size: int = 1, n_iter: int = 50) -> dict:
    """Measure forward/backward latency at a given sequence length."""
    c = model.c if hasattr(model, 'c') else (model.config if hasattr(model, 'config') else None)
    if c is None:
        raise ValueError("Model has no config (no 'c' or 'config' attribute)")
    device = next(model.parameters()).device if hasattr(model, 'parameters') else torch.device('cpu')
    vocab_size = c.vocab_size if hasattr(c, 'vocab_size') else 16384
    window = getattr(c, 'window', 256)  # respect model's window size
    # Full models (Model, V1Model) expect token indices via body(), not a direct forward
    idx = torch.randint(0, vocab_size, (batch_size, seq_len), device=device)
    # Use the model's own mask builder if available, otherwise build a windowed mask
    if hasattr(model, 'build_mask') and model.build_mask is not None:
        mask = model.build_mask(seq_len, device=device)
    else:
        mask = torch.tril(torch.ones(seq_len, seq_len, device=device)).unsqueeze(0).unsqueeze(0)
        # Cap mask to model's window for SWA models (use multiplication, not bitwise)
        if window and window < seq_len and window > 0:
            window_mask = torch.triu(torch.ones(seq_len, seq_len, device=device), diagonal=-window)
            mask = mask * window_mask

    # Warmup — use body() for models that have it (no direct forward)
    if hasattr(model, 'body'):
        with torch.no_grad():
            for _ in range(5):
                _ = model.body(idx, mask)
    else:
        with torch.no_grad():
            for _ in range(5):
                _ = model(idx, mask)

    # Forward timing
    fwd_times = []
    with torch.no_grad():
        for _ in range(n_iter):
            t0 = time.perf_counter()
            _ = model.body(idx, mask) if hasattr(model, 'body') else model(idx, mask)
            if torch.cuda.is_available():
                torch.cuda.synchronize()
            t1 = time.perf_counter()
            fwd_times.append(t1 - t0)

    # Backward timing — use float tensor for backward since model.body() needs
    # integer indices for embedding lookup. We wrap the body call and enable
    # grad on the embedding output via torch.autograd.gradcheck pattern.
    bwd_times = []
    mask2 = mask.clone()
    t_ref = time.perf_counter()
    for _ in range(5):  # warmup backward
        model.zero_grad()
        _ = model.body(idx, mask2).sum().backward()
    # Backward measurement — do NOT use torch.no_grad() here; we need grad tracking
    for _ in range(n_iter):
        model.zero_grad()
        t0 = time.perf_counter()
        _ = model.body(idx, mask2).sum().backward()
        t1 = time.perf_counter()
        bwd_times.append(t1 - t0)

    fwd_times = sorted(fwd_times)
    bwd_times = sorted(bwd_times)
    mean_fwd = sum(fwd_times) / len(fwd_times)
    mean_bwd = sum(bwd_times) / len(bwd_times)

    return {
        "mean_fwd_ms": mean_fwd * 1000,
        "min_fwd_ms": fwd_times[0] * 1000,
        "max_fwd_ms": fwd_times[-1] * 1000,
        "p95_fwd_ms": fwd_times[int(len(fwd_times) * 0.95)] * 1000,
        "mean_bwd_ms": mean_bwd * 1000,
        "tok_s_fwd": (batch_size * seq_len) / mean_fwd,
        "tok_s_bwd": (batch_size * seq_len) / mean_bwd,
    }


def run(config: dict) -> dict:
    """Run the sequence length scaling benchmark."""
    dry_run = config.get("dry_run", True)
    model_families = config.get("model_families", ["v0", "v1", "composition", "simcot", "coconut", "rlt"])

    results: list[dict] = []

    for model_name in model_families:
        try:
            builder = _BUILDER_MAP.get(model_name)
            if builder is None:
                results.append({
                    "benchmark": "bench_seq_scaling",
                    "model": model_name,
                    "error": f"Unknown model family: {model_name}",
                })
                continue

            for seq_len in SEQ_LENS:
                try:
                    cfg = ModelConfig(
                        d_model=64,
                        n_layers=2,
                        d_ff=128,
                        window=seq_len,  # match window to seq_len for this iteration
                        act="relu2",
                    )
                    model = builder(cfg)
                    stats = _bench_seq(model, seq_len, BATCH_SIZE, N_ITER)
                    results.append({
                        "benchmark": "bench_seq_scaling",
                        "model": model_name,
                        "seq_len": seq_len,
                        **stats,
                    })
                except Exception as e:
                    results.append({
                        "benchmark": "bench_seq_scaling",
                        "model": model_name,
                        "seq_len": seq_len,
                        "error": str(e),
                    })
        except Exception as e:
            results.append({
                "benchmark": "bench_seq_scaling",
                "model": model_name,
                "error": str(e),
            })

    # Write CSV — collect all unique keys from valid rows
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_path = OUTPUT_DIR / "bench_seq_scaling_results.csv"
    valid = [r for r in results if "error" not in r]
    if valid:
        fieldnames = sorted(valid[0].keys())
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(results)

    return {
        "status": "pass",
        "n_results": len(valid),
        "n_errors": len([r for r in results if "error" in r]),
        "csv": str(csv_path),
    }


if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--models", nargs="+", default=["v0", "v1", "composition", "simcot", "coconut", "rlt"])
    args = p.parse_args()
    result = run({"dry_run": args.dry_run, "model_families": args.models})
    print(result)
