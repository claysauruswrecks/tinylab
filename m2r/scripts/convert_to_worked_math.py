#!/usr/bin/env python3
"""Convert synthetic text data to worked-solution format for TPT training.

Reads raw synthetic sentences and augments them with reasoning prefixes,
producing worked-solution JSONL for chain-of-thought bootstrapping.

Usage:
    python -m m2r.scripts.convert_to_worked_math \
        --input synthetic_data.txt \
        --output synthetic_worked.jsonl \
        --pct-worked 0.5

Output format (per line):
    {"text": "Sentence: {original} Analysis: [N] tokens. This is a grammatical statement about {topic}. Answer: {original}"}
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path


# Simple word-to-topic mapping for pattern diversity
_TOPIC_MAP = {
    "river": "a river",
    "mountain": "a mountain",
    "ocean": "an ocean",
    "sky": "the sky",
    "cloud": "a cloud",
    "moon": "a moon",
    "sun": "the sun",
    "wind": "the wind",
    "forest": "a forest",
    "desert": "a desert",
}


def _guess_topic(text: str) -> str:
    """Pick the first recognized entity from a sentence."""
    lower = text.lower()
    for keyword, topic in _TOPIC_MAP.items():
        if keyword in lower:
            return topic
    return "its subject"


def _make_worked(text: str, rng: random.Random) -> str:
    """Wrap a raw sentence into a worked-solution format."""
    tokens = text.split()
    token_count = len(tokens)
    topic = _guess_topic(text)
    return (
        f"Sentence: {text} "
        f"Analysis: {token_count} tokens. "
        f"This is a grammatical statement about {topic}. "
        f"Answer: {text}"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert synthetic text data to worked-solution format."
    )
    parser.add_argument(
        "--input",
        type=str,
        default="synthetic_data.txt",
        help="Path to input JSONL text file (default: synthetic_data.txt)",
    )
    parser.add_argument(
        "--output",
        type=str,
        default="synthetic_worked.jsonl",
        help="Path to worked-output JSONL file (default: synthetic_worked.jsonl)",
    )
    parser.add_argument(
        "--output-raw",
        type=str,
        default=None,
        help="Path to raw-copy JSONL file (default: synthetic_raw.jsonl)",
    )
    parser.add_argument(
        "--pct-worked",
        type=float,
        default=0.5,
        help="Fraction of data to convert to worked format (default: 0.5)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility (default: 42)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    output_path = Path(args.output)
    output_raw_path = Path(args.output_raw or "synthetic_raw.jsonl")

    if not input_path.exists():
        print(f"ERROR: input file not found: {input_path}", file=sys.stderr)
        sys.exit(1)

    rng = random.Random(args.seed)

    # Read all lines
    lines = [line.rstrip("\n\r") for line in input_path.read_text().splitlines() if line.strip()]
    total = len(lines)
    n_worked = max(1, int(total * args.pct_worked))

    # Shuffle indices for random selection
    indices = list(range(total))
    rng.shuffle(indices)
    worked_set = set(indices[:n_worked])

    # Write raw copy (every line as {"text": ...})
    raw_records = [{"text": line.strip()} for line in lines]
    output_raw_path.write_text(
        "\n".join(json.dumps(r) for r in raw_records) + "\n"
    )
    print(f"[raw]    wrote {len(raw_records)} samples to {output_raw_path}")

    # Separate into worked vs not-worked
    worked_records = []
    not_worked_records = []

    for i, line in enumerate(lines):
        raw = {"text": line.strip()}
        if i in worked_set:
            worked_text = _make_worked(line.strip(), rng)
            worked_records.append({"text": worked_text})
        else:
            not_worked_records.append(raw)

    # Write worked file (all samples: worked + untouched raw)
    all_records = worked_records + not_worked_records
    output_path.write_text(
        "\n".join(json.dumps(r) for r in all_records) + "\n"
    )
    print(f"[worked] wrote {len(all_records)} total samples to {output_path}")
    print(f"         {len(worked_records)} worked + {len(not_worked_records)} raw")
    print(f"         worked fraction: {len(worked_records)/max(1,len(all_records)):.1%}")


if __name__ == "__main__":
    main()
