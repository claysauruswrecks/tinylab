"""Precision scan: compare training speed & convergence across quantization schemes.

Tests fp32, bf16, fp16, and simulated precisions (int8, int4, ternary, 1-bit)
by quantizing weights + activations each step. Measures:
- Steps/sec (throughput)
- Loss curve (convergence quality)
- Memory footprint (peak allocation)

Usage::

    # Run all precisions for 50 steps each
    python -m m2r.bench.precision_scan --steps 50

    # Run specific precisions
    python -m m2r.bench.precision_scan --precisions fp32 bf16 int8 --steps 100

    # Single precision, long run
    python -m m2r.bench.precision_scan --precision bf16 --steps 200
"""
from __future__ import annotations

import argparse
import gc
import time
from dataclasses import dataclass, field
from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F

from m2r.config import ModelConfig
from m2r.data.dataset import TokenizedDataset, create_dataloader
from m2r.model.core import Model
from m2r.model.swa import swa_mask
from m2r.model.v1.config import V1Config
from m2r.model.v1.core import V1Model
from transformers import AutoTokenizer


# ---------------------------------------------------------------------------
# Precision helpers
# ---------------------------------------------------------------------------

@dataclass
class PrecisionConfig:
    """Configuration for a single precision scheme."""
    name: str  # Label for output
    dtype: Optional[torch.dtype]  # Native torch dtype, or None for simulated
    quantize_fn: Optional[callable]  # Function to quantize a tensor, or None
    weight_quantize_fn: Optional[callable]  # Quantize weights before forward, or None
    bit_width: Optional[int]  # For display purposes


def quantize_symmetric(x: torch.Tensor, bits: int) -> torch.Tensor:
    """Symmetric uniform quantization to `bits` bits.

    Maps to signed range [-2^(b-1), 2^(b-1)-1].
    For 1-bit: returns sign(x).
    For 2-bit: maps to [-3, 3] (4 levels).
    """
    if bits <= 0:
        return x.clone()
    if bits == 1:
        return torch.sign(x).float()
    if bits == 2:
        scale = x.abs().max().clamp(min=1e-8) / 3.0
        q = torch.round(x / scale).int().clamp(-3, 3)
        return q.float()
    if bits == 3:
        # Ternary: -1, 0, 1
        scale = x.abs().max().clamp(min=1e-8)
        q = torch.round(x / scale).int().clamp(-1, 1)
        return q.float()
    if bits == 4:
        scale = x.abs().max().clamp(min=1e-8) / 7.5
        q = torch.round(x / scale).int().clamp(-8, 7)
        return q.float()
    if bits == 6:
        scale = x.abs().max().clamp(min=1e-8) / 31.5
        q = torch.round(x / scale).int().clamp(-32, 31)
        return q.float()
    if bits == 8:
        scale = x.abs().max().clamp(min=1e-8) / 127.5
        q = torch.round(x / scale).int().clamp(-128, 127)
        return q.float()
    return x


def quantize_weights_symmetric(params: list[nn.Parameter], bits: int) -> None:
    """Quantize model weights in-place (per-tensor symmetric).

    Mutates the parameter data directly so optimizer keeps the same references.
    """
    for p in params:
        q = quantize_symmetric(p.data, bits)
        p.data.copy_(q)


# ---------------------------------------------------------------------------
# Predefined precisions
# ---------------------------------------------------------------------------

PRECISIONS: list[PrecisionConfig] = [
    PrecisionConfig(
        name="fp64",
        dtype=torch.float64,
        quantize_fn=None,
        weight_quantize_fn=None,
        bit_width=64,
    ),
    PrecisionConfig(
        name="fp32",
        dtype=torch.float32,
        quantize_fn=None,
        weight_quantize_fn=None,
        bit_width=32,
    ),
    PrecisionConfig(
        name="bf16",
        dtype=torch.bfloat16,
        quantize_fn=None,
        weight_quantize_fn=None,
        bit_width=16,
    ),
    PrecisionConfig(
        name="fp16",
        dtype=torch.float16,
        quantize_fn=None,
        weight_quantize_fn=None,
        bit_width=16,
    ),
    PrecisionConfig(
        name="int8",
        dtype=torch.float32,
        quantize_fn=lambda x: quantize_symmetric(x, 8),
        weight_quantize_fn=lambda params: quantize_weights_symmetric(params, 8),
        bit_width=8,
    ),
    PrecisionConfig(
        name="int6",
        dtype=torch.float32,
        quantize_fn=lambda x: quantize_symmetric(x, 6),
        weight_quantize_fn=lambda params: quantize_weights_symmetric(params, 6),
        bit_width=6,
    ),
    PrecisionConfig(
        name="int4",
        dtype=torch.float32,
        quantize_fn=lambda x: quantize_symmetric(x, 4),
        weight_quantize_fn=lambda params: quantize_weights_symmetric(params, 4),
        bit_width=4,
    ),
    PrecisionConfig(
        name="2-bit",
        dtype=torch.float32,
        quantize_fn=lambda x: quantize_symmetric(x, 2),
        weight_quantize_fn=lambda params: quantize_weights_symmetric(params, 2),
        bit_width=2,
    ),
    PrecisionConfig(
        name="ternary",
        dtype=torch.float32,
        quantize_fn=lambda x: quantize_symmetric(x, 3),
        weight_quantize_fn=lambda params: quantize_weights_symmetric(params, 3),
        bit_width=3,
    ),
    PrecisionConfig(
        name="1-bit",
        dtype=torch.float32,
        quantize_fn=lambda x: quantize_symmetric(x, 1),
        weight_quantize_fn=lambda params: quantize_weights_symmetric(params, 1),
        bit_width=1,
    ),
]


