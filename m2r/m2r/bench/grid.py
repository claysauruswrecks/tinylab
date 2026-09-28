#!/usr/bin/env python3
"""Unified grid benchmark runner.

Runs all benchmark suites in sequence:
  1. Grid bench (v0 vs v1, seq_len x batch_size grid)
  2. Certification bench (tokenizer-agnostic training)
  3. BPE vulnerability analysis (if BPE tokenizer available)

All results logged to CSV and W&B.

Usage:
    python -m m2r.bench.grid --dry-run
    python -m m2r.bench.grid --wandb-project m2r-bench
    python -m m2r.bench.grid --cert-total-tokens 1000 --dry-run
"""

from __future__ import annotations

import argparse
import csv
import os
import sys
import time
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# .env loading
# ---------------------------------------------------------------------------

_ENV_PATH = Path(__file__).parents[3] / ".env"


def _load_env(path: Path) -> dict[str, str]:
    """Parse a simple KEY=VALUE .env file."""
    env: dict[str, str] = {}
    if not path.exists():
        return env
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        env[k.strip()] = v.strip()
    return env


_loaded_env = _load_env(_ENV_PATH)
for k, v in _loaded_env.items():
    if k not in os.environ:
        os.environ[k] = v

sys.path.insert(0, str(Path(__file__).parent.parent))


