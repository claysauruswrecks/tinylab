"""Select top-N experiments from grid_metrics.jsonl using Pareto scoring.

The Pareto score evaluates models across:
    1. Training throughput (tok/s) — speed of training
    2. Inference throughput (tok/s) — speed of generation
    3. 1 / loss — intelligence (lower loss = higher score)
    4. 1 / l3_mb — memory efficiency (less L3 cache = higher score)
    5. 1 / params — compute efficiency (fewer params = higher score)
    6. 1 / tps_lps — compute efficiency per loss reduction

All axes are log-normalized to 0-1 so no single axis dominates.

Usage::

    # Select top 10 by Pareto score, write YAML for re-running
    uv run m2r/bench/select_fastest.py --top 10 --output bench/output/fastest10.yaml

    # Print a human-readable report
    uv run m2r/bench/select_fastest.py --report bench/output/grid_metrics.jsonl

    # Use averaged loss from grid_run.log (smoother than final snapshot)
    uv run m2r/bench/select_fastest.py --use-step-metrics --top 10

    # Custom JSONL path
    uv run m2r/bench/select_fastest.py --input bench/output/grid_metrics.jsonl --top 5
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from .metric_row_struct import GridMetricRow
from .utils.score import pareto_score
from .utils.step_metrics import parse_log


def load_metrics(path: str) -> list[GridMetricRow]:
    """Load grid_metrics.jsonl, skipping malformed lines."""
    entries: list[GridMetricRow] = []
    p = Path(path)
    if not p.exists():
        print(f"ERROR: File not found: {p}")
        sys.exit(1)
    with open(p) as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                entries.append(GridMetricRow.from_dict(json.loads(line)))
            except json.JSONDecodeError:
                print(f"WARNING: Skipping malformed line {i} in {p}")
    return entries


def _resolve_log_path(jsonl_path: str) -> str | None:
    """Given a grid_metrics.jsonl path, find the corresponding grid_run.log.

    Looks in the same directory as the JSONL file.
    """
    p = Path(jsonl_path)
    # Same directory
    log_same = p.parent / "grid_run.log"
    if log_same.exists():
        return str(log_same)
    return None


def _augment_with_step_metrics(
    entries: list[GridMetricRow],
    jsonl_path: str,
    use_step_metrics: bool = False,
    window: int = 10,
) -> list[GridMetricRow]:
    """Augment entries with averaged loss/throughput from grid_run.log.

    If use_step_metrics is True, parses the corresponding grid_run.log
    and replaces the final loss/throughput with averages over the last
    N logged steps. This smooths out oscillation at logging intervals.

    Args:
        entries: List of GridMetricRow entries.
        jsonl_path: Path to the grid_metrics.jsonl file (used to locate grid_run.log).
        use_step_metrics: Whether to use per-step averages.
        window: Number of final logged steps to average.

    Returns:
        The same entries list (mutated in place) with updated loss values.
    """
    if not use_step_metrics:
        return entries

    # Find the log file next to the JSONL
    log_path = _resolve_log_path(jsonl_path)

    if not log_path:
        print("WARNING: Could not find grid_run.log; using final-step values.")
        return entries

    parsed = parse_log(log_path, window=window)
    if not parsed:
        print(f"WARNING: No step data found in {log_path}; using final-step values.")
        return entries

    # Match entries to parsed runs by run_slug
    for entry in entries:
        slug = entry.run_slug or ""
        if slug in parsed:
            data = parsed[slug]
            avg_loss = data["avg_loss"]
            avg_throughput = data["avg_throughput"]
            # Update the entry with averaged values
            if avg_loss > 0:
                entry.loss = avg_loss
            if avg_throughput > 0:
                entry.throughput_tok_s = avg_throughput

    return entries


def select_top(
    entries: list[GridMetricRow],
    n: int,
    use_pareto: bool = True,
) -> list[GridMetricRow]:
    """Filter successful, sort by score, pick top N.

    Uses the Pareto score by default (6-axis throughput, intelligence,
    memory and compute efficiency). Falls back to the legacy 2-axis
    harmonic mean if use_pareto is False.

    Args:
        entries: List of GridMetricRow entries.
        n: Number of top experiments to select.
        use_pareto: Use Pareto score (True) or legacy 2-axis (False).

    Returns:
        Top N entries sorted by score descending.
    """
    successful = [e for e in entries if e.status == "success"]
    with_throughput = [e for e in successful if e.throughput_tok_s is not None]

    if use_pareto:
        sorted_entries = sorted(with_throughput, key=pareto_score, reverse=True)
    else:
        from .utils.score import composite_score
        sorted_entries = sorted(with_throughput, key=composite_score, reverse=True)

    return sorted_entries[:n]


def write_yaml(entries: list[GridMetricRow], output_path: str) -> None:
    """Write selected experiments as YAML compatible with launch.py."""
    experiments = []
    for entry in entries:
        exp: dict[str, Any] = {
            "name": entry.name or "",
            "model": entry.model or "",
        }
        # Add numeric config params and metrics
        for key in (
            "d_model",
            "n_layers",
            "layer_types",
            "window",
            "d_ff",
            "d_state",
            "act",
            "lr",
            "warmup",
            "weight_decay",
            "grad_clip",
            "seq_len",
            "tokens_per_step",
            "total_tokens",
            "dtype",
            "tokenizer_type",
            "use_checkpointing",
            "compile",
            "data_source",
            "data_file",
            "dataset_name",
            "num_epochs",
            "throughput_tok_s",
            "inference_tok_s",
            "inference_latency_s",
            "loss",
            "params",
            "trainable_params",
            "l3_mb",
            "efficiency_ratio",
            "duration_s",
            "tokens_seen",
            "steps",
            "best_val_loss",
        ):
            val = getattr(entry, key, None)
            if val is not None and val != "":
                exp[key] = val
        experiments.append(exp)

    first = entries[0] if entries else None
    config = {
        "wandb_project": "m2r-train-fast",
        "data_source": "local",
        "experiments": experiments,
    }
    ds = first.data_source if first and first.data_source else "local"
    config["data_source"] = ds
    df = first.data_file if first and first.data_file else ""
    if df:
        config["data_file"] = df
    else:
        config["data_file"] = (
            "~/.cache/huggingface/hub/datasets--littlelearner--"
            "LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"
        )

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)
    print(f"Wrote {len(experiments)} experiment(s) to {out}")


def print_report(
    entries: list[GridMetricRow],
    top_n: int = 10,
    use_pareto: bool = True,
) -> None:
    """Print a human-readable report of grid results."""
    successful = [e for e in entries if e.status == "success"]
    failed = [e for e in entries if e.status == "failed"]
    with_throughput = [e for e in successful if e.throughput_tok_s is not None]
    with_inference = [e for e in successful if e.inference_tok_s is not None]

    sorted_entries = select_top(entries, len(entries), use_pareto=use_pareto)

    print("=" * 80)
    print("GRID METRICS REPORT")
    print("=" * 80)
    print(f"Total experiments: {len(entries)}")
    print(
        f"Successful: {len(successful)} ({len(successful) / len(entries) * 100:.1f}%)"
        if entries
        else ""
    )
    print(
        f"Failed: {len(failed)} ({len(failed) / len(entries) * 100:.1f}%)"
        if entries
        else ""
    )
    print(
        f"With inference data: {len(with_inference)} ({len(with_inference) / len(successful) * 100:.1f}%)"
        if successful
        else ""
    )
    print()

    if sorted_entries:
        throughputs = [
            e.throughput_tok_s for e in sorted_entries if e.throughput_tok_s is not None
        ]
        median_tp = sorted(throughputs)[len(throughputs) // 2]
        print(f"Median throughput: {median_tp:.0f} tok/s")
        print()

        score_label = "Pareto" if use_pareto else "composite (2-axis)"
        print(f"Top {min(top_n, len(sorted_entries))} by {score_label}:")
        print("-" * 80)
        print(
            f"  {'#':>2}. {'Name':<50s}  {'TP':>10s}  {'Inf':>8s}  {'Loss':>8s}  "
            f"{'L3':>6s}  {'Params':>8s}  {'Score':>8s}"
        )
        print("  " + "-" * 78)
        for i, e in enumerate(sorted_entries[:top_n], 1):
            name = e.name or "?"
            tp = e.throughput_tok_s or 0
            inf_tp = f"{e.inference_tok_s:.1f}" if e.inference_tok_s is not None else "N/A"
            loss = f"{e.loss:.4f}" if e.loss is not None else "?"
            params = e.params or 0
            l3 = e.l3_mb if e.l3_mb is not None else "?"
            score = pareto_score(e)
            params_str = f"{params / 1e6:.1f}M" if params >= 1e6 else f"{params / 1e3:.0f}K"
            l3_str = f"{l3:.1f}" if isinstance(l3, float) else str(l3)
            print(
                f"  {i:>2}. {name:<50s}  {tp:>10.0f}  {inf_tp:>8s}  {loss:>8s}  "
                f"{l3_str:>6s}  {params_str:>8s}  {score:>8.4f}"
            )
    print("=" * 80)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Select fastest experiments from grid metrics"
    )
    parser.add_argument(
        "--input",
        "-i",
        type=str,
        default="bench/output/grid_metrics.jsonl",
        help="Path to grid_metrics.jsonl (default: bench/output/grid_metrics.jsonl)",
    )
    parser.add_argument(
        "--top",
        "-n",
        type=int,
        default=10,
        help="Number of top experiments to select (default: 10)",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default=None,
        help="Output YAML file path (default: bench/output/fastest{N}.yaml)",
    )
    parser.add_argument(
        "--report",
        "-r",
        action="store_true",
        default=False,
        help="Print a report instead of selecting",
    )
    parser.add_argument(
        "--use-step-metrics",
        action="store_true",
        default=False,
        help="Use averaged metrics from last 10 logged steps (smooths oscillation)",
    )
    parser.add_argument(
        "--step-window",
        type=int,
        default=10,
        help="Number of final logged steps to average (default: 10)",
    )
    args = parser.parse_args()

    entries = load_metrics(args.input)
    if not entries:
        print("No entries found in metrics file.")
        sys.exit(1)

    # Augment with per-step averages if requested
    entries = _augment_with_step_metrics(
        entries, jsonl_path=args.input, use_step_metrics=args.use_step_metrics, window=args.step_window
    )

    if args.report:
        print_report(entries, args.top, use_pareto=True)
    else:
        selected = select_top(entries, args.top, use_pareto=True)
        if not selected:
            print("No successful experiments with throughput data found.")
            sys.exit(1)

        output_path = args.output or f"bench/output/fastest{args.top}.yaml"
        write_yaml(selected, output_path)

        print(f"\nSelected {len(selected)} fastest experiment(s) by Pareto score:")
        for e in selected:
            name = getattr(e, "name", "?") or "?"
            tp = getattr(e, "throughput_tok_s", 0) or 0
            inf_tp = getattr(e, "inference_tok_s", 0) or "N/A"
            score = pareto_score(e)
            print(f"  {name:50s}  {tp:.0f} tok/s  inf={inf_tp}  score={score:.4f}")


if __name__ == "__main__":
    main()
