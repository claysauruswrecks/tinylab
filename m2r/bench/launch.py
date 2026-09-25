#!/usr/bin/env python3
"""M2R benchmark launcher — runs experiments from experiments.yaml serially.

Usage:
    python -m m2r.bench.launch                    # Run all experiments
    python -m m2r.bench.launch --name v0-bf16-cp # Run single experiment
    python -m m2r.bench.launch --dry-run          # Print commands only
    python -m m2r.bench.launch --steps 30         # Override step count
    python -m m2r.bench.launch --total-tokens 491520  # Override token count

All experiments run sequentially (L3 contention protocol).
Each experiment outputs to /tmp/<name>.log.

Override per-run via CLI flags:
    --steps N            : total training steps (overrides yaml)
    --total-tokens N     : total training tokens (overrides yaml, computed from steps * tokens_per_step if both set)
    --tokens-per-step N  : tokens per training step (default 16384)
    --lr LR              : learning rate override
    --warmup N           : warmup steps override
    --seed N             : random seed override
    --seq-len N          : sequence length override
    --seq-len-cap N      : sequence length cap override
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import yaml


YAML_PATH = Path(__file__).parent / "experiments.yaml"
LOG_DIR = Path("/tmp")
DEFAULT_TOTAL_TOKENS = 491520  # 30 steps × 16384 tokens/step


def load_experiments(path: Path) -> list[dict]:
    """Load experiments from YAML file."""
    data = yaml.safe_load(path.read_text())
    return data.get("experiments", [])


def build_command(exp: dict, steps: int | None = None, total_tokens: int | None = None,
                  tokens_per_step: int = 16384, lr: float | None = None,
                  warmup: int | None = None, seed: int | None = None,
                  seq_len: int | None = None, seq_len_cap: int | None = None) -> list[str]:
    """Build uv run command for an experiment."""
    cmd = [
        "uv", "run", "python", "-m", "m2r.train",
        f"--model={exp['model']}",
        f"--total-tokens={total_tokens or exp.get('total_tokens', DEFAULT_TOTAL_TOKENS)}",
        f"--tokens-per-step={tokens_per_step}",
        f"--seq-len={exp.get('seq_len', 4096)}",
        f"--tokenizer-type={exp.get('tokenizer_type', 'amx_bpe')}",
        "--wandb-offline",
        "--bf16",
    ]

    if exp.get("use_checkpointing"):
        cmd.append("--use-checkpointing")

    if exp.get("seq_len_cap"):
        cmd.append(f"--seq-len-cap={exp['seq_len_cap']}")

    if exp.get("data_source"):
        cmd.append(f"--data-source={exp['data_source']}")

    if exp.get("dataset_name"):
        cmd.append(f"--dataset-name={exp['dataset_name']}")

    if exp.get("dataset_config"):
        cmd.append(f"--dataset-config={exp['dataset_config']}")

    if exp.get("wandb_project"):
        cmd.append(f"--wandb-project={exp['wandb_project']}")

    if lr is not None:
        cmd.append(f"--lr={lr}")

    if warmup is not None:
        cmd.append(f"--warmup={warmup}")

    if seed is not None:
        cmd.append(f"--seed={seed}")

    if seq_len is not None:
        cmd.append(f"--seq-len={seq_len}")

    if seq_len_cap is not None:
        cmd.append(f"--seq-len-cap={seq_len_cap}")

    if exp.get("prelude_layers") is not None:
        cmd.append(f"--prelude-layers={exp['prelude_layers']}")
    if exp.get("core_blocks") is not None:
        cmd.append(f"--core-blocks={exp['core_blocks']}")
    if exp.get("loop_r") is not None:
        cmd.append(f"--loop-r={exp['loop_r']}")
    if exp.get("coda_layers") is not None:
        cmd.append(f"--coda-layers={exp['coda_layers']}")

    return cmd


def extract_metrics(log_path: Path) -> dict:
    """Parse final metrics from a training log file."""
    if not log_path.exists():
        return {}

    content = log_path.read_text()

    metrics = {}

    # Extract throughput: "XXXX tok/s"
    tok_matches = re.findall(r"(\d+(?:\.\d+)?) tok/s", content)
    if tok_matches:
        metrics["throughput_tok_s"] = float(tok_matches[-1])

    # Extract loss values: "Loss X.XXXX (Y.YYY norm)"
    loss_matches = re.findall(r"Loss ([\d.]+) \(([\d.]+) norm\)", content)
    if loss_matches:
        metrics["final_loss"] = float(loss_matches[-1][0])
        metrics["final_loss_norm"] = float(loss_matches[-1][1])

    # Extract loss drop: compare first and last loss
    if len(loss_matches) >= 2:
        initial_loss = float(loss_matches[0][0])
        final_loss = float(loss_matches[-1][0])
        metrics["loss_drop"] = initial_loss - final_loss
        metrics["loss_drop_norm"] = float(loss_matches[0][1]) - float(loss_matches[-1][1])

    # Extract grad norm
    grad_matches = re.findall(r"Gnorm ([\d.]+)", content)
    if grad_matches:
        metrics["grad_norm"] = float(grad_matches[-1])

    # Extract step count
    step_matches = re.findall(r"Step\s+(\d+)", content)
    if step_matches:
        metrics["total_steps"] = int(step_matches[-1])

    return metrics


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="M2R benchmark launcher")
    p.add_argument("--dry-run", action="store_true", help="Print commands without running")
    p.add_argument("--name", type=str, default=None, help="Run only this experiment name")
    p.add_argument("--steps", type=int, default=None, help="Total training steps (overrides yaml)")
    p.add_argument("--total-tokens", type=int, default=None, help="Total training tokens (overrides yaml)")
    p.add_argument("--tokens-per-step", type=int, default=None, help="Tokens per step (overrides yaml)")
    p.add_argument("--lr", type=float, default=None, help="Learning rate override")
    p.add_argument("--warmup", type=int, default=None, help="Warmup steps override")
    p.add_argument("--seed", type=int, default=None, help="Random seed override")
    p.add_argument("--seq-len", type=int, default=None, help="Sequence length override")
    p.add_argument("--seq-len-cap", type=int, default=None, help="Sequence length cap override")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    experiments = load_experiments(YAML_PATH)

    if not experiments:
        print(f"No experiments found in {YAML_PATH}")
        sys.exit(1)

    # Filter by name if requested
    if args.name:
        experiments = [e for e in experiments if e.get("name") == args.name]
        if not experiments:
            print(f"Experiment '{args.name}' not found in {YAML_PATH}")
            sys.exit(1)

    results = []
    wall_start = time.time()

    for exp in experiments:
        name = exp.get("name", "unnamed")
        print(f"\n{'='*70}")
        print(f"Running: {name}")
        print(f"Model: {exp.get('model', '?')}")
        print(f"{'='*70}")

        # Compute effective total_tokens
        total_tokens = args.total_tokens
        if total_tokens is None and args.steps is not None:
            tps = args.tokens_per_step or exp.get("tokens_per_step", 16384)
            total_tokens = args.steps * tps
        elif total_tokens is None:
            # Use default for benchmarks (30 steps × 16384)
            total_tokens = exp.get("total_tokens", DEFAULT_TOTAL_TOKENS)

        tokens_per_step = args.tokens_per_step or exp.get("tokens_per_step", 16384)

        cmd = build_command(
            exp,
            steps=args.steps,
            total_tokens=total_tokens,
            tokens_per_step=tokens_per_step,
            lr=args.lr,
            warmup=args.warmup,
            seed=args.seed,
            seq_len=args.seq_len,
            seq_len_cap=args.seq_len_cap,
        )

        if args.dry_run:
            print(f"COMMAND: {' '.join(cmd)}")
            results.append({"name": name, "status": "dry-run", "cmd": cmd})
            continue

        # Run experiment
        log_path = LOG_DIR / f"{name}.log"
        start = time.time()

        try:
            with open(log_path, "w") as logf:
                proc = subprocess.run(
                    cmd,
                    stdout=logf,
                    stderr=subprocess.STDOUT,
                    timeout=3600 * 4,  # 4 hour timeout per experiment
                    cwd=str(Path(__file__).parents[1]),
                )
            elapsed = time.time() - start
            status = "success" if proc.returncode == 0 else f"failed (exit {proc.returncode})"
        except subprocess.TimeoutExpired:
            elapsed = time.time() - start
            status = "timeout"
            proc = None

        # Extract metrics from log
        metrics = extract_metrics(log_path)
        metrics["elapsed_s"] = elapsed
        metrics["status"] = status

        if metrics:
            print(f"  Status: {status}")
            print(f"  Time: {elapsed:.0f}s")
            if "throughput_tok_s" in metrics:
                print(f"  Throughput: {metrics['throughput_tok_s']:.0f} tok/s")
            if "loss_drop_norm" in metrics:
                print(f"  Δ loss (norm): {metrics['loss_drop_norm']:.4f}")
            if "loss_drop" in metrics:
                print(f"  Δ loss (raw): {metrics['loss_drop']:.4f}")

        results.append({
            "name": name,
            "status": status,
            "elapsed_s": elapsed,
            "throughput_tok_s": metrics.get("throughput_tok_s"),
            "loss_drop_norm": metrics.get("loss_drop_norm"),
            "loss_drop": metrics.get("loss_drop"),
            "final_loss": metrics.get("final_loss"),
        })

    # Summary
    wall_elapsed = time.time() - wall_start
    print(f"\n{'='*70}")
    print(f"SUMMARY — {len(results)} experiments in {wall_elapsed:.0f}s total")
    print(f"{'='*70}")
    print(f"{'Name':<30s} {'Status':<12s} {'Time(s)':>8s} {'Toks/s':>8s} {'Δ Norm':>8s} {'Δ Loss':>8s}")
    print(f"{'-'*70}")
    for r in results:
        name = r["name"]
        status = r["status"]
        elapsed = r.get("elapsed_s", 0)
        tps = r.get("throughput_tok_s") or 0
        dl_norm = r.get("loss_drop_norm") or 0
        dl_raw = r.get("loss_drop") or 0
        print(f"{name:<30s} {status:<12s} {elapsed:>8.0f} {tps:>8.0f} {dl_norm:>8.4f} {dl_raw:>8.4f}")

    # Write results to CSV
    csv_path = LOG_DIR / "benchmark_results.csv"
    csv_path.write_text(
        "name,status,elapsed_s,throughput_tok_s,loss_drop_norm,loss_drop,final_loss\n"
        + "\n".join(
            f"{r['name']},{r['status']},{r['elapsed_s']:.1f},"
            f"{r.get('throughput_tok_s', '')},{r.get('loss_drop_norm', '')},"
            f"{r.get('loss_drop', '')},{r.get('final_loss', '')}"
            for r in results
        )
    )
    print(f"\nResults saved to {csv_path}")


if __name__ == "__main__":
    main()
