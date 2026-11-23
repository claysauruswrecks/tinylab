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
    n_rounds: int = 0
    n_experts: int = 0
    route_stat: str = ""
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
    inference_pp_latency: float | None = None
    inference_tok_s: float | None = None
    inference_actual_gen_count: int | None = None
    throughput_samples: list[dict[str, float]] = None  # type: ignore[assignment]
    batch_prep_elapsed_total: float = 0.0
    wall_tok_s: float = 0.0
    # Composition-specific flags
    mol_enabled: bool = False
    mol_d_thin: int = 0
    mol_n_blocks: int = 0
    mol_k_active: int = 0
    mol_n_shared: int = 0
    spark_density: float = 1.0
    hapax: bool = False
    hapax_window: int = 0
    lookup_ffn: bool = False
    logo: bool = False
    logo_pool_ratio: int = 0
    venom_sparsity: float = 0.0
    stochastic_act: bool = False
    stochastic_sparsity: float = 0.0
    wasi_rank: int = 0
    n_shared: int = 0
    unlikelihood_alpha: float = 0.0
    unlikelihood_level: str = ""
    unlikelihood_window: int = 0
    gating_type: str = ""
    imitation_lambda: float = 0.0
    imitation_use_hidden_mse: bool = False
    sample_softmax: bool = False
    re_inject: bool = True
    adaptive_softmax: bool = False
    depth_scale: float = 1.0

    def __post_init__(self) -> None:
        if self.layer_types is None:
            self.layer_types = []
        if self.throughput_samples is None:
            self.throughput_samples = []

    def to_dict(self) -> dict[str, Any]:
        """Return a dict with the same keys/values as the original metrics dict.

        Excludes default-zero fields to keep the JSON compact.
        """
        d = vars(self)
        zero_defaults = {
            "throughput_tok_s": 0.0,
            "inference_tok_s": 0.0,
            "inference_seq_len_s": 0.0,
            "inference_tokens": 0,
            "params": 0,
            "loss": 0.0,
            "eval_loss": 0.0,
            "eval_acc": 0.0,
            "eval_tokens": 0,
            "eval_steps": 0,
            "eval_count": 0,
            "layer_types": [],
            "moe_info": {},
            "inference_metrics": {},
            "training_metrics": {},
        }
        return {k: v for k, v in d.items() if v != zero_defaults.get(k)}

    @property
    def field_count(self) -> int:
        """Number of fields (42)."""
        return len(fields(self))
