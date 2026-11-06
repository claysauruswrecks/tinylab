#!/usr/bin/env python
"""Elicitation playbook — full loop for reasoning capability elicitation.

Runs the systematic elicitation loop:
1. Tracer: generate short reasoning traces on a base dataset
2. Filter: score traces by quality/length/reward
3. Retrain: use filtered traces to train a refined model
4. Repeat: iterate the loop for N iterations

Usage::

    # From the repo root
    python -m tinylab.scripts.elicitation_playbook --model-type v0 --data-dir ./data --output-dir ./elicitation_out

    # Or directly
    python tinylab/scripts/elicitation_playbook.py \
        --model-type v0 \
        --data-dir ./data \
        --output-dir ./elicitation_out \
        --iterations 3 \
        --lr 1e-5
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import torch

from tinylab.config import ModelConfig
from tinylab.model.core import Model
from tinylab.model.rlt_model import RLTModel
from tinylab.data.tokenizer import UnicodeTokenizer
from tinylab.elicitation.tracer import generate_traces, Trace
from tinylab.elicitation.filter import filter_traces, save_filtered_traces
from tinylab.elicitation.retrain import retrain_model


def build_model(model_type: str, config: Optional[ModelConfig] = None) -> Any:
    """Build a model instance from type string and optional config.

    Args:
        model_type: Model type string ('v0', 'v1', 'coconut', 'lotus').
        config: Optional ModelConfig override.

    Returns:
        Model instance (RLTModel for 'v0'/'v1', core.Model for others).
    """
    if config is None:
        config = ModelConfig()

    if model_type in ("v0", "v1"):
        # RLTModel: encoder/decoder split
        encoder_layers = config.n_layers // 2
        decoder_layers = config.n_layers - encoder_layers
        model = RLTModel(
            config,
            encoder_layers=encoder_layers,
            decoder_layers=decoder_layers,
        )
    else:
        # core.Model with given layer_types
        model = Model(config)

    return model


def build_dataset(data_dir: str | Path, sample_size: int = 128) -> List[Dict[str, str]]:
    """Build a small dataset from the data directory.

    Looks for JSON/JSONL files with problem/answer pairs.
    Falls back to generating sample data if no files found.

    Args:
        data_dir: Path to the data directory.
        sample_size: Maximum number of samples to load.

    Returns:
        List of dicts with "problem" and "answer" keys.
    """
    data_dir = Path(data_dir)
    samples: List[Dict[str, str]] = []

    # Look for JSON/JSONL files
    for ext in ("*.json", "*.jsonl"):
        for filepath in data_dir.glob(ext):
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read().strip()
                    if not content:
                        continue
                    # Try JSON array first
                    try:
                        data = json.loads(content)
                        if isinstance(data, list):
                            for item in data[:sample_size]:
                                if "problem" in item and "answer" in item:
                                    samples.append(
                                        {
                                            "problem": item["problem"],
                                            "answer": item["answer"],
                                        }
                                    )
                    except json.JSONDecodeError:
                        # Try JSONL line-by-line
                        for line in content.split("\n"):
                            line = line.strip()
                            if not line:
                                continue
                            try:
                                item = json.loads(line)
                                if "problem" in item and "answer" in item:
                                    samples.append(
                                        {
                                            "problem": item["problem"],
                                            "answer": item["answer"],
                                        }
                                    )
                            except json.JSONDecodeError:
                                continue
            except (OSError, UnicodeDecodeError):
                continue

    # If no data found, generate synthetic samples
    if not samples:
        print(f"  No data found in {data_dir}, using synthetic dataset")
        samples = [
            {"problem": f"What is {i} + {j}?", "answer": str(i + j)} for i in range(1, 11) for j in range(1, 11)
        ][:sample_size]

    return samples[:sample_size]


def run_elicitation(
    data_dir: str | Path,
    model_type: str,
    output_dir: str | Path,
    n_iterations: int = 3,
    sample_size: int = 32,
    top_k: float = 0.2,
    lr: float = 1e-5,
    epochs: int = 3,
    batch_size: int = 4,
    max_new_tokens: int = 128,
    temperature: float = 0.7,
    device: str = "cpu",
) -> Dict[str, Any]:
    """Run the full elicitation loop.

    Args:
        data_dir: Path to training data directory.
        model_type: Model type string ('v0', 'v1', 'coconut', 'lotus').
        output_dir: Directory to save checkpoint files and filtered traces.
        n_iterations: Number of elicitation iterations.
        sample_size: Number of samples to use per iteration.
        top_k: Fraction of traces to keep after filtering.
        lr: Learning rate for retraining.
        epochs: Training epochs per iteration.
        batch_size: Training batch size.
        max_new_tokens: Max tokens per trace generation.
        temperature: Generation temperature.
        device: PyTorch device.

    Returns:
        Summary dict with per-iteration metrics.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    summary: Dict[str, Any] = {
        "model_type": model_type,
        "iterations": [],
    }

    # Initialize model and tokenizer
    print(f"Building {model_type} model...")
    model = build_model(model_type)

    tokenizer = UnicodeTokenizer()
    model.tokenizer = tokenizer  # Attach for retrain module

    # Build dataset (once, reused across iterations)
    print(f"Building dataset from {data_dir}...")
    dataset = build_dataset(data_dir, sample_size)
    print(f"  Loaded {len(dataset)} samples")

    all_traces_history: List[List[Trace]] = []

    for iteration in range(n_iterations):
        print(f"\n=== Elicitation Iteration {iteration + 1}/{n_iterations} ===")
        iter_start = time.time()

        # Phase 1: Tracer — generate traces on base dataset
        print(f"Phase 1: Tracer (generating {sample_size} traces)...")
        traces = generate_traces(
            model,
            dataset,
            sample_size=sample_size,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
        )
        print(f"  Generated {len(traces)} traces")

        if not traces:
            print("  No traces generated — skipping this iteration")
            summary["iterations"].append(
                {
                    "iteration": iteration + 1,
                    "status": "skipped_no_traces",
                    "duration": time.time() - iter_start,
                }
            )
            continue

        # Phase 2: Filter — score and select top traces
        print(f"Phase 2: Filter (keeping top {top_k * 100:.0f}% traces)...")
        filtered = filter_traces(traces, top_k=top_k)
        print(f"  Kept {len(filtered)} traces")

        # Save filtered traces as JSONL
        filtered_path = output_dir / f"filtered_traces_iter_{iteration + 1}.jsonl"
        save_filtered_traces(filtered, filtered_path)
        print(f"  Saved filtered traces to {filtered_path}")

        all_traces_history.append(filtered)

        # Phase 3: Retrain — train model on filtered traces
        print(f"Phase 3: Retrain ({epochs} epochs, lr={lr})...")
        model = retrain_model(
            model,
            filtered,
            output_dir,
            lr=lr,
            epochs=epochs,
            batch_size=batch_size,
            device=device,
        )

        # Save combined checkpoint
        ckpt_path = output_dir / f"elicitation_iter_{iteration + 1}.pt"
        torch.save(model.state_dict(), ckpt_path)
        print(f"  Saved checkpoint to {ckpt_path}")

        iter_duration = time.time() - iter_start

        # Compute iteration metrics
        scores = [t.score for t in filtered]
        summary["iterations"].append(
            {
                "iteration": iteration + 1,
                "traces_generated": len(traces),
                "traces_filtered": len(filtered),
                "mean_score": sum(scores) / len(scores) if scores else 0.0,
                "max_score": max(scores) if scores else 0.0,
                "duration": iter_duration,
                "status": "completed",
            }
        )

        print(f"  Iteration complete ({iter_duration:.1f}s)")

    summary["total_traces_collected"] = sum(
        s["traces_filtered"] for s in summary["iterations"] if s.get("status") == "completed"
    )
    summary["output_dir"] = str(output_dir)

    # Save summary JSON
    summary_path = output_dir / "elicitation_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"\nSummary saved to {summary_path}")

    return summary


