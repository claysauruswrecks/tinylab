"""Benchmark 131k context training with hang detection.

Run:
    python -m tinylab.bench.suites.bench_131k_context --steps 10

Derived from scripts/train_131k.py — profiles 131k context training
with per-model comparison (v2, v0-allswa-4l) and hang detection.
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


def bench_131k(model, mask, dataset, steps: int, hang_timeout: int = 300) -> dict:
    """Run training at 131k context with hang detection.

    Args:
        model: Model to benchmark.
        mask: SWA mask tensor.
        dataset: TokenizedDataset.
        steps: Number of training steps.
        hang_timeout: Seconds without log output before kill (default 300).

    Returns:
        dict with timing, loss, and status info.
    """
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4)
    dl = create_dataloader(dataset)
    model_vocab_size = model.c.vocab_size

    t_start = time.perf_counter()
    step_count = 0
    losses = []
    last_output_time = t_start

    for batch in dl:
        if step_count >= steps:
            break

        # Check for hang
        if time.perf_counter() - last_output_time > hang_timeout:
            print(f"  ⚠️  HANG DETECTED at step {step_count}")
            return {"status": "hung", "step": step_count, "elapsed": time.perf_counter() - t_start}

        inp = torch.clamp(batch["input_ids"], 0, model_vocab_size - 1)
        lbl = torch.clamp(batch["labels"], 0, model_vocab_size - 1)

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
        last_output_time = time.perf_counter()

        if step_count % 10 == 0:
            print(f"  step {step_count:3d}  loss={loss.item():.4f}")

    elapsed = time.perf_counter() - t_start
    return {
        "status": "ok",
        "steps": step_count,
        "avg_loss": sum(losses) / len(losses) if losses else float("nan"),
        "final_loss": losses[-1] if losses else float("nan"),
        "elapsed": elapsed,
        "steps_per_second": step_count / elapsed if elapsed > 0 else 0,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=30, help="Steps per model")
    parser.add_argument("--seq-len", type=int, default=131072, help="Sequence length (default: 131k)")
    parser.add_argument("--d-model", type=int, default=512, help="Model hidden dim")
    parser.add_argument("--n-layers", type=int, default=6, help="Number of layers")
    parser.add_argument("--yarn", action="store_true", help="Enable YaRN context extension")
    parser.add_argument("--yarn-factor", type=float, default=8.0, help="YaRN extrapolation factor")
    parser.add_argument("--output-dir", default="bench", help="Output directory")
    args = parser.parse_args()

    seq_len = args.seq_len

    # Build dataset
    print("Building dataset...")
    ds = TokenizedDataset(
        seq_length=seq_len,
        vocab_size=16384,
        tokenizer_type="amx_bpe",
        data_source="mathcamps",
        dataset_name="mathcamps/mathcamps",
        dataset_config="math",
    )

    # Model v2: lin/swa/swa/lin/swa/lin
    print("Building v2 model...")
    cfg_v2 = ModelConfig(
        d_model=args.d_model,
        n_layers=args.n_layers,
        d_ff=1024,
        layer_types=("lin", "swa", "swa", "lin", "swa", "lin"),
        q_heads=2,
        kv_heads=1,
        vocab_size=16384,
        readout="tied",
        act="relu2",
        window=seq_len,
    )
    if args.yarn:
        cfg_v2.yarn_factor = args.yarn_factor
        cfg_v2.yarn_mode = "ntk"
    mask_v2 = swa_mask(cfg_v2, dtype=torch.float32)
    model_v2 = Model(cfg_v2)
    v2_params = sum(p.numel() for p in model_v2.parameters())
    print(f"  v2 params: {v2_params:,}" + ("  [YaRN]" if args.yarn else ""))

    # Model v0-allswa-4l: all SWA
    print("Building v0-allswa-4l model...")
    cfg_allswa = ModelConfig(
        d_model=args.d_model,
        n_layers=args.n_layers,
        d_ff=1024,
        layer_types=("swa",) * args.n_layers,
        q_heads=2,
        kv_heads=1,
        vocab_size=16384,
        readout="tied",
        act="relu2",
        window=seq_len,
    )
    mask_allswa = swa_mask(cfg_allswa, dtype=torch.float32)
    model_allswa = Model(cfg_allswa)
    allswa_params = sum(p.numel() for p in model_allswa.parameters())
    print(f"  v0-allswa-4l params: {allswa_params:,}")

    # Benchmark v2
    print(f"\n=== Benchmarking v2 ({args.steps} steps) ===")
    r_v2 = bench_131k(model_v2, mask_v2, ds, args.steps)
    if r_v2["status"] == "ok":
        print(f"  v2  loss={r_v2['final_loss']:.4f}  {r_v2['steps_per_second']:.3f} steps/s  {r_v2['elapsed']:.1f}s")
    else:
        print(f"  v2  HUNG at step {r_v2['step']}")

    # Benchmark v0-allswa-4l
    print(f"\n=== Benchmarking v0-allswa-4l ({args.steps} steps) ===")
    r_allswa = bench_131k(model_allswa, mask_allswa, ds, args.steps)
    if r_allswa["status"] == "ok":
        print(f"  v0-allswa-4l  loss={r_allswa['final_loss']:.4f}  {r_allswa['steps_per_second']:.3f} steps/s  {r_allswa['elapsed']:.1f}s")
    else:
        print(f"  v0-allswa-4l  HUNG at step {r_allswa['step']}")

    # Write CSV
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    csv_path = out / "bench_131k_context_results.csv"
    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["variant", "params", "yarn", "yarn_factor", "steps_per_second", "final_loss", "elapsed", "status"])
        yarn_label = "on" if args.yarn else "off"
        if r_v2["status"] == "ok":
            writer.writerow(["v2", v2_params, yarn_label, args.yarn_factor, f"{r_v2['steps_per_second']:.3f}", f"{r_v2['final_loss']:.4f}", f"{r_v2['elapsed']:.1f}", "ok"])
        else:
            writer.writerow(["v2", v2_params, yarn_label, args.yarn_factor, "", "", "", "hung"])
        if r_allswa["status"] == "ok":
            writer.writerow(["v0-allswa-4l", allswa_params, yarn_label, args.yarn_factor, f"{r_allswa['steps_per_second']:.3f}", f"{r_allswa['final_loss']:.4f}", f"{r_allswa['elapsed']:.1f}", "ok"])
        else:
            writer.writerow(["v0-allswa-4l", allswa_params, yarn_label, args.yarn_factor, "", "", "", "hung"])
    print(f"\nResults written to {csv_path}")


if __name__ == "__main__":
    main()