def run_all(
    dry_run: bool = True,
    wandb_project: str | None = None,
    cert_total_tokens: int = 64,
    cert_d_model: int = 32,
    cert_n_layers: int = 1,
    cert_seq_len: int = 64,
    cert_vocab_size: int = 256,
    grid_seq_lens: list[int] | None = None,
    grid_batch_sizes: list[int] | None = None,
) -> dict[str, Any]:
    """Run all benchmark suites and return aggregated results."""
    results: dict[str, Any] = {}
    csv_rows: list[dict[str, Any]] = []
    wall_start = time.perf_counter()

    # --- W&B init (shared across all suites) ---
    run = None
    if not dry_run and wandb_project:
        key = _loaded_env.get("WANDB_API_KEY", os.environ.get("WANDB_API_KEY", ""))
        if key:
            try:
                import wandb
                wandb.login(key=key, anonymous="allow")
                run = wandb.init(
                    project=wandb_project,
                    name="grid-unified",
                    config={
                        "dry_run": dry_run,
                        "cert_total_tokens": cert_total_tokens,
                        "grid_seq_lens": grid_seq_lens,
                        "grid_batch_sizes": grid_batch_sizes,
                    },
                )
            except Exception as e:
                print(f"W&B init failed: {e}")
                run = None

    # =========================================================================
    # Suite 1: Grid benchmark (v0 vs v1)
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 1: Grid Benchmark (v0 vs v1)")
    print("=" * 70)
    suite1_start = time.perf_counter()

    try:
        from m2r.bench.grid_bench import run_grid_bench

        grid_results = run_grid_bench(
            seq_lens=grid_seq_lens,
            batch_sizes=grid_batch_sizes,
            dry_run=dry_run,
            wandb_project=wandb_project if dry_run is False else None,
        )
        results["grid"] = grid_results
        csv_rows.extend(grid_results)
        suite1_time = time.perf_counter() - suite1_start
        print(f"\nSuite 1 complete: {len(grid_results)} rows, {suite1_time:.1f}s")
    except Exception as e:
        print(f"\nSuite 1 failed: {e}")
        results["grid"] = {"error": str(e)}
        suite1_time = 0.0

    # =========================================================================
    # Suite 2: Certification benchmark (tokenizer-agnostic)
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 2: Certification Benchmark (tokenizer types)")
    print("=" * 70)
    suite2_start = time.perf_counter()

    try:
        from m2r.bench.certification_bench import run_certification_benchmark

        cert_results = run_certification_benchmark(
            data_file="",
            tokenizer_types=["unicode", "byte_only", "closed_vocab"],
            total_tokens=cert_total_tokens,
            d_model=cert_d_model,
            n_layers=cert_n_layers,
            seq_len=cert_seq_len,
            vocab_size=cert_vocab_size,
            wandb_project=wandb_project if dry_run is False else None,
            csv_path=None,
        )
        results["certification"] = cert_results

        # Flatten cert results for CSV
        for tok_type, res in cert_results.items():
            row = {"benchmark": "certification", "tokenizer": tok_type}
            row.update(res)
            csv_rows.append(row)

        suite2_time = time.perf_counter() - suite2_start
        print(f"\nSuite 2 complete: {len(cert_results)} tokenizers, {suite2_time:.1f}s")
    except Exception as e:
        print(f"\nSuite 2 failed: {e}")
        results["certification"] = {"error": str(e)}
        suite2_time = 0.0

    # =========================================================================
    # Suite 3: BPE vulnerability analysis (if available)
    # =========================================================================
    print("\n" + "=" * 70)
    print("SUITE 3: BPE Vulnerability Analysis")
    print("=" * 70)
    suite3_start = time.perf_counter()

    try:
        from transformers import AutoTokenizer
        from m2r.data.bpe_vulnerability import BpeVulnerabilityAnalyzer

        # Build a BPE tokenizer for analysis — use the same model as the
        # deployed AMX model so results are representative.
        try:
            bpe_tokenizer = AutoTokenizer.from_pretrained(
                "gdiamos/amx-reasoning-v1-instruct",
                trust_remote_code=True,
            )
        except Exception:
            print("BPE model not found; using placeholder tokenizer")
            bpe_tokenizer = None
        analyzer = BpeVulnerabilityAnalyzer(
            tokenizer=bpe_tokenizer,
            vocab_size=256,
        )

        sample_texts = [
            "the quick brown fox jumps over the lazy dog",
            "hello world this is a test of bpe vulnerability",
            "mathematics is the language of the universe",
            "the model learns patterns from the training corpus",
        ]
        domain_texts = {
            "general": sample_texts,
            "technical": [
                "the forward pass computes logits via body and tied_weights",
                "gradient descent updates parameters via backward pass",
                "attention mask enforces causal structure in transformer",
                "embedding layer maps token ids to dense vectors",
            ],
        }

        bpe_report = analyzer.analyze(
            corpus=sample_texts,
            domains=domain_texts,
        )
        results["bpe"] = bpe_report

        # Flatten BPE results for CSV
        csv_rows.append({
            "benchmark": "bpe_vulnerability",
            "tokenizer": "amx_bpe",
            "token_inflation": bpe_report.get("token_inflation"),
            "boundary_split_rate": bpe_report.get("boundary_vulnerability", {}).get("boundary_split_rate"),
            "avg_boundary_position": bpe_report.get("boundary_vulnerability", {}).get("average_boundary_position"),
            "vocab_collision_rate": bpe_report.get("vocabulary_collision"),
        })

        # W&B log
        if run:
            run.log({
                "bpe/token_inflation": bpe_report.get("token_inflation"),
                "bpe/boundary_split_rate": bpe_report.get("boundary_vulnerability", {}).get("boundary_split_rate"),
                "bpe/vocab_collision_rate": bpe_report.get("vocabulary_collision"),
            })

        suite3_time = time.perf_counter() - suite3_start
        print(f"\nSuite 3 complete: {bpe_report}")
    except Exception as e:
        print(f"\nSuite 3 skipped: {e}")
        results["bpe"] = {"error": str(e)}
        suite3_time = 0.0

    # =========================================================================
    # Finalize
    # =========================================================================
    wall_time = time.perf_counter() - wall_start

    # Close W&B
    if run:
        run.log({"wall_time_s": wall_time})
        run.finish()

    # Write unified CSV — collect ALL keys first so every row has a column
    csv_path = Path(__file__).parent / "grid_bench_results.csv"
    if csv_rows:
        all_keys: list[str] = []
        seen: set[str] = set()
        for row in csv_rows:
            for k in row:
                if k not in seen:
                    all_keys.append(k)
                    seen.add(k)
        with open(csv_path, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=all_keys, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(csv_rows)
        print(f"\nUnified results written to {csv_path}")

    # Print summary
    print("\n" + "=" * 70)
    print("ALL SUITES COMPLETE")
    print("=" * 70)
    print(f"Suite 1 (Grid):        {suite1_time:.1f}s  | {len(results.get('grid', []))} rows")
    print(f"Suite 2 (Certification): {suite2_time:.1f}s  | {len(results.get('certification', {}))} tokenizers")
    print(f"Suite 3 (BPE):         {suite3_time:.1f}s  | status={'ok' if 'error' not in results.get('bpe', {}) else 'error'}")
    print(f"Wall time:             {wall_time:.1f}s")

    results["wall_time_s"] = wall_time
    results["suite_times"] = {
        "grid": suite1_time,
        "certification": suite2_time,
        "bpe": suite3_time,
    }
    results["csv_path"] = str(csv_path)

    return results


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Unified grid benchmark runner")
    p.add_argument("--dry-run", action="store_true", help="Run without W&B")
    p.add_argument("--wandb-project", type=str, default=None, help="W&B project name")
    p.add_argument("--wandb-entity", type=str, default=None, help="W&B entity")
    p.add_argument("--cert-total-tokens", type=int, default=64, help="Certification total tokens")
    p.add_argument("--cert-d-model", type=int, default=32, help="Certification model dimension")
    p.add_argument("--cert-n-layers", type=int, default=1, help="Certification number of layers")
    p.add_argument("--cert-seq-len", type=int, default=64, help="Certification sequence length")
    p.add_argument("--cert-vocab-size", type=int, default=256, help="Certification vocab size")
    p.add_argument("--grid-seq-lens", type=int, nargs="+", default=None, help="Grid sequence lengths")
    p.add_argument("--grid-batch-sizes", type=int, nargs="+", default=None, help="Grid batch sizes")
    return p.parse_args()


if __name__ == "__main__":
    args = parse_args()
    results = run_all(
        dry_run=args.dry_run,
        wandb_project=args.wandb_project,
        cert_total_tokens=args.cert_total_tokens,
        cert_d_model=args.cert_d_model,
        cert_n_layers=args.cert_n_layers,
        cert_seq_len=args.cert_seq_len,
        cert_vocab_size=args.cert_vocab_size,
        grid_seq_lens=args.grid_seq_lens,
        grid_batch_sizes=args.grid_batch_sizes,
    )
    sys.exit(0)
