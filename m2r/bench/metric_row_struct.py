"""Typed struct for grid metrics rows.

Used by ``bench/select_fastest.py`` to replace bare ``dict[str, Any]``
when loading and filtering grid benchmark results.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True, slots=True)
class GridMetricRow:
    """A single row from grid_metrics.jsonl.

    Each field maps to a key in the JSON output from ``_write_metrics()``.
    All fields are optional (``None`` means the key was absent from the JSON).
    """

    # Core
    name: str = ""
    run_slug: str = ""
    status: str = ""

    # Throughput & performance
    throughput_tok_s: float | None = None
    efficiency_ratio: float | None = None
    duration_s: float | None = None

    # Loss
    loss: float | None = None

    # Model size
    params: int | None = None
    trainable_params: int | None = None

    # Memory
    l3_mb: float | None = None

    # Training progress
    tokens_seen: int | None = None
    steps: int | None = None
    best_val_loss: float | None = None

    # Timestamps & metadata
    timestamp: str = ""
    run_name: str = ""
    ckpt_slug: str = ""

    # Model architecture
    model: str = ""
    tokenizer_type: str = ""
    d_model: int | None = None
    n_layers: int | None = None
    layer_types: list[str] | None = None
    window: int | None = None
    d_ff: int | None = None
    d_state: int | None = None
    act: str = ""

    # Optimizer
    lr: float | None = None
    warmup: int | None = None
    weight_decay: float | None = None
    grad_clip: float | None = None

    # Data
    seq_len: int | None = None
    tokens_per_step: int | None = None
    total_tokens: int | None = None
    dtype: str = ""
    use_checkpointing: bool | None = None
    compile: bool | None = None

    # Epochs
    num_epochs: int | None = None

    # Data source
    data_source: str = ""
    data_file: str = ""
    dataset_name: str = ""
    dataset_config: str = ""

    # Inference
    inference_latency_s: float | None = None
    inference_tok_s: float | None = None
    inference_actual_gen_count: int | None = None

    @classmethod
    def from_dict(cls, d: dict[str, Any]) -> GridMetricRow:
        """Construct from a JSON-loaded dict (from grid_metrics.jsonl)."""
        return cls(
            name=d.get("name", ""),
            run_slug=d.get("run_slug", ""),
            status=d.get("status", ""),
            throughput_tok_s=d.get("throughput_tok_s"),
            efficiency_ratio=d.get("efficiency_ratio"),
            duration_s=d.get("duration_s"),
            loss=d.get("loss"),
            params=d.get("params"),
            trainable_params=d.get("trainable_params"),
            l3_mb=d.get("l3_mb"),
            tokens_seen=d.get("tokens_seen"),
            steps=d.get("steps"),
            best_val_loss=d.get("best_val_loss"),
            timestamp=d.get("timestamp", ""),
            run_name=d.get("run_name", ""),
            ckpt_slug=d.get("ckpt_slug", ""),
            model=d.get("model", ""),
            tokenizer_type=d.get("tokenizer_type", ""),
            d_model=d.get("d_model"),
            n_layers=d.get("n_layers"),
            layer_types=d.get("layer_types"),
            window=d.get("window"),
            d_ff=d.get("d_ff"),
            d_state=d.get("d_state"),
            act=d.get("act", ""),
            lr=d.get("lr"),
            warmup=d.get("warmup"),
            weight_decay=d.get("weight_decay"),
            grad_clip=d.get("grad_clip"),
            seq_len=d.get("seq_len"),
            tokens_per_step=d.get("tokens_per_step"),
            total_tokens=d.get("total_tokens"),
            dtype=d.get("dtype", ""),
            use_checkpointing=d.get("use_checkpointing"),
            compile=d.get("compile"),
            num_epochs=d.get("num_epochs"),
            data_source=d.get("data_source", ""),
            data_file=d.get("data_file", ""),
            dataset_name=d.get("dataset_name", ""),
            dataset_config=d.get("dataset_config", ""),
            inference_latency_s=d.get("inference_latency_s"),
            inference_tok_s=d.get("inference_tok_s"),
            inference_actual_gen_count=d.get("inference_actual_gen_count"),
        )

    def to_dict(self) -> dict[str, Any]:
        """Convert back to plain dict (for YAML export)."""
        return {k: getattr(self, k) for k in self.__slots__ if getattr(self, k) is not None}