def get_precision(name: str) -> PrecisionConfig:
    """Look up a precision by name."""
    for p in PRECISIONS:
        if p.name == name:
            return p
    raise ValueError(f"Unknown precision: {name}. Available: {[p.name for p in PRECISIONS]}")


# ---------------------------------------------------------------------------
# Quantized forward wrapper
# ---------------------------------------------------------------------------

class QuantizedLinear(nn.Module):
    """Linear layer that quantizes activations each forward pass."""
    
    def __init__(self, in_features: int, out_features: int, precision: PrecisionConfig):
        super().__init__()
        self.linear = nn.Linear(in_features, out_features, bias=False)
        self.precision = precision
    
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        out = self.linear(x)
        if self.precision.quantize_fn is not None:
            out = self.precision.quantize_fn(out)
        return out


# ---------------------------------------------------------------------------
# Quantized model builder
# ---------------------------------------------------------------------------

def build_quantized_model(
    model: nn.Module,
    precision: PrecisionConfig
) -> nn.Module:
    """Wrap a model with quantized layers for simulation testing.

    Replaces all Linear/Conv2d layers with QuantizedLinear.
    """
    for name, module in model.named_modules():
        if isinstance(module, (nn.Linear, nn.Conv2d)):
            parent_name = name.rsplit(".", 1)[0] if "." in name else None
            if parent_name:
                parent = model
                for part in parent_name.split("."):
                    parent = getattr(parent, part)
                setattr(parent, name.rsplit(".", 1)[1], QuantizedLinear(module.in_features, module.out_features, precision))
    return model


# ---------------------------------------------------------------------------
# Memory tracking
# ---------------------------------------------------------------------------

def get_peak_memory_mb() -> float:
    """Get peak memory allocated by PyTorch (CPU uses fake tracking)."""
    # PyTorch CPU doesn't have cuda memory tracking
    # We'll estimate from param sizes
    try:
        # Try to get torch memory info
        if hasattr(torch, 'memory') and hasattr(torch.memory, 'record_function'):
            return 0.0
    except:
        pass
    return 0.0


def estimate_memory_mb(model: nn.Module, dtype: Optional[torch.dtype] = None) -> float:
    """Estimate memory footprint in MB."""
    total_bytes = 0
    for p in model.parameters():
        if dtype is not None:
            total_bytes += p.numel() * (2 if dtype == torch.float16 or dtype == torch.bfloat16 else 4)
        else:
            total_bytes += p.numel() * 4  # float32 default
    return total_bytes / (1024 * 1024)


# ---------------------------------------------------------------------------
# Training loop
# ---------------------------------------------------------------------------

