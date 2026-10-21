"""Select top-N fastest experiments from grid_metrics.jsonl.

Usage::

    # Select top 10 by throughput, write YAML for re-running
    uv run m2r/bench/select_fastest.py --top 10 --output bench/output/fastest10.yaml

    # Print a human-readable report
    uv run m2r/bench/select_fastest.py --report bench/output/grid_metrics.jsonl

    # Custom JSONL path
    uv run m2r/bench/select_fastest.py --input bench/output/grid_metrics.jsonl --top 5

Output YAML is compatible with launch.py's experiment format.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import yaml

from .metric_row_struct import GridMetricRow
from .utils.score import composite_score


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


def select_top(entries: list[GridMetricRow], n: int) -> list[GridMetricRow]:
    """Filter successful, sort by composite score (training + inference), pick top N.

    Composite score = throughput_tok_s x inference_tok_s / (throughput_tok_s + inference_tok_s)
    (harmonic mean).  Models with slow inference are penalised even if they train fast.
    """
    successful = [e for e in entries if e.status == "success"]
    with_throughput = [e for e in successful if e.throughput_tok_s is not None]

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
        # Default data file path
        config["data_file"] = "~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet"

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w") as f:
        yaml.dump(config, f, default_flow_style=False, sort_keys=False)
    print(f"Wrote {len(experiments)} experiment(s) to {out}")


def print_report(entries: list[GridMetricRow], top_n: int = 10) -> None:
    """Print a human-readable report of grid results."""
    successful = [e for e in entries if e.status == "success"]
    failed = [e for e in entries if e.status == "failed"]
    with_throughput = [e for e in successful if e.throughput_tok_s is not None]
    with_inference = [e for e in successful if e.inference_tok_s is not None]

    sorted_entries = sorted(with_throughput, key=composite_score, reverse=True)

    print("=" * 80)
    print("GRID METRICS REPORT")
    print("=" * 80)
    print(f"Total experiments: {len(entries)}")
    print(f"Successful: {len(successful)} ({len(successful) / len(entries) * 100:.1f}%)" if entries else "")
    print(f"Failed: {len(failed)} ({len(failed) / len(entries) * 100:.1f}%)" if entries else "")
    print(
        f"With inference data: {len(with_inference)} ({len(with_inference) / len(successful) * 100:.1f}%)"
        if successful
        else ""
    )
    print()

    if sorted_entries:
        throughputs = [e.throughput_tok_s for e in sorted_entries if e.throughput_tok_s is not None]
        median_tp = sorted(throughputs)[len(throughputs) // 2]
        print(f"Median throughput: {median_tp:.0f} tok/s")
        print()

        print(f"Top {min(top_n, len(sorted_entries))} by composite score (training × inference):")
        print("-" * 80)
        for i, e in enumerate(sorted_entries[:top_n], 1):
            name = e.name or "?"
            tp = e.throughput_tok_s or 0
            inf_tp = f"{e.inference_tok_s}" if e.inference_tok_s is not None else "N/A"
            inf_lat = e.inference_latency_s if e.inference_latency_s is not None else "N/A"
            loss = e.loss if e.loss is not None else "?"
            params = e.params or 0
            l3 = e.l3_mb if e.l3_mb is not None else "?"
            score = composite_score(e)
            params_str = f"{params / 1e6:.1f}M" if params >= 1e6 else f"{params / 1e3:.0f}K"
            if isinstance(inf_lat, str):
                inf_lat_display = inf_lat
            else:
                inf_lat_display = f"{inf_lat:.1f}"
            print(
                f"  {i:>2}. {name:50s}  {tp:>10.0f} tok/s  inf={inf_tp:>8s} ({inf_lat_display})  loss={loss}  score={score:.0f}  params={params_str}  L3={l3}MB"
            )
    print("=" * 80)


def main() -> None:
    parser = argparse.ArgumentParser(description="Select fastest experiments from grid metrics")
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
    args = parser.parse_args()

    entries = load_metrics(args.input)
    if not entries:
        print("No entries found in metrics file.")
        sys.exit(1)

    if args.report:
        print_report(entries, args.top)
    else:
        selected = select_top(entries, args.top)
        if not selected:
            print("No successful experiments with throughput data found.")
            sys.exit(1)

        output_path = args.output or f"bench/output/fastest{args.top}.yaml"
        write_yaml(selected, output_path)

        print(f"\nSelected {len(selected)} fastest experiment(s):")
        for e in selected:
            name = getattr(e, "name", "?") or "?"
            tp = getattr(e, "throughput_tok_s", 0) or 0
            inf_tp = getattr(e, "inference_tok_s", 0) or "N/A"
            score = composite_score(e)
            print(f"  {name:50s}  {tp:.0f} tok/s  inf={inf_tp}  score={score:.0f}")


if __name__ == "__main__":
    main()
