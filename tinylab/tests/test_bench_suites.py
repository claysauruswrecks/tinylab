"""Tests for bench suites — verify they import and have correct structure.

Covers: bench_131k_context, bench_training_step, bench_logging_overhead,
bench_padding_overhead, bench_inference_latency, bench_tokenizer_throughput,
bench_dataloader, bench_mask_alignment.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def test_bench_131k_context_imports() -> None:
    """bench_131k_context module loads without error."""
    from tinylab.bench.suites import bench_131k_context  # noqa: F401
    assert hasattr(bench_131k_context, "bench_131k")
    assert hasattr(bench_131k_context, "main")


def test_bench_training_step_imports() -> None:
    """bench_training_step module loads without error."""
    from tinylab.bench.suites import bench_training_step  # noqa: F401
    assert hasattr(bench_training_step, "bench_training_step")
    assert hasattr(bench_training_step, "main")


def test_bench_logging_overhead_imports() -> None:
    """bench_logging_overhead module loads without error."""
    from tinylab.bench.suites import bench_logging_overhead  # noqa: F401
    assert hasattr(bench_logging_overhead, "bench_logging")
    assert hasattr(bench_logging_overhead, "main")


def test_bench_padding_overhead_imports() -> None:
    """bench_padding_overhead module loads without error."""
    from tinylab.bench.suites import bench_padding_overhead  # noqa: F401
    assert hasattr(bench_padding_overhead, "bench_padding")
    assert hasattr(bench_padding_overhead, "main")


def test_bench_inference_latency_imports() -> None:
    """bench_inference_latency module loads without error."""
    from tinylab.bench.suites import bench_inference_latency  # noqa: F401
    assert hasattr(bench_inference_latency, "bench_inference")
    assert hasattr(bench_inference_latency, "main")


def test_bench_tokenizer_throughput_imports() -> None:
    """bench_tokenizer_throughput module loads without error."""
    from tinylab.bench.suites import bench_tokenizer_throughput  # noqa: F401
    assert hasattr(bench_tokenizer_throughput, "bench_tokenizer_throughput")
    assert hasattr(bench_tokenizer_throughput, "main")


def test_bench_dataloader_imports() -> None:
    """bench_dataloader module loads without error."""
    from tinylab.bench.suites import bench_dataloader  # noqa: F401
    assert hasattr(bench_dataloader, "bench_dataloader")
    assert hasattr(bench_dataloader, "main")


def test_bench_mask_alignment_imports() -> None:
    """bench_mask_alignment module loads without error."""
    from tinylab.bench.suites import bench_mask_alignment  # noqa: F401
    assert hasattr(bench_mask_alignment, "bench_mask_alignment")
    assert hasattr(bench_mask_alignment, "main")