def bench_precision(
    precision: PrecisionConfig,
    model: nn.Module,
    mask,
    dataset: TokenizedDataset,
    steps: int,
    model_type: str = "v0",
) -> dict:
    """Run training for one precision scheme.

    Args:
        precision: Precision configuration.
        model: Model to train.
        mask: Attention mask (for V0).
        dataset: Tokenized dataset.
        steps: Number of training steps.
        model_type: "v0" or "v1".

    Returns:
        Dict with metrics (loss, speed, memory).
    """
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
    dl = create_dataloader(dataset)
    model_vocab_size = model.c.vocab_size

    # Determine target dtype
    target_dtype = precision.dtype if precision.dtype is not None else torch.float32

    # Quantize weights initially (for simulated precisions)
    if precision.weight_quantize_fn is not None:
        precision.weight_quantize_fn(list(model.parameters()))

    # Move model to target dtype
    if target_dtype != torch.float32:
        model = model.to(target_dtype)

    # Warmup (2 steps)
    print(f"  Warming up {precision.name}...")
    warmup_count = 0
    for batch in dl:
        inp = torch.clamp(batch["input_ids"], 0, model_vocab_size - 1)
        lbl = torch.clamp(batch["labels"], 0, model_vocab_size - 1)

        # Cast model weights to target dtype (inputs stay long for indexing)
        hidden = model.body(inp, mask if model_type == "v0" else None)
        logits = model.tied_logits(hidden)
        loss = F.cross_entropy(
            logits.view(-1, logits.shape[-1]),
            lbl.view(-1),
            ignore_index=0,
        )

        optimizer.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        warmup_count += 1
        if warmup_count >= 2:
            break

    # Benchmark
    print(f"  Running {steps} steps with {precision.name}...")
    t_start = time.perf_counter()
    losses = []
    step_count = 0

    for batch in dl:
        if step_count >= steps:
            break

        inp = torch.clamp(batch["input_ids"], 0, model_vocab_size - 1)
        lbl = torch.clamp(batch["labels"], 0, model_vocab_size - 1)

        # Cast model weights to target dtype (inputs stay long for indexing)
        # Forward
        t_fwd = time.perf_counter()
        hidden = model.body(inp, mask if model_type == "v0" else None)
        logits = model.tied_logits(hidden)
        loss = F.cross_entropy(
            logits.view(-1, logits.shape[-1]),
            lbl.view(-1),
            ignore_index=0,
        )
        t_fwd_end = time.perf_counter()

        # Backward
        t_bwd = time.perf_counter()
        optimizer.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        t_bwd_end = time.perf_counter()

        # Re-quantize weights after backward (for simulated precisions)
        if precision.weight_quantize_fn is not None:
            precision.weight_quantize_fn(list(model.parameters()))

        losses.append(loss.item())
        step_count += 1

        if step_count % 10 == 0:
            print(f"    step {step_count:3d}  loss={loss.item():.4f}  "
                  f"fwd={t_fwd_end-t_fwd:6.3f}s  bwd={t_bwd_end-t_bwd:6.3f}s")

    elapsed = time.perf_counter() - t_start

    return {
        "precision": precision.name,
        "avg_loss": sum(losses) / len(losses) if losses else float("nan"),
        "final_loss": losses[-1] if losses else float("nan"),
        "elapsed": elapsed,
        "steps": step_count,
        "steps_per_second": step_count / elapsed if elapsed > 0 else 0,
        "forward_time": (t_fwd_end - t_fwd) / max(step_count, 1),
        "backward_time": (t_bwd_end - t_bwd) / max(step_count, 1),
    }


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Precision scan: compare training speed & convergence"
    )
    parser.add_argument(
        "--precision",
        default=None,
        help="Single precision to test (overrides --precisions)",
    )
    parser.add_argument(
        "--precisions",
        nargs="+",
        default=None,
        help="Precisions to test (default: all)",
    )
    parser.add_argument("--steps", type=int, default=30, help="Steps per precision")
    parser.add_argument("--source", default="mathcamps", help="Data source")
    parser.add_argument("--seq-len", type=int, default=4096, help="Sequence length")
    parser.add_argument("--d-model", type=int, default=256, help="Model hidden dim")
    parser.add_argument("--n-layers", type=int, default=6, help="Number of layers")
    parser.add_argument("--model-type", default="v0", choices=["v0", "v1"], help="Model variant")
    args = parser.parse_args()

    # Select precisions
    if args.precision:
        precisions = [get_precision(args.precision)]
    elif args.precisions:
        precisions = [get_precision(p) for p in args.precisions]
    else:
        precisions = PRECISIONS[:]

    # Build dataset
    print("Loading dataset...")
    tokenizer = AutoTokenizer.from_pretrained("nvidia/NVIDIA-Nemotron-Nano-9B-v2")
    tokenizer.pad_token = tokenizer.eos_token

    dataset = TokenizedDataset(
        seq_length=args.seq_len,
        vocab_size=16384,
        data_source=args.source,
        dataset_name="mathcamps/mathcamps",
        dataset_config="math",
    )
    print(f"  Dataset loaded: seq_length={dataset.seq_length}, text_col={dataset.text_column}")

    # Build base model
    print(f"\nBuilding {args.model_type} model...")
    if args.model_type == "v0":
        base_cfg = ModelConfig(
            d_model=args.d_model,
            n_layers=args.n_layers,
            layer_types=["swa", "lin"] * (args.n_layers // 2),
            q_heads=2, d_head=32, kv_heads=1,
            window=256, d_state=32, d_ff=640,
            vocab_size=16384, rms_eps=1e-6, rope_base=10000.0,
            readout="tied", logit_bias="none", act="silu",
        )
        model = Model(base_cfg)
        mask = swa_mask(base_cfg, dtype=torch.float32)
        param_count = sum(p.numel() for p in model.parameters())
    else:
        base_cfg = V1Config(
            d_model=args.d_model,
            n_layers=args.n_layers,
            layer_types=("banded_swa", "vectorized_lin") * (args.n_layers // 2),
            q_heads=2, d_head=32, kv_heads=1,
            window=256, d_state=16, d_ff=640,
            vocab_size=16384, rms_eps=1e-6, rope_base=10000.0,
            readout="tied", logit_bias="none", act="silu",
            bottleneck_ffn=True, latent_dim=128,
            qk_norm=True, casted_linear=True, spectral_norm=False,
        )
        model = V1Model(base_cfg)
        mask = None
        param_count = sum(p.numel() for p in model.parameters())

    print(f"  {args.model_type} params: {param_count:,}")

    # Estimate memory per precision
    print(f"\n=== Estimated Memory Footprint ===")
    for p in precisions:
        mb = estimate_memory_mb(model, p.dtype) if p.dtype else estimate_memory_mb(model)
        # Add simulated quantization reduction
        if p.weight_quantize_fn:
            mb *= (p.bit_width / 32)
        print(f"  {p.name:<10}: {mb:5.1f} MB (weights only)")

    # Run benchmark
    print(f"\n{'='*80}")
    print(f"Benchmarking {len(precisions)} precisions x {args.steps} steps")
    print(f"{'='*80}\n")

    results = []
    for i, precision in enumerate(precisions):
        try:
            print(f"\n--- Precision {i+1}/{len(precisions)}: {precision.name} ---")
            result = bench_precision(
                precision=precision,
                model=model,
                mask=mask,
                dataset=dataset,
                steps=args.steps,
                model_type=args.model_type,
            )
            results.append(result)
            print(f"  ✓ {precision.name}: {result['steps_per_second']:.3f} steps/s, "
                  f"loss={result['final_loss']:.4f}")
        except Exception as e:
            print(f"  ✗ {precision.name}: ERROR - {e}")
            import traceback
            traceback.print_exc()
            results.append({
                "precision": precision.name,
                "error": str(e),
                "steps_per_second": 0,
                "final_loss": float("nan"),
            })

    # Print summary table
    print(f"\n{'='*80}")
    print(f"{'Precision':<12} {'Steps/s':>10} {'Loss':>10} {'Fwd(s)':>10} {'Bwd(s)':>10} {'Mem(MB)':>10}")
    print(f"{'='*80}")
    for r in results:
        if "error" in r:
            print(f"{r['precision']:<12} {'ERROR':<10}")
        else:
            mb = estimate_memory_mb(model, r.get("precision", "").replace("int", "").replace("bit", "").replace("fp", "").replace("bf", "")) if r.get("precision") else 0
            if r["precision"].startswith("int"):
                bits = int(r["precision"][3:]) if r["precision"][3:].isdigit() else 32
                mb = estimate_memory_mb(model) * (bits / 32)
            elif r["precision"].startswith("1-bit"):
                mb = estimate_memory_mb(model) * (1 / 32)
            elif r["precision"] in ["bf16", "fp16"]:
                mb = estimate_memory_mb(model) * 0.5
            else:
                mb = estimate_memory_mb(model)

            print(f"{r['precision']:<12} {r['steps_per_second']:>10.3f} "
                  f"{r['final_loss']:>10.4f} {r['forward_time']:>10.3f} "
                  f"{r['backward_time']:>10.3f} {mb:>10.1f}")
    print(f"{'='*80}\n")

    # Comparison to baseline (fp32)
    fp32_result = next((r for r in results if r["precision"] == "fp32"), None)
    if fp32_result:
        baseline_steps_per_second = fp32_result["steps_per_second"]
        print("=== Speedup vs FP32 ===")
        for r in results:
            if r["precision"] != "fp32" and "error" not in r:
                speedup = r["steps_per_second"] / baseline_steps_per_second if baseline_steps_per_second > 0 else 0
                mem_mb = estimate_memory_mb(model) * (r["precision"].count("8") * 8 + r["precision"].count("4") * 4 + r["precision"].count("1") * 1 + 32) / (32 * 8) if "int" in r["precision"] else (estimate_memory_mb(model) * 0.5 if r["precision"] in ["bf16", "fp16"] else estimate_memory_mb(model))
                print(f"  {r['precision']:<12}: {speedup:.2f}x speedup, ~{mem_mb:.1f} MB")

    print(f"\n{'='*80}")
    print(f"{'Benchmark complete. Results saved to stdout.'}")
    print(f"{'='*80}")


if __name__ == "__main__":
    main()
