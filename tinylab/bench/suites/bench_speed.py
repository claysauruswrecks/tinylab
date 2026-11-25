"""Quick forward/backward speed comparison for v0 vs v1.

Run:
    python -m tinylab.bench.suites.bench_speed --steps 50
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import torch
import torch.nn as nn

from dataclasses import dataclass

from ...config import ModelConfig
from ...data.dataset import TokenizedDataset, create_dataloader
from ...model.core import Model
from ...model.swa import swa_mask
from ...model.v1.config import V1Config
from ...model.v1.core import V1Model


@dataclass
class BenchSpeedResult:
    """Return value from bench() — timing and loss stats."""

    avg_loss: float
    final_loss: float
    elapsed: float
    steps: int
    steps_per_second: float


def build_v0(cfg: ModelConfig):
    mask = swa_mask(cfg, dtype=torch.float32)
    model = Model(cfg)
    return model, mask


def build_v1(cfg: V1Config):
    model = V1Model(cfg)
    return model, None  # V1 computes mask internally


def bench(model, mask, dataset, steps: int, compile_model: bool = False,
          optimizer_name: str = "adamw") -> BenchSpeedResult:
    """Run `steps` training iterations and return timing stats."""
    model.train()
    if compile_model:
        model = torch.compile(model, mode="reduce-overhead")
    from ...train.optimizers import get_optimizer, MuonWithAuxAdam
    if optimizer_name == "muon":
        # Muon requires 2D params only. Check if model has 1D params.
        muon_params = [p for p in model.parameters() if p.ndim >= 2]
        other_params = [p for p in model.parameters() if p.ndim < 2]
        if other_params:
            # Fall back to MuonWithAuxAdam with AdamW for 1D params
            print(f"  [muon] Model has 1D params, using MuonWithAuxAdam instead")
            optimizer = MuonWithAuxAdam([
                dict(params=muon_params, lr=0.02, weight_decay=0.1, momentum=0.95,
                     ns_steps=5, ns_coefficients=(3.4445, -4.775, 2.0315)),
                dict(params=other_params, lr=1e-4, weight_decay=0.01, betas=(0.9, 0.95)),
            ])
        else:
            optimizer = get_optimizer(optimizer_name, model.parameters(), lr=1e-4)
    elif optimizer_name == "muon_with_aux_adam":
        # MuonWithAuxAdam requires split param groups (2D+ vs 1D)
        muon_params = [p for p in model.parameters() if p.ndim >= 2]
        other_params = [p for p in model.parameters() if p.ndim < 2]
        if not muon_params or not other_params:
            raise ValueError(
                "MuonWithAuxAdam requires both 2D+ and 1D parameters. "
                "Use 'muon' for models with only 2D parameters."
            )
        optimizer = MuonWithAuxAdam([
            dict(params=muon_params, lr=0.02, weight_decay=0.1, momentum=0.95,
                 ns_steps=5, ns_coefficients=(3.4445, -4.775, 2.0315)),
            dict(params=other_params, lr=1e-4, weight_decay=0.01, betas=(0.9, 0.95)),
        ])
    else:
        optimizer = get_optimizer(optimizer_name, model.parameters(), lr=1e-4)
    dl = create_dataloader(dataset)
    model_vocab_size = model.c.vocab_size

    # Warmup
    for _ in range(3):
        batch = next(iter(dl))
        inp = torch.clamp(batch["input_ids"], 0, model_vocab_size - 1)
        _ = model.body(inp, mask)
        _ = model.tied_logits(model.body(inp, mask))

    # Benchmark
    t_start = time.perf_counter()
    step_count = 0
    losses = []

    for batch in dl:
        if step_count >= steps:
            break
        inp = torch.clamp(batch["input_ids"], 0, model_vocab_size - 1)
        lbl = torch.clamp(batch["labels"], 0, model_vocab_size - 1)

        # Forward
        t_fwd = time.perf_counter()
        hidden = model.body(inp, mask)
        logits = model.tied_logits(hidden)
        loss = nn.functional.cross_entropy(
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

        losses.append(loss.item())
        step_count += 1

        if step_count % 10 == 0:
            print(
                f"  step {step_count:3d}  loss={loss.item():.4f}  "
                f"fwd={t_fwd_end - t_fwd:6.3f}s  bwd={t_bwd_end - t_bwd:6.3f}s"
            )

    elapsed = time.perf_counter() - t_start
    return BenchSpeedResult(
        avg_loss=sum(losses) / len(losses),
        final_loss=losses[-1] if losses else float("nan"),
        elapsed=elapsed,
        steps=step_count,
        steps_per_second=step_count / elapsed,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=30, help="Steps per variant")
    parser.add_argument("--source", default="mathcamps", help="Data source")
    parser.add_argument("--seq-len", type=int, default=16384, help="Sequence length")
    parser.add_argument("--d-model", type=int, default=256, help="Model hidden dim")
    parser.add_argument("--n-layers", type=int, default=6, help="Number of layers")
    parser.add_argument("--compile", action="store_true", help="Enable torch.compile")
    parser.add_argument("--output-dir", default="bench", help="Output directory")
    parser.add_argument("--optimizers", nargs="+", default=["adamw", "lion", "muon", "muon_with_aux_adam"],
                        help="Optimizers to benchmark (default: adamw lion muon muon_with_aux_adam)")
    args = parser.parse_args()

    seq_len = args.seq_len

    # Build datasets — V0 uses AMX vendor tokenizer, V1 uses Unicode
    print("Building datasets...")
    ds_v0 = TokenizedDataset(
        seq_length=seq_len,
        vocab_size=16384,
        tokenizer_type="amx_bpe",
        data_source=args.source,
        dataset_name="mathcamps/mathcamps",
        dataset_config="math",
    )
    ds_v1 = TokenizedDataset(
        seq_length=seq_len,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source=args.source,
        dataset_name="mathcamps/mathcamps",
        dataset_config="math",
    )

    # V0: deployed AMX specs (lin/swa/swa/lin/swa/lin, tied readout)
    base_cfg = ModelConfig(
        d_model=args.d_model,
        n_layers=args.n_layers,
        d_ff=640,
        layer_types=("lin", "swa", "swa", "lin", "swa", "lin"),
        q_heads=2,
        kv_heads=1,
        vocab_size=16384,
        readout="tied",
        act="relu2",
    )

    # Build V0
    print("Building V0...")
    v0, mask_v0 = build_v0(base_cfg)
    v0_params = sum(p.numel() for p in v0.parameters())
    print(f"  V0 params: {v0_params:,}")

    # V1: banded_swa + vectorized_lin, same dim specs
    v1_cfg = V1Config(
        d_model=args.d_model,
        n_layers=args.n_layers,
        d_ff=640,
        layer_types=(
            "vectorized_lin",
            "banded_swa",
            "banded_swa",
            "vectorized_lin",
            "banded_swa",
            "vectorized_lin",
        ),
        q_heads=2,
        kv_heads=1,
        vocab_size=16384,
        readout="tied",
        act="relu2",
    )
    v1, mask_v1 = build_v1(v1_cfg)
    v1_params = sum(p.numel() for p in v1.parameters())
    print(f"  V1 params: {v1_params:,}")

    compile_label = " (compiled)" if args.compile else ""

    # Collect results: {variant: {optim: result}}
    results = {"V0": {}, "V1": {}}

    for opt_name in args.optimizers:
        print(f"\n=== Benchmarking V0{compile_label} with {opt_name} ({args.steps} steps) ===")
        r0 = bench(v0, mask_v0, ds_v0, args.steps, compile_model=args.compile,
                   optimizer_name=opt_name)
        print(
            f"  V0/{opt_name}  avg_loss={r0.avg_loss:.4f}  "
            f"final={r0.final_loss:.4f}  "
            f"{r0.steps_per_second:.3f} steps/s  "
            f"{r0.elapsed:.1f}s"
        )
        results["V0"][opt_name] = r0

        print(f"\n=== Benchmarking V1{compile_label} with {opt_name} ({args.steps} steps) ===")
        r1 = bench(v1, mask_v1, ds_v1, args.steps, compile_model=args.compile,
                   optimizer_name=opt_name)
        print(
            f"  V1/{opt_name}  avg_loss={r1.avg_loss:.4f}  "
            f"final={r1.final_loss:.4f}  "
            f"{r1.steps_per_second:.3f} steps/s  "
            f"{r1.elapsed:.1f}s"
        )
        results["V1"][opt_name] = r1

    # Print comparison table
    print(f"\n{'=' * 80}")
    print(f"{'Variant':<10} {'Optimizer':<12} {'Params':>10} {'Steps/s':>10} {'Loss':>10} {'Total(s)':>10}")
    print(f"{'=' * 80}")
    for variant in ["V0", "V1"]:
        for opt_name in args.optimizers:
            r = results[variant][opt_name]
            params = v0_params if variant == "V0" else v1_params
            print(f"{variant:<10} {opt_name:<12} {params:>10,} {r.steps_per_second:>10.3f} {r.final_loss:>10.4f} {r.elapsed:>10.1f}")
    print(f"{'=' * 80}")

    # Write CSV to output_dir
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_speed_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["variant", "optimizer", "params", "steps_per_second", "final_loss", "elapsed"])
        for variant in ["V0", "V1"]:
            params = v0_params if variant == "V0" else v1_params
            for opt_name in args.optimizers:
                r = results[variant][opt_name]
                writer.writerow([variant, opt_name, params, f"{r.steps_per_second:.3f}",
                                 f"{r.final_loss:.4f}", f"{r.elapsed:.1f}"])
    print(f"Results written to {csv_path}")


if __name__ == "__main__":
    main()
