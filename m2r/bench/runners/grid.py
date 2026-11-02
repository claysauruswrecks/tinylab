#!/usr/bin/env python3
"""Unified grid benchmark runner.

Runs all benchmark suites in sequence:
  1. Grid bench (v0 vs v1, seq_len x batch_size grid)
  2. Certification bench (tokenizer-agnostic training)
  3. BPE vulnerability analysis (if BPE tokenizer available)
  4. Model Architecture Comparison
  5. Training Methods (TPT, STaR, Quiet-STaR, GRPO, CriticFree)
  6. Optimization Features
  7. Loss Functions
  8. Elicitation Playbook
  9. MoE / Expert Routing
  10. LoopBlock / Deep Recursion
  11. V2 + Hybrid Models
  12. Precision Scan (fp32/bf16/fp16)
  13. Speed Benchmark
  14. Component Benchmarks
  15. Data Pipeline
  16. 4-Axis Component Benchmarks
  17. Composed Models
  18. Training Grid (20m-Token Sweep)

All results logged to CSV and W&B.

Usage:
    python -m m2r.bench.runners.grid --dry-run
    python -m m2r.bench.runners.grid --wandb-project m2r-bench
    python -m m2r.bench.runners.grid --cert-total-tokens 1000 --dry-run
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

from ..utils.env import load_env as _load_env

_ENV_PATH = Path(__file__).parents[3] / ".env"

_loaded_env = _load_env(_ENV_PATH)
for k, v in _loaded_env.items():
    if k not in os.environ:
        os.environ[k] = v

# ---------------------------------------------------------------------------
# Suite metadata for reporting
# ---------------------------------------------------------------------------

from ...catalog import ANALYSIS_TOKENIZERS, runner_suites

# Built from m2r.catalog.SUITES. Do not add a suite here.
_SUITE_META = [(spec.key, spec.label, spec.module) for spec in runner_suites()]


def _suite_label(suite_key: str) -> str:
    """Return the human-readable label for a suite key."""
    for _, label, _ in _SUITE_META:
        if label.lower().startswith(suite_key):
            return label
    return f"Suite ? ({suite_key}):"


def _suite_short_name(suite_key: str) -> str:
    """Return the short module name for a suite key."""
    for _, _, mod in _SUITE_META:
        if mod.startswith(suite_key) or suite_key.startswith(mod):
            return mod
    return suite_key


def _format_results(suite_key: str, results: Any, suite_time: float) -> dict:
    """Format results for CSV rows and summary reporting.

    Returns a dict with 'csv_rows' and 'summary' keys.
    """
    csv_rows: list[dict[str, Any]] = []
    summary: dict[str, Any] = {}

    if suite_key == "grid":
        if isinstance(results, list):
            csv_rows.extend(results)
            summary = {"rows": len(results)}
        elif isinstance(results, dict) and "error" in results:
            summary = {"error": results["error"]}

    elif suite_key == "certification":
        if isinstance(results, dict):
            for tok_type, res in results.items():
                row = {"benchmark": "certification", "tokenizer": tok_type}
                row.update(res)
                csv_rows.append(row)
            summary = {"tokenizers": len(results)}
        elif isinstance(results, dict) and "error" in results:
            summary = {"error": results["error"]}

    elif suite_key == "bpe":
        if isinstance(results, dict) and "error" not in results:
            csv_rows.append(
                {
                    "benchmark": "bpe_vulnerability",
                    "tokenizer": "amx_bpe",
                    "token_inflation": results.get("token_inflation"),
                    "boundary_split_rate": results.get("boundary_vulnerability", {}).get("boundary_split_rate"),
                    "avg_boundary_position": results.get("boundary_vulnerability", {}).get("average_boundary_position"),
                    "vocab_collision_rate": results.get("vocabulary_collision"),
                }
            )
            summary = {"status": "ok"}
        elif isinstance(results, dict) and "error" in results:
            summary = {"error": results["error"]}

    elif suite_key == "model_architecture":
        if isinstance(results, dict):
            _COMPONENTS = {
                "v0": ["swa_block", "full_attention", "rms_norm", "casted_linear"],
                "v1": [
                    "banded_swa",
                    "vectorized_linear_attn",
                    "casted_linear",
                    "bottleneck_ffn",
                    "qk_norm",
                ],
                "v2": ["linear_attn", "casted_linear"],
                "hybrid": ["swa_block", "linear_attn", "rms_norm", "casted_linear"],
                "sandwich": ["swa_block", "loop_block", "rms_norm"],
                "composition": ["swa_block", "linear_attn", "rms_norm"],
                "rlt": ["swa_block", "linear_attn", "rms_norm"],
                "coconut": ["swa_block", "rms_norm", "pool_attention"],
                "lotus": ["swa_block", "pool_attention", "rms_norm"],
                "codi": ["swa_block", "rms_norm"],
                "simcot": ["swa_block", "rms_norm"],
                "fprm": ["swa_block", "rms_norm"],
                "best_block": ["v0_components", "moe_mlp", "mor_router", "loop_block"],
                "chain_pool": ["swa_block", "pool_attention", "rms_norm"],
                "spec_router": ["swa_block", "moe_mlp", "mor_router", "rms_norm"],
                "ultra": [
                    "v0_components",
                    "moe_mlp",
                    "mor_router",
                    "spectral_normed_linear",
                ],
            }
            _SUPERSET = {
                "best_block": "v0 + moe_mlp + mor_router + loop_block",
                "ultra": "v0 + moe_mlp + mor_router + spectral_normed_linear",
                "hybrid": "v0 + linear_attn layers",
                "spec_router": "v0 + moe_mlp + mor_router",
            }
            for mname, res in results.items():
                row = {
                    "benchmark": "model_architecture",
                    "model": mname,
                    "avg_loss": res.get("avg_loss"),
                    "error": res.get("error", ""),
                    "components": "|".join(_COMPONENTS.get(mname, [])),
                    "composed_from": _SUPERSET.get(mname, ""),
                }
                csv_rows.append(row)
            summary = {"models": len(results)}
        elif isinstance(results, dict) and "error" in results:
            summary = {"error": results["error"]}

    elif suite_key == "training_methods":
        if isinstance(results, dict):
            if "error" in results:
                summary = {"error": results["error"]}
            else:
                _pass = sum(1 for v in results.values() if isinstance(v, dict) and v.get("status") == "pass")
                _fail = sum(1 for v in results.values() if isinstance(v, dict) and v.get("status") == "fail")
                summary = {"pass": _pass, "fail": _fail}

    elif suite_key == "optimization_features":
        if isinstance(results, dict) and "error" not in results:
            summary = {"features": len(results)}
        elif isinstance(results, dict) and "error" in results:
            summary = {"error": results["error"]}

    elif suite_key == "loss_functions":
        if isinstance(results, dict) and "error" not in results:
            summary = {"loss_types": len([k for k in results if k in ("cross_entropy", "adaptive_softmax")])}
        elif isinstance(results, dict) and "error" in results:
            summary = {"error": results["error"]}

    elif suite_key == "elicitation":
        if isinstance(results, dict) and "error" not in results:
            summary = {"status": "ok"}
        elif isinstance(results, dict) and "error" in results:
            summary = {"error": results["error"]}

    elif suite_key in (
        "moe_routing",
        "loop_block",
        "v2_model",
        "precision_scan",
        "speed_benchmark",
        "component_benchmarks",
        "data_pipeline",
        "four_axis_component",
        "training_grid",
        "model_variants_bench",
        "moe_routing_quality",
        "loop_block_scaling",
        "speed_scaling",
    ):
        if isinstance(results, dict) and results.get("status") == "pass":
            summary = {"status": "pass"}
        elif isinstance(results, dict) and "error" in results:
            summary = {"error": results["error"]}

    elif suite_key == "composed_models":
        if isinstance(results, dict):
            if results.get("status") == "pass":
                summary = {"models": len(results.get("models", {}))}
            elif "error" in results:
                summary = {"error": results["error"]}

    return {"csv_rows": csv_rows, "summary": summary}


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
    wall_limit: float = 10.0,
) -> dict[str, Any]:
    """Run all benchmark suites and return aggregated results."""
    # Single-core pinning for benchmarks: one thread, deterministic perf.
    import torch

    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["NUMEXPR_NUM_THREADS"] = "1"
    torch.set_num_threads(1)
    torch.set_num_interop_threads(1)

    results: dict[str, Any] = {}
    csv_rows: list[dict[str, Any]] = []
    wall_start = time.perf_counter()

    def _wall_exceeded(limit: float, start: float) -> bool:
        """Check if wall-time cap has been exceeded."""
        elapsed = time.perf_counter() - start
        return elapsed >= limit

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
                    name=f"grid-unified__{time.strftime('%Y%m%d_%H%M')}",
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
    # Run each suite via the suite module
    # =========================================================================
    for suite_key, suite_label_str, module_name in _SUITE_META:
        # Wall-time check before each suite
        if _wall_exceeded(wall_limit, wall_start):
            print(f"\n[Wall-time cap reached ({wall_limit}s). Skipping remaining suites.]")
            for s, _, _ in _SUITE_META:
                if s not in results:
                    results[s] = {}
            break

        print("\n" + "=" * 70)
        print(f"{suite_label_str}")
        print("=" * 70)
        suite_start = time.perf_counter()

        try:
            # Import the suite module
            suite_mod = __import__(f"m2r.bench.suites.{module_name}", fromlist=[module_name])

            # Build config for this suite
            suite_config = {
                "dry_run": dry_run,
                "wandb_project": wandb_project if dry_run is False else None,
                "cert_total_tokens": cert_total_tokens,
                "cert_d_model": cert_d_model,
                "cert_n_layers": cert_n_layers,
                "cert_seq_len": cert_seq_len,
                "cert_vocab_size": cert_vocab_size,
                "grid_seq_lens": grid_seq_lens,
                "grid_batch_sizes": grid_batch_sizes,
            }

            # Run the suite
            suite_results = suite_mod.run(config=suite_config)
            results[suite_key] = suite_results

            # Format for CSV and summary
            formatted = _format_results(suite_key, suite_results, 0)
            csv_rows.extend(formatted["csv_rows"])
            suite_time = time.perf_counter() - suite_start

            # Print suite summary
            if suite_key == "grid":
                n_rows = formatted["summary"].get("rows", 0)
                print(f"\nSuite complete: {n_rows} rows, {suite_time:.1f}s")
            elif suite_key == "certification":
                n_tok = formatted["summary"].get("tokenizers", 0)
                print(f"\nSuite complete: {n_tok} tokenizers, {suite_time:.1f}s")
            elif suite_key == "bpe":
                err = formatted["summary"].get("error")
                if err:
                    print(f"\nSuite skipped: {err}")
                else:
                    print("\nSuite complete")
            elif suite_key == "model_architecture":
                n_models = formatted["summary"].get("models", 0)
                print(f"\nSuite complete: {n_models} models, {suite_time:.1f}s")
            elif suite_key == "training_methods":
                _pass = formatted["summary"].get("pass", 0)
                _fail = formatted["summary"].get("fail", 0)
                print(f"\nSuite complete: {_pass} pass {_fail} fail, {suite_time:.1f}s")
            elif suite_key == "optimization_features":
                n_features = formatted["summary"].get("features", 0)
                print(f"\nSuite complete: {n_features} features, {suite_time:.1f}s")
            elif suite_key == "loss_functions":
                n_types = formatted["summary"].get("loss_types", 0)
                print(f"\nSuite complete: {n_types} loss types, {suite_time:.1f}s")
            elif suite_key == "elicitation":
                if isinstance(formatted.get("summary"), dict) and formatted["summary"].get("error"):
                    print(f"\nSuite failed: {formatted['summary']['error']}")
                else:
                    print(f"\nSuite complete, {suite_time:.1f}s")
            elif suite_key in (
                "moe_routing",
                "loop_block",
                "v2_model",
                "precision_scan",
                "speed_benchmark",
                "component_benchmarks",
                "data_pipeline",
                "four_axis_component",
                "training_grid",
                "model_variants_bench",
                "moe_routing_quality",
                "loop_block_scaling",
                "speed_scaling",
            ):
                print(f"\nSuite complete, {suite_time:.1f}s")
            elif suite_key == "composed_models":
                n_models = formatted["summary"].get("models", 0)
                print(f"\nSuite complete: {n_models} models, {suite_time:.1f}s")

        except Exception as e:
            print(f"\nSuite failed: {e}")
            import traceback

            traceback.print_exc()
            results[suite_key] = {"error": str(e)}
            suite_time = 0.0

    # =========================================================================
    # Finalize
    # =========================================================================
    wall_time = time.perf_counter() - wall_start

    # =========================================================================
    # Write MD report
    # =========================================================================
    md_path = Path(__file__).parent / "grid_bench_report.md"
    _write_md_report(
        md_path,
        results,
        csv_rows,
        wall_time,
    )

    # Close W&B
    if run:
        run.log({"wall_time_s": wall_time})
        run.finish()

    # =========================================================================
    # Write unified CSV
    # =========================================================================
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
    for suite_key, label, _ in _SUITE_META:
        sr = results.get(suite_key, {})
        if suite_key == "grid":
            n = len(sr) if isinstance(sr, list) else 0
            print(f"{label:<28s} | {n} rows")
        elif isinstance(sr, dict):
            if suite_key == "certification":
                n = len(sr)
                print(f"{label:<28s} | {n} tokenizers")
            elif suite_key == "bpe":
                err = "error" if "error" in sr else "ok"
                print(f"{label:<28s} | status={err}")
            elif suite_key == "model_architecture":
                n = len(sr)
                print(f"{label:<28s} | {n} models")
            elif suite_key == "training_methods":
                if "error" not in sr:
                    _pass = sum(1 for v in sr.values() if isinstance(v, dict) and v.get("status") == "pass")
                    _fail = sum(1 for v in sr.values() if isinstance(v, dict) and v.get("status") == "fail")
                    print(f"{label:<28s} | {_pass} pass {_fail} fail")
                elif "error" in sr:
                    print(f"{label:<28s} | error")
                else:
                    print(f"{label:<28s} | {sr}")
            elif suite_key == "optimization_features":
                n = len(sr) if "error" not in sr else 0
                print(f"{label:<28s} | {n} features")
            elif suite_key == "loss_functions":
                n = len(sr) if "error" not in sr else 0
                print(f"{label:<28s} | {n} loss types")
            elif suite_key == "elicitation":
                err = "error" if "error" in sr else "ok"
                print(f"{label:<28s} | status={err}")
            elif suite_key == "moe_routing":
                status = sr.get("status", "error")
                experts = sr.get("n_experts", "?")
                print(f"{label:<28s} | {experts} experts | {status}")
            elif suite_key == "loop_block":
                status = sr.get("status", "error")
                depths = sr.get("depths_tested", [])
                print(f"{label:<28s} | depths={depths} | {status}")
            elif suite_key == "v2_model":
                v2 = sr.get("v2_model", {})
                hyb = sr.get("hybrid_model", {})
                v2s = "pass" if isinstance(v2, dict) and v2.get("status") == "pass" else "fail"
                hys = "pass" if isinstance(hyb, dict) and hyb.get("status") == "pass" else "fail"
                print(f"{label:<28s} | V2={v2s} Hybrid={hys}")
            elif suite_key == "precision_scan":
                precisions = sr.get("precisions_tested", [])
                status = sr.get("status", "error")
                print(f"{label:<28s} | precisions={precisions} | {status}")
            elif suite_key == "speed_benchmark":
                status = sr.get("status", "error")
                print(f"{label:<28s} | {status}")
            elif suite_key == "component_benchmarks":
                status = sr.get("status", "error")
                swa = sr.get("swa_block_forward_ms", 0)
                lin = sr.get("lin_block_forward_ms", 0)
                print(f"{label:<28s} | swa={swa:.1f}ms lin={lin:.1f}ms | {status}")
            elif suite_key == "data_pipeline":
                status = sr.get("status", "error")
                bt = sr.get("byte_tokenizer_tokens", 0)
                cv = sr.get("closed_vocab_size", 0)
                print(f"{label:<28s} | bt={bt} tokens cv={cv} | {status}")
            elif suite_key == "four_axis_component":
                status = sr.get("status", "error")
                print(f"{label:<28s} | {status}")
            elif suite_key == "composed_models":
                status = sr.get("status", "error")
                n_models = len(sr.get("models", {}))
                print(f"{label:<28s} | {n_models} models | {status}")
            elif suite_key == "training_grid":
                status = sr.get("status", "error")
                configs = len([k for k in sr if k not in ("status", "error")])
                print(f"{label:<28s} | {configs} configs | {status}")
        else:
            print(f"{label:<28s} | {sr}")

    print(f"Wall time:                {wall_time:.1f}s")

    results["wall_time_s"] = wall_time
    return results


def _cell(value, spec: str) -> str:
    """Format a report cell. A missing value stays blank. It does not crash the run."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return ""
    return format(value, spec)


