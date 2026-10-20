"""Structured metrics dataclass for M2R training results.

Provides ``FinalMetrics`` as a typed 42-field dataclass counterpart to the
bare ``dict`` previously constructed in ``loop.py``.
"""

from __future__ import annotations

from dataclasses import dataclass, fields
from typing import Any


@dataclass
class FinalMetrics:
    """42-field metrics struct matching the loop.py metrics dict exactly."""

    run_slug: str = ""
    status: str = ""
    throughput_tok_s: float = 0.0
    loss: float = 0.0
    params: int = 0
    trainable_params: int = 0
    l3_mb: float = 0.0
    efficiency_ratio: float = 0.0
    duration_s: float = 0.0
    tokens_seen: int = 0
    steps: int = 0
    best_val_loss: float | None = None
    timestamp: str = ""
    run_name: str = ""
    ckpt_slug: str = ""
    model: str = ""
    tokenizer_type: str = ""
    d_model: int = 0
    n_layers: int = 0
    layer_types: list[str] = None  # type: ignore[assignment]
    window: int = 0
    d_ff: int = 0
    d_state: int = 0
    act: str = ""
    lr: float = 0.0
    warmup: int = 0
    weight_decay: float = 0.0
    grad_clip: float = 0.0
    seq_len: int = 0
    tokens_per_step: int = 0
    total_tokens: int = 0
    dtype: str = ""
    use_checkpointing: bool = False
    compile: bool = False
    num_epochs: int | None = None
    data_source: str = ""
    data_file: str = ""
    dataset_name: str = ""
    dataset_config: str = ""
    inference_latency_s: float | None = None
    inference_tok_s: float | None = None
    inference_actual_gen_count: int | None = None

    def __post_init__(self) -> None:
        if self.layer_types is None:
            self.layer_types = []

    def to_dict(self) -> dict[str, Any]:
        """Return a dict with the same keys/values as the original metrics dict."""
        return {k: v for k, v in vars(self).items()}

    @property
    def field_count(self) -> int:
        """Number of fields (42)."""
        return len(fields(self))
