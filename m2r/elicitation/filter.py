"""Filter — score and select top reasoning traces.

Filters a list of traces by combining length, vocabulary diversity,
repetition penalty, and coherence into a single quality score, then
keeps the top-k fraction.

Filtered traces are saved as JSONL with input/output/score fields.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, List, Tuple

from .tracer import Trace, compute_trace_score


def filter_traces(
    traces: List[Trace],
    top_k: float = 0.2,
    min_score: float = 0.0,
) -> List[Trace]:
    """Filter traces, keeping the top-k fraction by quality score.

    Sorts all traces by score (descending), then keeps the top fraction
    whose scores are also above ``min_score``.

    Args:
        traces: List of Trace objects with scores.
        top_k: Fraction of traces to keep (e.g. 0.2 = top 20%).
        min_score: Minimum score threshold; traces below this are dropped.

    Returns:
        Filtered list of Trace objects, sorted by score descending.

    Raises:
        ValueError: If ``traces`` is empty.
    """
    if not traces:
        raise ValueError("filter_traces called with an empty trace list")

    # Sort by score descending
    sorted_traces = sorted(traces, key=lambda t: t.score, reverse=True)

    # Keep top_k fraction
    keep_count = max(1, int(len(sorted_traces) * top_k))
    filtered = sorted_traces[:keep_count]

    # Apply min_score filter
    filtered = [t for t in filtered if t.score >= min_score]

    return filtered


def score_traces(
    traces: List[Trace],
) -> List[Tuple[str, str, float]]:
    """Return scores for all traces as (input, output, score) tuples.

    This is a convenience function that recomputes scores from raw
    output text, useful for logging or when you need the raw data
    back.

    Args:
        traces: List of Trace objects (scores are already set).

    Returns:
        List of (input_text, output_text, score) tuples.
    """
    return [(t.input_text, t.output_text, t.score) for t in traces]


def save_filtered_traces(
    traces: List[Trace],
    output_path: str | Path,
) -> Path:
    """Save filtered traces to a JSONL file.

    Each line is a JSON object with keys: input, output, score.

    Args:
        traces: List of Trace objects to save.
        output_path: File path for the JSONL output.

    Returns:
        The output path that was written.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        for trace in traces:
            record = {
                "input": trace.input_text,
                "output": trace.output_text,
                "score": round(trace.score, 6),
            }
            f.write(json.dumps(record, ensure_ascii=False) + "\n")

    return output_path


def load_filtered_traces(
    input_path: str | Path,
) -> List[Trace]:
    """Load traces from a JSONL file.

    Args:
        input_path: Path to a JSONL file with input/output/score fields.

    Returns:
        List of Trace objects.
    """
    input_path = Path(input_path)
    traces: List[Trace] = []

    with open(input_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            record = json.loads(line)
            traces.append(Trace(
                input_text=record.get("input", ""),
                output_text=record.get("output", ""),
                score=float(record.get("score", 0.0)),
            ))

    return traces


def get_quality_summary(traces: List[Trace]) -> dict[str, Any]:
    """Compute a summary of trace quality statistics.

    Args:
        traces: List of Trace objects to summarise.

    Returns:
        Dict with keys: count, mean_score, min_score, max_score,
        avg_length, avg_diversity.
    """
    if not traces:
        return {
            "count": 0,
            "mean_score": 0.0,
            "min_score": 0.0,
            "max_score": 0.0,
            "avg_length": 0.0,
            "avg_diversity": 0.0,
        }

    scores = [t.score for t in traces]
    lengths = [len(t.output_text) for t in traces]
    diversities = [compute_trace_score(t.output_text) for t in traces]

    return {
        "count": len(traces),
        "mean_score": sum(scores) / len(scores),
        "min_score": min(scores),
        "max_score": max(scores),
        "avg_length": sum(lengths) / len(lengths),
        "avg_diversity": sum(diversities) / len(diversities),
    }