def _write_md_report(
    path: Path,
    results: dict[str, Any],
    csv_rows: list[dict[str, Any]],
    wall_time: float,
) -> None:
    """Write a human-readable markdown report of all benchmark results."""
    lines: list[str] = []
    lines.append("# Grid Benchmark Report")
    lines.append("")
    lines.append(f"**Run time:** {time.strftime('%Y-%m-%d %H:%M:%S %Z')}")
    lines.append(f"**Wall time:** {wall_time:.1f}s")
    lines.append(f"**Results CSV:** `{path.with_suffix('.csv').name}`")
    lines.append("")

    # --- Executive Summary ---
    lines.append("## Executive Summary")
    lines.append("")
    lines.append("| Suite | Status |")
    lines.append("|-------|--------|")
    for suite_key, label, _ in _SUITE_META:
        sr = results.get(suite_key, {})
        if suite_key == "grid":
            status = "ok" if isinstance(sr, list) else "error"
        elif isinstance(sr, dict):
            if suite_key == "certification":
                status = "ok" if "error" not in sr else "error"
            elif suite_key == "bpe":
                status = "ok" if "error" not in sr else "error"
            elif suite_key == "model_architecture":
                status = "ok" if "error" not in sr else "error"
            elif suite_key == "training_methods":
                if "error" not in sr:
                    _pass = sum(1 for v in sr.values() if isinstance(v, dict) and v.get("status") == "pass")
                    _fail = sum(1 for v in sr.values() if isinstance(v, dict) and v.get("status") == "fail")
                    status = f"{_pass} pass {_fail} fail"
                else:
                    status = "error"
            elif suite_key == "optimization_features":
                status = "ok" if "error" not in sr else "error"
            elif suite_key == "loss_functions":
                status = "ok" if "error" not in sr else "error"
            elif suite_key == "elicitation":
                status = "ok" if "error" not in sr else "error"
            elif suite_key in (
                "moe_routing",
                "loop_block",
                "v2_model",
                "precision_scan",
                "speed_benchmark",
                "component_benchmarks",
                "data_pipeline",
                "four_axis_component",
                "training_grid",
                "model_variants_bench",
                "moe_routing_quality",
                "loop_block_scaling",
                "speed_scaling",
            ):
                status = "ok" if sr.get("status") == "pass" else sr.get("status", "error")
            elif suite_key == "composed_models":
                status = "ok" if sr.get("status") == "pass" else sr.get("status", "error")
            else:
                status = str(sr)
        else:
            status = str(sr)
        lines.append(f"| {label} | {status} |")
    lines.append("")

    # --- Suite 1: Grid Benchmark ---
    lines.append("## Suite 1: Grid Benchmark (v0 vs v1)")
    lines.append("")
    grid_rows = results.get("grid", [])
    if isinstance(grid_rows, list) and grid_rows:
        by_seq: dict[int, list[dict]] = {}
        for row in grid_rows:
            sl = row.get("seq_len", 0)
            by_seq.setdefault(sl, []).append(row)

        for sl in sorted(by_seq.keys()):
            lines.append(f"### seq_len = {sl}")
            lines.append("")
            lines.append(
                "| batch_size | model | forward_ms | backward_ms | loss | fwd tok/s | train tok/s | lps | params |"
            )
            lines.append(
                "|------------|-------|------------|-------------|------|-----------|-------------|-----|--------|"
            )
            for row in sorted(by_seq[sl], key=lambda r: (r.get("batch_size", 0), r.get("model", ""))):
                lines.append(
                    f"| {row.get('batch_size', '')} | {row.get('model', '')} | "
                    f"{row.get('forward_ms', ''):.1f} | {row.get('forward_backward_ms', 0):.1f} | "
                    f"{row.get('loss', ''):.4f} | {row.get('throughput_fwd_tok_s', ''):.0f} | "
                    f"{row.get('throughput_train_tok_s', ''):.0f} | {row.get('lps', ''):.4f} | "
                    f"{row.get('params', ''):,} |"
                )
            lines.append("")

        v0_fwds = [r.get("throughput_fwd_tok_s", 0) for r in grid_rows if r.get("model") == "v0"]
        v1_fwds = [r.get("throughput_fwd_tok_s", 0) for r in grid_rows if r.get("model") == "v1"]
        if v0_fwds and v1_fwds:
            avg_v0 = sum(v0_fwds) / len(v0_fwds)
            avg_v1 = sum(v1_fwds) / len(v1_fwds)
            speedup = ((avg_v1 - avg_v0) / avg_v0 * 100) if avg_v0 > 0 else 0
            lines.append("### Speedup Summary")
            lines.append("")
            lines.append(
                f"- Average forward throughput: v0={avg_v0:.0f} tok/s -> v1={avg_v1:.0f} tok/s ({speedup:+.0f}%)"
            )
            v0_train = [r.get("throughput_train_tok_s", 0) for r in grid_rows if r.get("model") == "v0"]
            v1_train = [r.get("throughput_train_tok_s", 0) for r in grid_rows if r.get("model") == "v1"]
            if v0_train and v1_train:
                avg_v0_t = sum(v0_train) / len(v0_train)
                avg_v1_t = sum(v1_train) / len(v1_train)
                speedup_t = ((avg_v1_t - avg_v0_t) / avg_v0_t * 100) if avg_v0_t > 0 else 0
                lines.append(
                    f"- Average training throughput: v0={avg_v0_t:.0f} tok/s -> v1={avg_v1_t:.0f} tok/s ({speedup_t:+.0f}%)"
                )
            lines.append("")

    # --- Suite 2: Certification ---
    lines.append("## Suite 2: Certification Benchmark (Tokenizer-Agnostic)")
    lines.append("")
    cert = results.get("certification", {})
    if isinstance(cert, dict) and cert:
        lines.append("| Tokenizer | Status | First Loss | Last Loss | Avg Loss | Training TPS | Steps |")
        lines.append("|-----------|--------|------------|-----------|----------|--------------|-------|")
        for tok_type in ANALYSIS_TOKENIZERS:
            res = cert.get(tok_type, {})
            if res:
                lines.append(
                    f"| {tok_type} | {res.get('status', '')} | "
                    f"{_cell(res.get('first_loss'), '.4f')} | {_cell(res.get('last_loss'), '.4f')} | "
                    f"{_cell(res.get('avg_loss'), '.4f')} | {_cell(res.get('training_tps'), '.0f')} | "
                    f"{res.get('steps', '')} |"
                )
        lines.append("")

    # --- Suite 3: BPE Vulnerability ---
    lines.append("## Suite 3: BPE Vulnerability Analysis")
    lines.append("")
    bpe = results.get("bpe", {})
    if isinstance(bpe, dict) and "error" not in bpe:
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| Token Inflation Ratio | {bpe.get('token_inflation', ''):.4f} |")
        bv = bpe.get("boundary_vulnerability", {})
        lines.append(f"| Boundary Split Rate | {bv.get('boundary_split_rate', ''):.4f} |")
        lines.append(f"| Avg Boundary Position | {bv.get('average_boundary_position', ''):.1f} bytes |")
        lines.append(f"| Vocabulary Collision Rate | {bpe.get('vocabulary_collision', ''):.4f} |")
        lines.append("")
    else:
        lines.append("*Skipped or failed.*")
        lines.append("")

    # --- Suite 4: Model Architecture ---
    lines.append("## Suite 4: Model Architecture Comparison")
    lines.append("")
    ma = results.get("model_architecture", {})
    if isinstance(ma, dict) and ma:
        lines.append("| Model | Avg Loss | Status |")
        lines.append("|-------|----------|--------|")
        for mname in [
            "v0",
            "v1",
            "sandwich",
            "composition",
            "rlt",
            "coconut",
            "lotus",
            "codi",
            "simcot",
            "fprm",
        ]:
            res = ma.get(mname, {})
            if res:
                avg = res.get("avg_loss")
                if avg is not None:
                    lines.append(f"| {mname} | {avg:.4f} | OK |")
                else:
                    status = res.get("error", "error")
                    lines.append(f"| {mname} | {'':4s} | FAIL: {status} |")
        lines.append("")
    else:
        lines.append("*Skipped or failed.*")
        lines.append("")

    # --- Suite 5: Training Methods ---
    lines.append("## Suite 5: Training Methods")
    lines.append("")
    tm = results.get("training_methods", {})
    if tm.get("status") == "blocked":
        lines.append("**BLOCKED** — Training modules not yet implemented.")
    elif isinstance(tm, dict) and "error" in tm:
        lines.append(f"*Failed:* {tm['error']}")
    elif isinstance(tm, dict) and tm:
        lines.append("| Trainer | Status | Details |")
        lines.append("|---------|--------|---------|")
        for tname, tres in tm.items():
            if isinstance(tres, dict):
                status = tres.get("status", "unknown")
                if status == "pass":
                    detail = ", ".join(f"{k}={v}" for k, v in tres.items() if k not in ("status",) and v is not None)
                    lines.append(f"| {tname} | PASS | {detail} |")
                elif status == "fail":
                    lines.append(f"| {tname} | FAIL | {tres.get('error', 'N/A')} |")
                else:
                    lines.append(f"| {tname} | {status} | |")
        lines.append("")
    lines.append("")

    # --- Suite 6: Optimization Features ---
    lines.append("## Suite 6: Optimization Features")
    lines.append("")
    of = results.get("optimization_features", {})
    if of and "error" not in of:
        lines.append("| Feature | Status | Details |")
        lines.append("|---------|--------|---------|")
        for fname, fres in of.items():
            if fres.get("status") == "skipped":
                lines.append(f"| {fname} | SKIPPED | {fres.get('note', '')} |")
            elif "error" in fres:
                lines.append(f"| {fname} | FAIL | {fres['error']} |")
            elif "grads_identical" in fres:
                lines.append(
                    f"| {fname} | {'PASS' if fres['grads_identical'] else 'FAIL'} | loss_normal={fres.get('loss_normal', ''):.4f} loss_ckpt={fres.get('loss_ckpt', ''):.4f} |"
                )
            elif "loss_fp32" in fres:
                lines.append(
                    f"| {fname} | PASS | fp32={fres['loss_fp32']:.4f} bf16={fres['loss_bf16']:.4f} diff={fres['diff']:.6f} |"
                )
            elif "d_ff" in fres:
                lines.append(
                    f"| {fname} | PASS | d_ff={fres['d_ff']} d_model={fres['d_model']} loss={fres['loss']:.4f} |"
                )
            elif "rope_window" in fres:
                lines.append(
                    f"| {fname} | PASS | rope_window={fres['rope_window']} seq_len={fres['seq_len']} loss={fres['loss']:.4f} |"
                )
            elif "mode" in fres:
                lines.append(f"| {fname} | PASS | mode={fres['mode']} loss={fres['loss']:.4f} |")
            elif "min_r" in fres:
                lines.append(
                    f"| {fname} | PASS | min_r={fres['min_r']} max_r={fres['max_r']} loss={fres['loss']:.4f} |"
                )
            else:
                lines.append(f"| {fname} | PASS | loss={fres.get('loss', 'N/A')} |")
        lines.append("")
    elif of and "error" in of:
        lines.append(f"*Failed:* {of['error']}")
    else:
        lines.append("*Skipped or no results.*")
        lines.append("")

    # --- Suite 7: Loss Functions ---
    lines.append("## Suite 7: Loss Functions")
    lines.append("")
    lf = results.get("loss_functions", {})
    if lf and "error" not in lf:
        lines.append("| Loss Type | Loss Value | Details |")
        lines.append("|-----------|------------|---------|")
        ce = lf.get("cross_entropy", {})
        as_ = lf.get("adaptive_softmax", {})
        lines.append(f"| cross-entropy | {ce.get('loss', ''):.4f} | standard |")
        lines.append(f"| adaptive-softmax | {as_.get('loss', ''):.4f} | {as_.get('n_clusters', '')} clusters |")
        lines.append(f"| diff | {lf.get('loss_diff', ''):.6f} | gap between loss functions |")
        lines.append("")
    elif lf and "error" in lf:
        lines.append(f"*Failed:* {lf['error']}")
        lines.append("")
    else:
        lines.append("*Skipped or no results.*")
        lines.append("")

    # --- Suite 8: Elicitation Playbook ---
    lines.append("## Suite 8: Elicitation Playbook")
    lines.append("")
    el = results.get("elicitation", {})
    if el and "error" not in el:
        lines.append("| Step | Status | Details |")
        lines.append("|------|--------|---------|")
        trace = el.get("tracer", {})
        filt = el.get("filter", {})
        retr = el.get("retrain", {})
        lines.append(
            f"| tracer | {'PASS' if trace.get('status') == 'ok' else 'FAIL'} | {trace.get('trace_count', 'N/A')} traces |"
        )
        lines.append(
            f"| filter | {'PASS' if filt.get('status') == 'ok' else 'FAIL'} | {filt.get('filtered_count', 'N/A')} kept |"
        )
        if retr.get("status") == "ok":
            lines.append(f"| retrain | PASS | epochs={retr.get('epochs', 'N/A')} |")
        elif retr.get("status") == "skipped":
            lines.append(f"| retrain | SKIPPED | {retr.get('note', '')} |")
        else:
            lines.append(f"| retrain | FAIL | {retr.get('error', 'N/A')} |")
        lines.append("")
    elif el and "error" in el:
        lines.append(f"*Failed:* {el['error']}")
        lines.append("")
    else:
        lines.append("*Skipped or no results.*")
        lines.append("")

    # --- Suite 9: MoE / Expert Routing ---
    lines.append("## Suite 9: MoE / Expert Routing")
    lines.append("")
    moe = results.get("moe_routing", {})
    if moe.get("status") == "pass":
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| n_experts | {moe.get('n_experts', '')} |")
        lines.append(f"| d_model | {moe.get('d_model', '')} |")
        lines.append(f"| load_loss | {moe.get('load_loss', ''):.6f} |")
        avg_loss = moe.get("train_losses")
        if avg_loss and len(avg_loss) > 0:
            lines.append(f"| avg_train_loss | {sum(avg_loss) / len(avg_loss):.6f} |")
        lines.append(f"| router_weights_shape | {moe.get('router_weights_shape', '')} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {moe.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 10: LoopBlock / Deep Recursion ---
    lines.append("## Suite 10: LoopBlock / Deep Recursion")
    lines.append("")
    lb = results.get("loop_block", {})
    if lb.get("status") == "pass":
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        lines.append(f"| d_model | {lb.get('d_model', '')} |")
        lines.append(f"| output_match | {lb.get('output_match', '')} |")
        lines.append(f"| depths_tested | {lb.get('depths_tested', [])} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {lb.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 11: V2 + Hybrid Models ---
    lines.append("## Suite 11: V2 + Hybrid Models")
    lines.append("")
    v2 = results.get("v2_model", {}).get("v2_model", {})
    hyb = results.get("v2_model", {}).get("hybrid_model", {})
    if isinstance(v2, dict) and v2.get("status") == "pass" and isinstance(hyb, dict) and hyb.get("status") == "pass":
        lines.append("| Model | d_model | n_layers | Status |")
        lines.append("|-------|---------|----------|--------|")
        lines.append(f"| V2Model | {v2.get('d_model', '')} | {v2.get('n_layers', '')} | OK |")
        lines.append(
            f"| HybridModel | {hyb.get('d_model', '')} | {hyb.get('n_swa', '')} swa + {hyb.get('n_lin', '')} lin | OK |"
        )
        lines.append(f"| V2 logits_shape | {v2.get('logits_shape', '')} |")
        lines.append(f"| Hybrid logits_shape | {hyb.get('logits_shape', '')} |")
        lines.append("")
    else:
        lines.append(
            f"*Failed:* V2={v2.get('error', 'ok') if isinstance(v2, dict) else 'ok'} Hybrid={hyb.get('error', 'ok') if isinstance(hyb, dict) else 'ok'}"
        )
        lines.append("")

    # --- Suite 12: Precision Scan ---
    lines.append("## Suite 12: Precision Scan")
    lines.append("")
    ps = results.get("precision_scan", {})
    if ps.get("status") == "pass":
        precisions = ps.get("precisions_tested", [])
        lines.append("| Precision | Tested |")
        lines.append("|-----------|--------|")
        for p in precisions:
            lines.append(f"| {p} | yes |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {ps.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 13: Speed Benchmark ---
    lines.append("## Suite 13: Speed Benchmark")
    lines.append("")
    sb = results.get("speed_benchmark", {})
    if sb.get("status") == "pass":
        lines.append("| Metric | Value |")
        lines.append("|--------|-------|")
        for k, v in sb.items():
            if k not in ("status",):
                lines.append(f"| {k} | {v} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {sb.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 14: Component Benchmarks ---
    lines.append("## Suite 14: Component Benchmarks")
    lines.append("")
    cb = results.get("component_benchmarks", {})
    if cb.get("status") == "pass":
        lines.append("| Component | Forward (ms) |")
        lines.append("|-----------|-------------|")
        lines.append(f"| SWA Block | {cb.get('swa_block_forward_ms', 0):.2f} |")
        lines.append(f"| LinearAttention | {cb.get('lin_block_forward_ms', 0):.2f} |")
        lines.append(f"| GLU-MLP | {cb.get('glu_mlp_forward_ms', 0):.2f} |")
        lines.append(f"| RMSNorm | {cb.get('rmsnorm_forward_ms', 0):.2f} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {cb.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 15: Data Pipeline ---
    lines.append("## Suite 15: Data Pipeline")
    lines.append("")
    dp = results.get("data_pipeline", {})
    if dp.get("status") == "pass":
        lines.append("| Component | Metric | Value |")
        lines.append("|-----------|--------|-------|")
        lines.append(f"| ByteTokenizer | tokens_encoded | {dp.get('byte_tokenizer_tokens', '')} |")
        lines.append(f"| ClosedVocabBuilder | vocab_size | {dp.get('closed_vocab_size', '')} |")
        lines.append(f"| ClosedVocabBuilder | tokens_encoded | {dp.get('closed_vocab_tokens', '')} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {dp.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 16: 4-Axis Component Benchmarks ---
    lines.append("## Suite 16: 4-Axis Component Benchmarks")
    lines.append("")
    fa = results.get("four_axis_component", {})
    if fa.get("status") == "pass":
        lines.append("### Component Forward Pass")
        lines.append("")
        lines.append("| Component | Forward (ms) | Loss |")
        lines.append("|-----------|-------------|------|")
        for name, fwd_key, loss_key in [
            ("BottleneckFFN", "bottleneck_ffn_forward_ms", "bottleneck_ffn_loss"),
            ("QKNorm", "qk_norm_forward_ms", "qk_norm_loss"),
            ("CastedLinear", "casted_linear_forward_ms", "casted_linear_loss"),
        ]:
            fwd = fa.get(fwd_key, None)
            loss = fa.get(loss_key, None)
            fwd_str = f"{fwd:.3f}" if fwd is not None else "N/A"
            loss_str = f"{loss:.6f}" if loss is not None else "N/A"
            lines.append(f"| {name} | {fwd_str} | {loss_str} |")
        lines.append("")

        # Axis 1: tok/s
        lines.append("### Axis 1: Throughput (tok/s)")
        lines.append("")
        lines.append("| Component | tok/s |")
        lines.append("|-----------|-------|")
        for comp in ["bottleneck_ffn", "qk_norm", "casted_linear"]:
            tps = fa.get("axis_tok_s", {}).get(comp)
            lines.append(f"| {comp} | {tps if tps is not None else 'N/A'} |")
        lines.append("")

        # Axis 2: loss/step
        lines.append("### Axis 2: Loss per Step")
        lines.append("")
        lines.append("| Component | Loss/Step |")
        lines.append("|-----------|-----------|")
        for comp in ["bottleneck_ffn", "qk_norm", "casted_linear"]:
            lps = fa.get("axis_loss_step", {}).get(comp)
            lines.append(f"| {comp} | {lps if lps is not None else 'N/A'} |")
        lines.append("")

        # Axis 3: L3 cache MB
        lines.append("### Axis 3: L3 Cache Pressure (MB)")
        lines.append("")
        lines.append("| Component | Memory MB |")
        lines.append("|-----------|-----------|")
        for comp, key in [
            ("BottleneckFFN", "bottleneck_ffn_mb"),
            ("CastedLinear", "casted_linear_mb"),
            ("QKNorm", "qk_norm_mb"),
        ]:
            mb = fa.get("axis_l3_cache_mb", {}).get(key)
            lines.append(f"| {comp} | {mb if mb is not None else 'N/A'} |")
        lines.append("")

        # Axis 4: tps/lps ratio
        lines.append("### Axis 4: Throughput per Loss (tok/s / loss/step)")
        lines.append("")
        lines.append("| Component | Ratio |")
        lines.append("|-----------|-------|")
        for comp in ["bottleneck_ffn", "qk_norm", "casted_linear"]:
            ratio = fa.get("axis_tps_lps", {}).get(comp)
            lines.append(f"| {comp} | {ratio if ratio is not None else 'N/A'} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {fa.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 17: Composed Models ---
    lines.append("## Suite 17: Composed Models")
    lines.append("")
    cm = results.get("composed_models", {})
    if cm.get("status") == "pass":
        lines.append("| Model | Params | Forward (ms) | Loss | Status |")
        lines.append("|-------|--------|-------------|------|--------|")
        for model_key, info in cm.get("models", {}).items():
            if info.get("status") == "pass":
                lines.append(
                    f"| {model_key} | {info.get('n_params', ''):,} | {info.get('forward_ms', 0):.1f} | {info.get('loss', 0):.4f} | OK |"
                )
            else:
                lines.append(f"| {model_key} | {'':8s} | {'':13s} | {'':4s} | FAIL: {info.get('error', 'N/A')} |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {cm.get('error', 'N/A')}")
        lines.append("")

    # --- Suite 18: Training Grid ---
    lines.append("## Suite 18: Training Grid (20m-Token Sweep)")
    lines.append("")
    tg = results.get("training_grid", {})
    if tg.get("status") == "pass":
        configs = {k: v for k, v in tg.items() if k not in ("status", "error")}
        lines.append(f"**Variations trained:** {len(configs)}")
        lines.append("")
        lines.append("| Variant | Status | N Params | Initial Loss | Final Loss | Wall Time |")
        lines.append("|---------|--------|----------|--------------|------------|-----------|")
        for vname, vinfo in configs.items():
            status = "OK" if vinfo.get("status") == "pass" else f"FAIL: {vinfo.get('error', 'N/A')}"
            il = vinfo.get("initial_loss")
            fl = vinfo.get("final_loss")
            il_str = f"{il:.3f}" if il is not None else "N/A"
            fl_str = f"{fl:.3f}" if fl is not None else "N/A"
            wt = vinfo.get("wall_time", 0)
            lines.append(f"| {vname} | {status} | {vinfo.get('n_params', 0):,} | {il_str} | {fl_str} | {wt:.1f}s |")
        lines.append("")
    else:
        lines.append(f"*Failed:* {tg.get('error', 'N/A')}")
        lines.append("")

    # --- Write file ---
    path.write_text("\n".join(lines) + "\n")
    print(f"\nMarkdown report written to {path}")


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
    p.add_argument(
        "--grid-seq-lens",
        type=int,
        nargs="+",
        default=None,
        help="Grid sequence lengths",
    )
    p.add_argument("--grid-batch-sizes", type=int, nargs="+", default=None, help="Grid batch sizes")
    p.add_argument(
        "--wall-time",
        type=float,
        default=10.0,
        help="Wall-time cap in seconds per suite (default: 10)",
    )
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
        wall_limit=args.wall_time,
    )
    failed = [key for key, value in results.items() if isinstance(value, dict) and "error" in value]
    if failed:
        print(f"\nSuites with errors: {', '.join(failed)}")
        sys.exit(1)
    sys.exit(0)
