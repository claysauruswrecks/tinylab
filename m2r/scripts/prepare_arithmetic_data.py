"""Prepare arithmetic-progression training data in JSONL format.

Generates synthetic arithmetic sequences where each sequence is
(start + step * j) % 256 for j in [0, window), with start and step
uniformly sampled from [0, 256).

Output is JSONL with a single "text" column per line:
    {"text": "0 1 2 3 4 ..."}

Usage::

    python scripts/prepare_arithmetic_data.py --num-samples 16384 --window 256

Adapted from vendor/self_play_pretraining/datasets/src/scripts/prepare_arithmetic_benchmark.py
but outputs in our simpler JSONL format.
"""

import argparse
import json
from pathlib import Path

import numpy as np


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate arithmetic-progression training sequences as JSONL."
    )
    parser.add_argument(
        "--num-samples",
        type=int,
        default=8192,
        help="Number of sequences to generate (default: 8192)",
    )
    parser.add_argument(
        "--window",
        type=int,
        default=512,
        help="Sequence length in elements (default: 512)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="m2r/data/arithmetic.jsonl",
        help="Output JSONL path (default: m2r/data/arithmetic.jsonl)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=0,
        help="RNG seed for reproducibility (default: 0)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    rng = np.random.default_rng(args.seed)
    starts = rng.integers(0, 256, size=args.num_samples, dtype=np.int64)
    steps = rng.integers(0, 256, size=args.num_samples, dtype=np.int64)

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    print(
        f"Generating {args.num_samples} arithmetic sequences "
        f"(window={args.window}, seed={args.seed}) -> {out_path}",
        flush=True,
    )

    idx = np.arange(args.window, dtype=np.int64)

    with open(out_path, "w") as f:
        for i in range(args.num_samples):
            start = int(starts[i])
            step = int(steps[i])
            seq = ((start + step * idx) % 256).tolist()
            text = " ".join(str(x) for x in seq)
            f.write(json.dumps({"text": text}) + "\n")

    print(f"Wrote {args.num_samples} sequences to {out_path}", flush=True)


if __name__ == "__main__":
    main()
