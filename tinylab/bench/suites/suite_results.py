"""Typed result structs for all 20 benchmark suites.

Each struct uses __slots__ (via frozen dataclass) for memory efficiency.
Each struct has .get(key) for backward compatibility with grid.py consumers.
Each struct has .to_dict() iterating __slots__ for CSV export.

All structs are frozen=True — mutations only via constructor kwargs.
"""

from __future__ import annotations

from dataclasses import dataclass, fields
from .bench_all_families_struct import BenchSeqResult
from typing import Any


# ---------------------------------------------------------------------------
# Suite 1: grid_bench — list of row dicts
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class GridBenchRow:
    """Single CSV row from the v0 vs v1 grid benchmark."""

    model: str
    seq_len: int
    batch_size: int
    forward_ms: float
    forward_backward_ms: float
    loss: float
    throughput_fwd_tok_s: float
    throughput_train_tok_s: float
    lps: float
    params: int

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 1: grid_bench — list of rows (wrapper)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class GridBenchResult:
    """Result from the grid benchmark (list of row dicts)."""

    rows: list[GridBenchRow] = None  # type: ignore[assignment]

    def __post_init__(self):
        if self.rows is None:
            object.__setattr__(self, "rows", [])

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 2: certification — per-tokenizer result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class CertificationResult:
    """Result for a single tokenizer in the certification benchmark."""

    status: str
    first_loss: float | None = None
    last_loss: float | None = None
    avg_loss: float | None = None
    min_loss: float | None = None
    max_loss: float | None = None
    loss_trend: float = 0.0
    steps: int = 0
    total_tokens: int = 0
    training_tps: float = 0.0
    total_time_s: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 3: bpe_vulnerability — report dict (keys from BpeVulnerabilityAnalyzer)
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class BpeVulnerabilityReport:
    """Report from BPE vulnerability analysis."""

    token_inflation_ratio: float | None = None
    boundary_split_score: float | None = None
    vocabulary_collision_score: float | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 5: training_methods — per-trainer result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class TrainingMethodResult:
    """Result from a single training method test."""

    status: str
    traces_generated: int | None = None
    traces_pruned: int | None = None
    final_loss: float | None = None
    loss: float | None = None
    mean_reward: float | None = None
    num_traces: int | None = None
    kl_penalty: float | None = None
    final_mean: float | None = None
    final_std: float | None = None
    count: int | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 6: optimization_features — per-feature result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class OptimizationFeatureResult:
    """Result from a single optimization feature test."""

    feature: str | None = None
    status: str | None = None
    grads_identical: bool | None = None
    loss_normal: float | None = None
    loss_ckpt: float | None = None
    d_ff: int | None = None
    d_model: int | None = None
    rope_window: int | None = None
    seq_len: int | None = None
    mode: str | None = None
    min_r: int | None = None
    max_r: int | None = None
    actual_r: int | None = None
    loss_fp32: float | None = None
    loss_bf16: float | None = None
    diff: float | None = None
    loss: float | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 4: model_architecture — per-model result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ModelArchitectureResult:
    """Result from a single model architecture test."""

    model: str = ""
    losses: list[float] = None  # type: ignore[assignment]
    avg_loss: float | None = None
    error: str = ""
    status: str = "pass"

    def __post_init__(self):
        if self.losses is None:
            object.__setattr__(self, "losses", [])

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 7: loss_functions — per-loss-type result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class LossFunctionResult:
    """Result from a loss function comparison."""

    cross_entropy_loss: float | None = None
    adaptive_softmax_loss: float | None = None
    n_clusters: int | None = None
    loss_diff: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 8: elicitation — per-step result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ElicitationResult:
    """Result from the elicitation playbook."""

    tracer_status: str | None = None
    trace_count: int | None = None
    filter_status: str | None = None
    total_traces: int | None = None
    filtered_count: int | None = None
    mean_score: float | None = None
    retrain_status: str | None = None
    epochs: int | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 9: moe_routing
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class MoERoutingResult:
    """Result from the MoE routing benchmark."""

    n_experts: int = 0
    d_model: int = 0
    moe_output_match: bool = False
    router_weights_shape: list[int] | None = None
    load_loss: float = 0.0
    train_losses: list[float] | None = None
    status: str = "pass"

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 10: loop_block
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class LoopBlockResult:
    """Result from the LoopBlock benchmark."""

    d_model: int = 0
    output_match: bool = False
    depths_tested: list[str] | None = None
    status: str = "pass"

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 11: v2_hybrid — per-model result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class V2HybridModelResult:
    """Result from a single V2/Hybrid model test."""

    d_model: int = 0
    n_layers: int = 0
    n_swa: int | None = None
    n_lin: int | None = None
    body_output_shape: list[int] | None = None
    logits_shape: list[int] | None = None
    loss: float | None = None
    status: str = "pass"

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 12: precision_scan — per-precision result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class PrecisionScanResult:
    """Result from a precision scan across fp32/bf16/fp16."""

    precisions_tested: list[str] | None = None
    fp32: dict[str, Any] | None = None
    bf16: dict[str, Any] | None = None
    fp16: dict[str, Any] | None = None
    status: str = "pass"

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 13: speed_benchmark — per-layer-count result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class SpeedBenchmarkResult:
    """Result from a single speed benchmark run."""

    d_model: int = 0
    steps: int = 0
    speed_n1_fwd_ms: float | None = None
    speed_n1_fb_ms: float | None = None
    speed_n2_fwd_ms: float | None = None
    speed_n2_fb_ms: float | None = None
    speed_n3_fwd_ms: float | None = None
    speed_n3_fb_ms: float | None = None
    status: str = "pass"

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 14: component_benchmarks — per-component timing result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ComponentBenchResult:
    """Result from component benchmarks."""

    swa_block_forward_ms: float | None = None
    lin_block_forward_ms: float | None = None
    glu_mlp_forward_ms: float | None = None
    rmsnorm_forward_ms: float | None = None
    scalar_rmsnorm_forward_ms: float | None = None
    status: str = "pass"

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 15: data_pipeline
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class DataPipelineResult:
    """Result from the data pipeline benchmark."""

    byte_tokenizer_tokens: int = 0
    closed_vocab_size: int = 0
    closed_vocab_tokens: int = 0
    cache_last_dim: list[int] | None = None
    cache_all_dim: list[int] | None = None
    status: str = "pass"

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 16: component — per-component result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ComponentResult:
    """Result from component benchmarks scored with canonical pareto_score."""

    # Component 1: BottleneckFFN
    bottleneck_ffn_forward_ms: float | None = None
    bottleneck_ffn_loss: float | None = None
    bottleneck_ffn_error: str | None = None
    # Component 2: QKNorm
    qk_norm_forward_ms: float | None = None
    qk_norm_loss: float | None = None
    qk_norm_error: str | None = None
    # Component 3: CastedLinear
    casted_linear_forward_ms: float | None = None
    casted_linear_loss: float | None = None
    casted_linear_error: str | None = None
    # Component 4: VectorizedLinearAttention
    vectorized_linear_attn_forward_ms: float | None = None
    vectorized_linear_attn_loss: float | None = None
    vectorized_linear_attn_error: str | None = None
    # Component 5: BandedSlidingWindowAttention
    banded_swa_forward_ms: float | None = None
    banded_swa_loss: float | None = None
    banded_swa_error: str | None = None
    # Component 6: SpectralNormedLinear
    spectral_normed_linear_forward_ms: float | None = None
    spectral_normed_linear_loss: float | None = None
    spectral_normed_linear_error: str | None = None
    # Component 7: ScalarRMSNorm
    scalar_rmsnorm_forward_ms: float | None = None
    scalar_rmsnorm_loss: float | None = None
    scalar_rmsnorm_error: str | None = None
    # Component 8: PoolAttention
    pool_attention_forward_ms: float | None = None
    pool_attention_loss: float | None = None
    pool_attention_error: str | None = None
    # Component 9: MoRRouter
    mor_router_forward_ms: float | None = None
    mor_router_loss: float | None = None
    mor_router_error: str | None = None
    # Component 10: LoopBlock
    loop_block_forward_ms: float | None = None
    loop_block_loss: float | None = None
    loop_block_error: str | None = None
    # Component 11: AdaptiveSoftmaxHead
    adaptive_softmax_head_forward_ms: float | None = None
    adaptive_softmax_head_loss: float | None = None
    adaptive_softmax_head_error: str | None = None
    # Component 12: LinearAttentionBlock
    linear_attention_block_forward_ms: float | None = None
    linear_attention_block_loss: float | None = None
    linear_attention_block_error: str | None = None
    # Component 13: RMSNorm
    rmsnorm_forward_ms: float | None = None
    rmsnorm_loss: float | None = None
    rmsnorm_error: str | None = None
    # Component 14: YaRN RoPE
    yarn_rope_forward_ms: float | None = None
    yarn_rope_loss: float | None = None
    yarn_rope_error: str | None = None
    # Component 14b: rope_window
    rope_window_forward_ms: float | None = None
    rope_window_loss: float | None = None
    rope_window_error: str | None = None
    # Component 15: NoPEAttention
    nope_attention_forward_ms: float | None = None
    nope_attention_loss: float | None = None
    nope_attention_error: str | None = None
    # Component 16: GLU-MLP
    glu_mlp_forward_ms: float | None = None
    glu_mlp_loss: float | None = None
    glu_mlp_error: str | None = None
    # Component 17: MoE-MLP
    moe_mlp_forward_ms: float | None = None
    moe_mlp_loss: float | None = None
    moe_mlp_error: str | None = None
    # Axis metrics
    axis_tok_s: dict[str, float] | None = None
    axis_loss_step: dict[str, float] | None = None
    axis_l3_cache_mb: dict[str, float] | None = None
    axis_tps_lps: dict[str, float] | None = None
    # Suite-level metrics
    pareto_scores: dict[str, float] | None = None
    component_count: int = 0
    status: str = "pass"

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 17: composed_models — per-model result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class ComposedModelResult:
    """Result from a single composed model test."""

    status: str = "pass"
    n_params: int = 0
    forward_ms: float = 0.0
    backward_ms: float = 0.0
    loss: float | None = None
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 18: training_grid — per-config result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class TrainingGridConfigResult:
    """Result from a single training grid config."""

    status: str = "pass"
    n_params: int = 0
    initial_loss: float | None = None
    final_loss: float | None = None
    loss_log: list[float] | None = None
    steps_completed: int = 0
    wall_time: float = 0.0
    tok_s: float = 0.0
    error: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 18: training_grid — full grid result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class TrainingGridResult:
    """Result from the full training grid (dict keyed by config name)."""

    results: dict[str, TrainingGridConfigResult] = None  # type: ignore[assignment]
    status: str = "pass"

    def __post_init__(self):
        if self.results is None:
            object.__setattr__(self, "results", {})

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Suite 19: bench_all_families — per-family result
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class BenchAllFamilyResult:
    """Result from a single model family benchmark."""

    family: str = ""
    d_model: int = 0
    n_layers: int = 0
    status: str = "ok"
    model_type: str | None = None
    error: str | None = None
    seq_results: dict[str, BenchSeqResult] | None = None

    def to_dict(self) -> dict[str, Any]:
        return {f.name: getattr(self, f.name) for f in fields(self)}

    def get(self, key: str, default: Any = None) -> Any:
        return getattr(self, key, default)


# ---------------------------------------------------------------------------
# Export map for convenient imports in suite files
# ---------------------------------------------------------------------------

STRUCT_MAP: dict[str, type] = {
    "grid_bench": GridBenchResult,
    "certification": CertificationResult,
    "bpe_vulnerability": BpeVulnerabilityReport,
    "training_methods": TrainingMethodResult,
    "optimization_features": OptimizationFeatureResult,
    "model_architecture": ModelArchitectureResult,
    "loss_functions": LossFunctionResult,
    "elicitation": ElicitationResult,
    "moe_routing": MoERoutingResult,
    "loop_block": LoopBlockResult,
    "v2_hybrid": V2HybridModelResult,
    "precision_scan": PrecisionScanResult,
    "speed_benchmark": SpeedBenchmarkResult,
    "component_benchmarks": ComponentBenchResult,
    "data_pipeline": DataPipelineResult,
    "component": ComponentResult,
    "composed_models": ComposedModelResult,
    "training_grid": TrainingGridResult,
    "bench_all_families": BenchAllFamilyResult,
}
