"""Benchmark mask shape alignment for SWA models.

Run:
    python -m tinylab.bench.suites.bench_mask_alignment --steps 30

Derived from scripts/_profile_mask.py.
Verifies SWA mask shapes align with sequence lengths during training.
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path

import torch
import torch.nn as nn

from ...config import ModelConfig
from ...data.dataset import TokenizedDataset, create_dataloader
from ...model.core import Model
from ...model.swa import swa_mask


def bench_mask_alignment(model, mask, dataset, steps: int) -> dict:
    """Run training with mask shape checks at each step.

    Returns:
        dict with alignment stats.
    """
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
    dl = create_dataloader(dataset)
    model_vocab_size = model.c.vocab_size

    t_start = time.perf_counter()
    step_count = 0
    losses = []
    shape_warnings = 0
    mask_shape = mask.shape if mask is not None else None

    for batch in dl:
        if step_count >= steps:
            break

        inp = torch.clamp(batch["input_ids"], 0, model_vocab_size - 1)
        lbl = torch.clamp(batch["labels"], 0, model_vocab_size - 1)

        # Check mask alignment
        if mask is not None and mask.shape[1] != inp.shape[1]:
            shape_warnings += 1
            if step_count < 5:
                print(f"  ⚠️  Step {step_count}: mask shape {mask.shape}, input shape {inp.shape}")

        # Forward + backward
        optimizer.zero_grad()
        hidden = model.body(inp, mask)
        logits = model.tied_logits(hidden)
        loss = nn.functional.cross_entropy(
            logits.view(-1, logits.shape[-1]),
            lbl.view(-1),
            ignore_index=0,
        )
        loss.backward()
        nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        losses.append(loss.item())
        step_count += 1

        if step_count % 10 == 0:
            print(f"  step {step_count:3d}  loss={loss.item():.4f}")

    elapsed = time.perf_counter() - t_start
    return {
        "steps": step_count,
        "avg_loss": sum(losses) / len(losses) if losses else float("nan"),
        "final_loss": losses[-1] if losses else float("nan"),
        "elapsed": elapsed,
        "shape_warnings": shape_warnings,
        "mask_shape": f"{mask_shape}",
        "steps_per_second": step_count / elapsed if elapsed > 0 else 0,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=30, help="Steps to benchmark")
    parser.add_argument("--seq-len", type=int, default=4096, help="Sequence length")
    parser.add_argument("--d-model", type=int, default=256, help="Model hidden dim")
    parser.add_argument("--n-layers", type=int, default=6, help="Number of layers")
    parser.add_argument("--output-dir", default="bench", help="Output directory")
    args = parser.parse_args()

    # Build dataset
    print("Building dataset...")
    ds = TokenizedDataset(
        seq_length=args.seq_len,
        vocab_size=16384,
        tokenizer_type="amx_bpe",
        data_source="mathcamps",
        dataset_name="mathcamps/mathcamps",
        dataset_config="math",
    )

    # Build model
    print("Building model...")
    cfg = ModelConfig(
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
    mask = swa_mask(cfg, dtype=torch.float32)
    model = Model(cfg)

    # Benchmark
    print(f"\n=== Mask Alignment Benchmark ({args.steps} steps) ===")
    result = bench_mask_alignment(model, mask, ds, args.steps)

    print(f"\n{'=' * 60}")
    print(f"  Mask shape:      {result['mask_shape']}")
    print(f"  Shape warnings:  {result['shape_warnings']}")
    print(f"  Steps/s:         {result['steps_per_second']:.3f}")
    print(f"  Avg loss:        {result['avg_loss']:.4f}")
    print(f"{'=' * 60}")

    # Write CSV
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_mask_alignment_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["variant", "mask_shape", "shape_warnings", "steps_per_second", "final_loss"])
        writer.writerow([
            f"d{args.d_model}l{args.n_layers}", result["mask_shape"],
            result["shape_warnings"], f"{result['steps_per_second']:.3f}",
            f"{result['final_loss']:.4f}",
        ])
    print(f"\nResults written to {csv_path}")


if __name__ == "__main__":
    main()
