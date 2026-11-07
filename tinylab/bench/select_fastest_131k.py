"""Select fastest 131k context model with global token effects per family.

Reads JSONL output from bench_all_families and filters by:
  - n_layers >= 6
  - inference_tok_s >= 50 (inference throughput threshold)
  - backward_tok_s >= 1000 ONLY if backward was measured (seq_len <= 64k)

Selects the fastest config per family by forward tok_s.

Note: Backward pass is skipped for seq_len > 64k on CPU due to PyTorch
autograd hanging (uninterruptible sleep). Selection criteria relaxes the
training throughput requirement when backward is not available.

Usage:
    PYTHONPATH=. uv run python -m tinylab.bench.select_fastest_131k [run_dir]
"""

import json
import sys
from pathlib import Path

# CPU-appropriate thresholds. Change to 50000 for GPU hardware.
TRAIN_TOK_S_THRESHOLD = 1000
INF_TOK_S_THRESHOLD = 50
MIN_LAYERS = 6


def select_fastest(run_dir: str) -> dict:
    """Read JSONL results and select fastest per family."""
    run_path = Path(run_dir)
    latest = run_path / "latest"
    if latest.is_symlink():
        jsonl_path = latest.resolve() / "all_families.jsonl"
    elif (run_path / "all_families.jsonl").exists():
        jsonl_path = run_path / "all_families.jsonl"
    else:
        # Try to find the latest run directory
        runs = sorted(run_path.glob("*/all_families.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True)
        jsonl_path = runs[0] if runs else None

    if jsonl_path is None or not jsonl_path.exists():
        print(f"Error: no all_families.jsonl found in {run_dir}", file=sys.stderr)
        return {}

    results = {}
    with open(jsonl_path) as f:
        for line in f:
            data = json.loads(line)
            family = data["family"]
            if family not in results:
                results[family] = []

            for key, seq_result in data.get("seq_results", {}).items():
                n_layers = seq_result.get("n_layers", 0)
                bwd_tok_s = seq_result.get("backward_tok_s", 0)
                inf_tok_s = seq_result.get("inference_tok_s", 0)
                tok_s = seq_result.get("tok_s", 0)
                seq_len = seq_result.get("seq_len", 0)

                # Skip if too few layers
                if n_layers < MIN_LAYERS:
                    continue

                # Skip if inference is too slow
                if inf_tok_s < INF_TOK_S_THRESHOLD:
                    continue

                # Training throughput threshold only applies when backward was measured
                # (seq_len <= 64k). For longer sequences, backward is skipped.
                if bwd_tok_s > 0 and bwd_tok_s < TRAIN_TOK_S_THRESHOLD:
                    continue

                results[family].append({
                    "config": key,
                    "tok_s": tok_s,
                    "backward_tok_s": bwd_tok_s,
                    "inference_tok_s": inf_tok_s,
                    "seq_len": seq_len,
                    "d_model": seq_result.get("d_model"),
                    "n_layers": n_layers,
                })

    # Select fastest per family
    selections = {}
    for family, configs in results.items():
        if configs:
            best = max(configs, key=lambda c: c["tok_s"])
            selections[family] = best

    return selections


if __name__ == "__main__":
    run_dir = sys.argv[1] if len(sys.argv) > 1 else "bench"
    selections = select_fastest(run_dir)

    if not selections:
        print(f"No models meet criteria (>= {MIN_LAYERS} layers, >= {INF_TOK_S_THRESHOLD} tok/s inference)")
        sys.exit(1)

    print(f"\n{'Family':30s} {'tok_s':>10s} {'bwd_tok_s':>12s} {'inf_tok_s':>10s} {'seq':>10s} {'d':>6s} {'l':>4s}")
    print("-" * 90)
    for family, sel in sorted(selections.items()):
        bwd_str = f"{sel['backward_tok_s']:12.1f}" if sel['backward_tok_s'] > 0 else "skipped"
        print(f"{family:30s} {sel['tok_s']:10.1f} {bwd_str:>12} {sel['inference_tok_s']:10.1f} {sel['seq_len']:10} {sel['d_model']:6} {sel['n_layers']:4}")

    total = len(selections)
    print(f"\n{total} families meet criteria (>= {MIN_LAYERS} layers, >= {INF_TOK_S_THRESHOLD} tok/s inference)")
    print("Note: backward_tok_s=0 means backward was skipped (seq_len > 64k)")