def parse_args(args=None):
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description="Elicitation playbook for reasoning capability amplification",
    )
    parser.add_argument(
        "--data-dir",
        type=str,
        default="./data",
        help="Path to training data directory",
    )
    parser.add_argument(
        "--model-type",
        type=str,
        default="v0",
        choices=["v0", "v1", "coconut", "lotus"],
        help="Model type to use",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="./elicitation_out",
        help="Directory to save checkpoints and filtered traces",
    )
    parser.add_argument(
        "--iterations",
        type=int,
        default=3,
        help="Number of elicitation iterations",
    )
    parser.add_argument(
        "--sample-size",
        type=int,
        default=32,
        help="Number of samples to use per iteration",
    )
    parser.add_argument(
        "--top-k",
        type=float,
        default=0.2,
        help="Fraction of traces to keep after filtering",
    )
    parser.add_argument(
        "--lr",
        type=float,
        default=1e-5,
        help="Learning rate for retraining",
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=3,
        help="Training epochs per iteration",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=4,
        help="Training batch size",
    )
    parser.add_argument(
        "--max-new-tokens",
        type=int,
        default=128,
        help="Max tokens per trace generation",
    )
    parser.add_argument(
        "--temperature",
        type=float,
        default=0.7,
        help="Generation temperature",
    )
    parser.add_argument(
        "--device",
        type=str,
        default="cpu",
        help="PyTorch device",
    )
    return parser.parse_args(args)


def main(args=None):
    """Main entry point for the elicitation playbook."""
    parsed = parse_args(args)

    print("=" * 60)
    print("Elicitation Playbook — Reasoning Capability Amplification")
    print("=" * 60)

    summary = run_elicitation(
        data_dir=parsed.data_dir,
        model_type=parsed.model_type,
        output_dir=parsed.output_dir,
        n_iterations=parsed.iterations,
        sample_size=parsed.sample_size,
        top_k=parsed.top_k,
        lr=parsed.lr,
        epochs=parsed.epochs,
        batch_size=parsed.batch_size,
        max_new_tokens=parsed.max_new_tokens,
        temperature=parsed.temperature,
        device=parsed.device,
    )

    # Print summary
    print("\n" + "=" * 60)
    print("Elicitation Summary")
    print("=" * 60)
    for it in summary["iterations"]:
        print(
            f"  Iteration {it['iteration']}: "
            f"{it.get('traces_filtered', 0)} traces, "
            f"mean_score={it.get('mean_score', 0):.4f}, "
            f"status={it.get('status', 'unknown')}"
        )
    print(f"  Total traces collected: {summary['total_traces_collected']}")
    print(f"  Output directory: {summary['output_dir']}")

    return summary


if __name__ == "__main__":
    main()
