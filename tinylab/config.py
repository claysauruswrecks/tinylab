"""Configuration for M2R v0 architecture.

Matches the deployed model at github.com/greg/tiny-moe-reasoning (tinylab.model.torch_model).
Reference: training_config.yaml + config.json from gdiamos/amx-reasoning-v1-instruct.

Key v0 defaults (deployed AMX spec):
  d_model=256, n_layers=6, layer_types=[lin, swa, swa, lin, swa, lin]
  q_heads=2, d_head=32, kv_heads=1, window=256, d_state=32
  d_ff=640, vocab_size=16384, readout=tied
  act=gelu, rope_base=10000.0, rms_eps=1e-6
  Total stored params: 7,492,448
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from pydantic import BaseModel, ConfigDict

import yaml


@dataclass(init=False)
class ModelConfig(BaseModel):
    """M2R v0 model configuration.

    Every run records a fully-resolved config so that changing a default
    later cannot silently reinterpret an old run.
    """

    model_config = ConfigDict(frozen=True, from_attributes=True)
    # Model size
    d_model: int = 256
    n_layers: int = 6

    # Layer architecture — deployed AMX order: lin, swa, swa, lin, swa, lin
    layer_types: tuple[str, ...] = ("lin", "swa", "swa", "lin", "swa", "lin")

    # Attention
    q_heads: int = 2
    d_head: int = 32
    kv_heads: int = 1  # GQA: q_heads // kv_heads = 2
    window: int = 256  # SWA chunk size

    # Linear attention
    d_state: int = 32

    # MLP — deployed AMX spec: d_ff=640
    d_ff: int = 640
    d_ff_override: Optional[int] = None  # Override d_ff for ablation/testing
    act: str = "gelu"

    # Spark Transformer: activation sparsity in FFN (arXiv:2506.06644)
    spark_density: float = 1.0  # 1.0 = disabled; 0.08 = 8% density (8x sparsity)

    # LookupFFN: replace GEMM FFN with memory lookups (arXiv:2403.07221)
    lookup_ffn: bool = False  # Enable LookupFFN (0 hash bits = disabled)
    lookup_hash_bits: int = 8  # Number of hash bits (2^8 = 256 buckets)
    lookup_n_hashes: int = 4  # Number of independent hash projections

    # Hapax: loss masking for induction-predictable tokens (arXiv:2511.05743)
    hapax: bool = False  # Enable Hapax loss masking
    hapax_window: int = 128  # Bigram lookback window for Hapax

    # Head — deployed AMX spec: vocab_size=16384 (ByteLevel BPE tokenizer)
    vocab_size: int = 16384
    readout: str = "tied"  # tied embeddings, flat softmax readout (factorized head not yet impl)
    logit_bias: str = "none"  # none or unigram

    # Adaptive softmax (factorized head): replaces sampled softmax with
    # hierarchical softmax over clustered vocab chunks.  When enabled,
    # chunks is a list of chunk sizes (e.g. [128, 512, 4096]) that
    # partition the vocab.  The embedding is tied across chunks.
    adaptive_softmax: bool = False
    chunks: tuple[int, ...] = (128, 512, 4096)

    # Sampled softmax proposal distribution (Word2Vec tradition).
    # When adaptive_softmax=True and sample_softmax=True, the proposal
    # distribution is computed from training data as q ∝ (count +
    # smoothing)^power.  The optional count floor bumps any token with
    # raw count below floor up to floor, preventing zero-count vocab
    # rows from dominating as ghost-token attractors (Diamos blog).
    neg_power: float = 0.75  # Power-law exponent (0.75 = Word2Vec)
    neg_floor: int = 0  # Minimum count per token (0 = disabled; 32 = AMX paper)

    # YaRN context extension (YaRN ICLR 2024)
    yarn_factor: float | None = None  # Context extension factor (>1.0 for extension)
    yarn_temp: float | None = None  # Attention temperature scaling
    yarn_mode: str = "ntk"  # "ntk" = simple base scaling; "ntk_by_parts" = true YaRN ramp

    # NoPE layers (SWAN EMNLP 2025)
    nope_layers: int = 0  # Number of NoPE layers (0 = disabled)
    nope_pattern: str = "1:3"  # NoPE:SWA pattern
    nope_log_a: float = 362.0  # Log scaling factor for NoPE inference

    # Extension mode: when to apply YaRN/NoPE/NTK-by-parts
    extension_mode: str = "auto"  # "auto" | "training" | "inference" | "both"

    # Normalization & position
    rms_eps: float = 1e-6
    rope_base: float = 10000.0
    rope_window: int | None = None  # Cyclic RoPE window; None = full positions

    # Composition model specific
    n_rounds: int | None = None  # Number of composition rounds (None = disabled, used by composition model)
    n_experts: int = 0  # Number of experts (0 = dense model)
    k_experts: int = 4
    d_ff_e: int = 0  # 0 -> d_ff // k_experts
    route_block: int = 1024
    moe_layers: tuple[int, ...] = ()
    balance_coef: float = 0.01
    gate: str = "softmax"
    gating_type: str = "softmax"  # "softmax" or "sigmoid" for MoE router
    route_stat: str = "prefix"
    adaptive_softmax_sample_softmax: bool = False
    n_negatives: int = 128
    imitation_lambda: float = 0.0
    imitation_use_hidden_mse: bool = False
    unlikelihood_alpha: float = 0.0
    unlikelihood_level: str = "token"
    unlikelihood_window: int = 128
    gate_margin: bool = False
    e_start: int = 0
    grow_by: float = 0.6
    router_noise: float = 0.0
    n_shared: int = 0
    freeze_moe_norm: bool = False

    # Phase 4: Randomized training depth
    depth_sampler_mu: Optional[float] = None  # Log-normal μ (None → uniform)
    depth_sampler_sigma: Optional[float] = None  # Log-normal σ (None → uniform)
    depth_sampler_lam: Optional[int] = None  # Poisson λ (None → pure log-normal)
    early_exit: bool = False  # Adaptive loop termination
    exit_threshold: float = 1e-4  # Step-size convergence threshold
    exit_patience: int = 2  # Consecutive steps below threshold to exit
    max_r: int = 64  # Maximum R when using depth_sampler

    # WASI attention (arXiv:2510.09160)
    wasi_rank: int = 0  # Subspace rank for WASI compression (0 = disabled)

    # Stochastic activations (arXiv:2509.22358)
    stochastic_act: bool = False  # Enable stochastic activations
    stochastic_sparsity: float = 0.9  # Target sparsity level

    # 2:4 Activation Sparsity (Venom, arXiv:2602.06183)
    venom_sparsity: float = 0.0  # 2:4 sparsity level (0.5 = 2:4 sparsity)

    # LoGo attention (arXiv:2608.29539) — dynamic local-global coupling
    logo: bool = False  # Enable LoGo attention (replaces SWA in swa layers)
    logo_pool_ratio: int = 4  # Global branch pooling ratio
    logo_local_mode: str = "ssd"  # "swa" = sliding window, "ssd" = SSD for local branch
    logo_gate: bool = False  # Enable learned gate MLP (Change 8: direct 50/50 blend when False)
    logo_ctx_norm: bool = False  # Enable ContextNorm head-wise RMSNorm (Change 3: disabled when False)
    logo_hymba: bool = False  # Enable Hymba-style per-channel blending (disabled by default)
    logo_window: int | None = None  # Override window for LoGo local branch (None = use window)
    logo_local_window: int | None = None  # Override window size for local branch (replaces logo_window)
    logo_local_chunk_size: int | None = None  # Chunk size for local SSD branch (overrides chunk_size)
    logo_global_window: int | None = None  # Override window for global branch (replaces chunk_size)
    logo_global_chunk_size: int | None = None  # Chunk size for global SSD branch (overrides chunk_size)
    # Legacy chunk_size: used by LoGo as fallback when logo_local/global_chunk_size are None.
    chunk_size: int = 64  # SSD chunk size (legacy compat — prefer logo_local/global_chunk_size)
    logo_n_state: int | None = None  # SSM state dim per head for SSD (overrides d_head//2)
    logo_dt_min: float = 0.001  # Minimum delta for SSD
    logo_dt_max: float = 0.1  # Maximum delta for SSD
    logo_local_recurrent: bool = False  # Sequential chunk loop for local SSD branch
    logo_global_recurrent: bool = False  # Sequential chunk loop for global SSD branch
    logo_reinject_chunk_size: int | None = None  # Chunk size for re-inject SSD (layer0_out cross-sequence mixing)
    logo_anchor_local_mode: str | None = None  # Local mode for anchor (layer 0) only: "swa" or "ssd"
    logo_looped_local_mode: str | None = None  # Local mode for looped (layer 1+) blocks: "swa" or "ssd"
    re_inject: bool = True  # Enable logo_reinject cross-attention after looped blocks
    # Per-layer local mode overrides (None = use logo_local_mode)
    logo_anchor_local_mode: str | None = None  # Local mode for layer0 (anchor block): "swa" or "ssd"
    logo_looped_local_mode: str | None = None  # Local mode for looped blocks: "swa" or "ssd"

    # Mamba-3 alignment (arXiv:2603.15569, ICLR 2026)
    mamba3_mimo_rank: int = 0  # MIMO SSM rank (0 = disabled, SISO). R=1 recovers Mamba-2.
    mamba3_trapezoidal: bool = False  # Exponential-trapezoidal discretization (default: exponential-Euler).
    mamba3_bc_norm: bool = False  # RMS normalization after B,C projections (mirrors QKNorm).

    # Mixture of Layers (MoL, arXiv:2605.09516)
    mol_enabled: bool = False  # Enable Mixture of Layers
    mol_d_thin: int = 256  # Reduced dimensionality for thin blocks
    mol_n_blocks: int = 4  # Number of parallel thin blocks (K)
    mol_k_active: int = 1  # Number of active blocks per token (k)
    mol_d_ff: int = 512  # Feed-forward dimension for thin blocks
    mol_n_shared: int = 1  # Number of shared softmax blocks (S)
    mol_load_balancing_coef: float = 0.01  # CV² load balancing loss coefficient
    mol_layers: tuple[int, ...] = ()  # Which layers to replace with MoL (empty = all)

    def model_post_init(self, __context) -> None:
        """Pydantic v2 post-init: run all __post_init__ logic here.

        With @dataclass(init=False) + BaseModel, Pydantic provides __init__
        and __post_init__ is skipped.  model_post_init is the Pydantic v2
        hook for cross-field validation and side-effects.  We use
        object.__setattr__ because frozen=True blocks normal assignment.
        """
        # Convert tuple fields to tuple (ensure immutability)
        object.__setattr__(self, "layer_types", tuple(self.layer_types))
        object.__setattr__(self, "moe_layers", tuple(self.moe_layers))

        # Apply d_ff override if specified (for memory ablation testing)
        if self.d_ff_override is not None:
            object.__setattr__(self, "d_ff", self.d_ff_override)

        # Auto-regenerate layer_types to match n_layers when they disagree.
        # This lets juniors set n_layers alone without remembering to set
        # layer_types too.
        if len(self.layer_types) != self.n_layers:
            object.__setattr__(
                self,
                "layer_types",
                tuple(("lin", "swa")[(i % 2)] for i in range(self.n_layers)),
            )

        # Validate layer types — "core" is reserved for SandwichModel's
        # core loop (shared via LoopBlock); the rest are swa/lin.
        allowed = {"swa", "lin", "core"}
        if set(self.layer_types) - allowed:
            raise ValueError(f"unknown layer type in {self.layer_types}")

        # Validate readout
        if self.readout not in ("factorized", "tied"):
            raise ValueError(f'unknown readout {self.readout!r}, expected "factorized" or "tied"')

        # Validate logit_bias
        if self.logit_bias not in ("none", "unigram"):
            raise ValueError(f'unknown logit_bias {self.logit_bias!r}, expected "none" or "unigram"')

        # Validate logit_bias + readout compatibility
        if self.logit_bias != "none" and self.readout != "tied":
            raise ValueError("logit_bias applies to the flat tied readout; set readout: tied")

        # Validate extension_mode
        if self.extension_mode not in ("auto", "training", "inference", "both"):
            raise ValueError(
                f'unknown extension_mode {self.extension_mode!r}, '
                '"auto", "training", "inference", or "both"'
            )

        # MoE validation
        if not self.n_experts:
            object.__setattr__(self, "moe_layers", ())
        if self.n_experts:
            if not self.d_ff_e:
                if self.d_ff % self.k_experts:
                    raise ValueError(
                        f"d_ff {self.d_ff} is not divisible by k_experts {self.k_experts}; set d_ff_e explicitly"
                    )
                object.__setattr__(self, "d_ff_e", self.d_ff // self.k_experts)
            if self.k_experts * self.d_ff_e != self.d_ff:
                raise ValueError(f"k_experts * d_ff_e = {self.k_experts * self.d_ff_e} but d_ff is {self.d_ff}")
            if self.act not in ("relu2", "silu", "gelu"):
                raise ValueError(f"unknown act {self.act!r}")

        # Validate WASI rank
        if self.wasi_rank < 0:
            raise ValueError(f"wasi_rank must be >= 0, got {self.wasi_rank}")

        # Validate stochastic sparsity
        if not (0.0 <= self.stochastic_sparsity <= 1.0):
            raise ValueError(f"stochastic_sparsity must be in [0.0, 1.0], got {self.stochastic_sparsity}")

        # Validate venom sparsity
        if not (0.0 <= self.venom_sparsity <= 1.0):
            raise ValueError(f"venom_sparsity must be in [0.0, 1.0], got {self.venom_sparsity}")

        # Validate MoL config
        if self.mol_enabled:
            if self.mol_d_thin <= 0:
                raise ValueError(f"mol_d_thin must be > 0, got {self.mol_d_thin}")
            if self.mol_n_blocks < 1:
                raise ValueError(f"mol_n_blocks must be >= 1, got {self.mol_n_blocks}")
            if self.mol_k_active < 1:
                raise ValueError(f"mol_k_active must be >= 1, got {self.mol_k_active}")
            if self.mol_k_active > self.mol_n_blocks:
                raise ValueError(f"mol_k_active ({self.mol_k_active}) must be <= mol_n_blocks ({self.mol_n_blocks})")
            if self.mol_d_ff <= 0:
                raise ValueError(f"mol_d_ff must be > 0, got {self.mol_d_ff}")
            if self.mol_n_shared < 0:
                raise ValueError(f"mol_n_shared must be >= 0, got {self.mol_n_shared}")
            if self.mol_layers:
                if max(self.mol_layers) >= self.n_layers:
                    raise ValueError(f"mol_layers max ({max(self.mol_layers)}) must be < n_layers ({self.n_layers})")

        # Validate Mamba-3 config
        if self.mamba3_mimo_rank < 0:
            raise ValueError(f"mamba3_mimo_rank must be >= 0, got {self.mamba3_mimo_rank}")
        if self.mamba3_mimo_rank > 1 and self.mamba3_mimo_rank > self.d_head:
            raise ValueError(f"mamba3_mimo_rank ({self.mamba3_mimo_rank}) must be <= d_head ({self.d_head})")

    def model(self, name: str) -> "ModelConfig":
        """Return a model-specific config copy with overrides applied.

        Each composed model gets a fresh copy so the parent config is
        never mutated.  Juniors add new entries below for new model types.

        Args:
            name: Model type key (e.g. ``"best_block"``, ``"chain_pool"``,
                  ``"spec_router"``, ``"ultra"``).

        Returns:
            New ``ModelConfig`` instance with model-specific overrides.
        """
        overrides: dict[str, Any] = {}

        # --- model-specific defaults ---
        if name == "best_block":
            overrides["n_experts"] = 8
            overrides["k_experts"] = 4
            overrides["moe_layers"] = tuple(range(self.n_layers))
        elif name == "chain_pool":
            pass  # no MoE needed
        elif name == "spec_router":
            overrides["n_experts"] = 4
            overrides["k_experts"] = 2
            overrides["moe_layers"] = tuple(range(self.n_layers))
        elif name == "ultra":
            overrides["n_experts"] = 16
            overrides["k_experts"] = 4
            overrides["moe_layers"] = tuple(range(self.n_layers))

        # Rebuild with known fields to validate model_post_init
        known = {
            "d_model",
            "n_layers",
            "layer_types",
            "q_heads",
            "d_head",
            "kv_heads",
            "window",
            "d_state",
            "d_ff",
            "d_ff_override",
            "vocab_size",
            "rms_eps",
            "rope_base",
            "readout",
            "logit_bias",
            "act",
            "spark_density",
            "lookup_ffn",
            "lookup_hash_bits",
            "lookup_n_hashes",
            "hapax",
            "hapax_window",
            "n_experts",
            "k_experts",
            "d_ff_e",
            "route_block",
            "moe_layers",
            "balance_coef",
            "gate",
            "gating_type",
            "route_stat",
            "adaptive_softmax_sample_softmax",
            "n_negatives",
            "imitation_lambda",
            "imitation_use_hidden_mse",
            "unlikelihood_alpha",
            "unlikelihood_level",
            "unlikelihood_window",
            "router_noise",
            "n_shared",
            "freeze_moe_norm",
            "depth_sampler_mu",
            "depth_sampler_sigma",
            "depth_sampler_lam",
            "early_exit",
            "exit_threshold",
            "exit_patience",
            "max_r",
            "rope_window",
            "adaptive_softmax",
            "chunks",
            "gate_margin",
            "e_start",
            "grow_by",
            "yarn_factor",
            "yarn_temp",
            "yarn_mode",
            "nope_layers",
            "nope_pattern",
            "nope_log_a",
            "extension_mode",
            # WASI attention
            "wasi_rank",
            # Stochastic activations
            "stochastic_act",
            "stochastic_sparsity",
            # 2:4 Activation Sparsity (Venom)
            "venom_sparsity",
            # Mixture of Layers
            "mol_enabled",
            "mol_d_thin",
            "mol_n_blocks",
            "mol_k_active",
            "mol_d_ff",
            "mol_n_shared",
            "mol_load_balancing_coef",
            "mol_layers",
            # LoGo attention
            "logo",
            "logo_pool_ratio",
            "logo_local_mode",
            "logo_gate",
            "logo_ctx_norm",
            "logo_hymba",
            "logo_window",
            "logo_local_window",
            "logo_local_chunk_size",
            "logo_global_window",
            "logo_global_chunk_size",
            "chunk_size",
            "logo_n_state",
            "logo_dt_min",
            "logo_dt_max",
            "logo_local_recurrent",
            "logo_global_recurrent",
            "logo_reinject_chunk_size",
            "logo_anchor_local_mode",
            "logo_looped_local_mode",
            # re_inject
            "re_inject",
            # Per-layer local mode overrides
            "logo_anchor_local_mode",
            "logo_looped_local_mode",
            # Mamba-3 alignment
            "mamba3_mimo_rank",
            "mamba3_trapezoidal",
            "mamba3_bc_norm",
            # Sampled softmax proposal distribution
            "neg_power",
            "neg_floor",
        }
        merged = {k: getattr(self, k, None) for k in known}
        # Always regenerate layer_types to match n_layers — even when
        # there are no model-specific overrides (e.g. chain_pool).
        nl = merged.get("n_layers") or self.n_layers
        merged["layer_types"] = tuple(("lin", "swa")[(i % 2)] for i in range(nl))

        # Reset derived fields so model_post_init recomputes them
        merged["d_ff_e"] = 0

        merged.update(overrides)
        return self.__class__(**{k: v for k, v in merged.items() if v is not None})

    @property
    def n_leaf_groups(self) -> int:
        """Number of leaf token groups for factorized head."""
        return 1  # tied readout has no factorized head

    def stored_params(self) -> int:
        """Every weight held — what memory tracks.

        For the v0 dense model with tied readout:
        - embedding: vocab_size * d_model
        - norms: 2 * d_model per block + 1 final norm
        - attention weights: per layer type (swa or lin)
        - dense MLP: 3 * d_model * d_ff per layer (GLU: g, u, d)
        - linear-attention no_weight: d_state per lin layer

        Does NOT include factorized head — that's only for readout="factorized".
        """
        d = self.d_model
        n = self.n_layers

        # Embedding
        emb = self.vocab_size * d

        # Norms: 2 per block (pre-swa, pre-mlp) + 1 final norm
        norms = 2 * d * n + d  # +d for final norm

        # Per-layer costs
        swa_cost = (
            d * self.q_heads * self.d_head  # wq
            + 2 * (d * self.kv_heads * self.d_head)  # wk, wv
            + self.q_heads * self.d_head * d  # wo
        )

        lin_cost = (
            3 * (d * self.q_heads * self.d_state)  # wq, wk, wv
            + self.q_heads * self.d_state * d  # wo
            + d * self.q_heads  # wg scalar gains
            + self.d_state  # no_weight per lin layer
        )

        # Dense MLP (GLU: gate, up, down)
        mlp = 3 * d * self.d_ff

        # Count by layer type (no factorized head for tied readout)
        body = sum(swa_cost if t == "swa" else lin_cost for t in self.layer_types)

        total = emb + norms + sum(swa_cost + mlp if t == "swa" else lin_cost + mlp for t in self.layer_types)

        # Bias (logit bias)
        if self.logit_bias != "none":
            total += self.vocab_size

        return total

    def active_params(self) -> int:
        """Unique weights touched per token — the budget per step.

        For the dense model this equals stored_params since no MoE sparsity.
        """
        return self.stored_params()

    @property
    def head_levels(self) -> tuple[int, ...]:
        """3-level factorized head levels.

        For tied readout, this is the vocab_size split for chunked inference.
        """
        # Default: 128, 32, 32 => 128 * 32 * 32 = 131072
        return (128, 32, 32)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization.

        Uses Pydantic model_dump() to capture all fields automatically.
        Converts tuples to lists for JSON compatibility.
        """
        d = self.model_dump()
        # Convert tuple fields to lists for JSON serialization
        if "layer_types" in d and isinstance(d["layer_types"], tuple):
            d["layer_types"] = list(d["layer_types"])
        if "moe_layers" in d and isinstance(d["moe_layers"], tuple):
            d["moe_layers"] = list(d["moe_layers"])
        if "chunks" in d and isinstance(d["chunks"], tuple):
            d["chunks"] = list(d["chunks"])
        return d

    def to_yaml(self) -> str:
        """Serialize to YAML string."""
        return yaml.dump(self.to_dict(), default_flow_style=False)  # type: ignore[no-any-return]

    def save(self, path: str | Path) -> None:
        """Save config to YAML file."""
        Path(path).write_text(self.to_yaml())

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ModelConfig":
        """Create config from dictionary."""
        # Extract only known fields
        known = {
            "d_model",
            "n_layers",
            "layer_types",
            "q_heads",
            "d_head",
            "kv_heads",
            "window",
            "d_state",
            "d_ff",
            "d_ff_override",
            "rope_window",
            "vocab_size",
            "rms_eps",
            "rope_base",
            "readout",
            "logit_bias",
            "act",
            "spark_density",
            "lookup_ffn",
            "lookup_hash_bits",
            "lookup_n_hashes",
            "hapax",
            "hapax_window",
            "n_experts",
            "k_experts",
            "d_ff_e",
            "route_block",
            "moe_layers",
            "balance_coef",
            "gate",
            "gating_type",
            "route_stat",
            "adaptive_softmax_sample_softmax",
            "n_negatives",
            "imitation_lambda",
            "imitation_use_hidden_mse",
            "unlikelihood_alpha",
            "unlikelihood_level",
            "unlikelihood_window",
            "n_rounds",
            "gate_margin",
            "e_start",
            "grow_by",
            "router_noise",
            "n_shared",
            "freeze_moe_norm",
            # YaRN context extension
            "yarn_factor",
            "yarn_temp",
            "yarn_mode",
            # NoPE layers
            "nope_layers",
            "nope_pattern",
            "nope_log_a",
            # Extension mode
            "extension_mode",
            # Phase 4: randomized training depth
            "depth_sampler_mu",
            "depth_sampler_sigma",
            "depth_sampler_lam",
            "early_exit",
            "exit_threshold",
            "exit_patience",
            "max_r",
            # WASI attention
            "wasi_rank",
            # Stochastic activations
            "stochastic_act",
            "stochastic_sparsity",
            # 2:4 Activation Sparsity (Venom)
            "venom_sparsity",
            # Mixture of Layers
            "mol_enabled",
            "mol_d_thin",
            "mol_n_blocks",
            "mol_k_active",
            "mol_d_ff",
            "mol_n_shared",
            "mol_load_balancing_coef",
            "mol_layers",
            # LoGo attention
            "logo",
            "logo_pool_ratio",
            "logo_local_mode",
            "logo_gate",
            "logo_ctx_norm",
            "logo_hymba",
            "logo_window",
            "logo_local_window",
            "logo_local_chunk_size",
            "logo_global_window",
            "logo_global_chunk_size",
            "chunk_size",
            "logo_n_state",
            "logo_dt_min",
            "logo_dt_max",
            "logo_local_recurrent",
            "logo_global_recurrent",
            "logo_reinject_chunk_size",
            "logo_anchor_local_mode",
            "logo_looped_local_mode",
            # re_inject
            "re_inject",
            # Per-layer local mode overrides
            "logo_anchor_local_mode",
            "logo_looped_local_mode",
            # Adaptive softmax
            "adaptive_softmax",
            "chunks",
            # Sampled softmax proposal distribution
            "neg_power",
            "neg_floor",
            # Mamba-3 alignment
            "mamba3_mimo_rank",
            "mamba3_trapezoidal",
            "mamba3_bc_norm",
        }
        filtered = {k: v for k, v in data.items() if k in known}
        return cls(**filtered)

    @classmethod
    def from_yaml(cls, path: str | Path) -> "ModelConfig":
        """Load config from YAML file."""
        data = yaml.safe_load(Path(path).read_text())
        return cls.from_dict(data)

    def param_size_bytes(self, dtype: str = "bf16") -> int:
        """Storage size in bytes for this model.

        Args:
            dtype: "bf16" = 2 bytes/param, "fp32" = 4 bytes/param

        Returns:
            Total storage size in bytes.
        """
        params = self.stored_params()
        if dtype == "bf16":
            return params * 2
        elif dtype == "fp32":
            return params * 4
        else:
            raise ValueError(f"unknown dtype {dtype!r}")

    def __repr__(self) -> str:
        return (
            f"ModelConfig(d_model={self.d_model}, n_layers={self.n_layers}, "
            f"layer_types={self.layer_types}, vocab={self.vocab_size}, "
            f"params={self.stored_params():,})"
        )


@dataclass(init=False)
class DatasetEntry(BaseModel):
    """One dataset in a multi-dataset pipeline.

    Parameters:
        key: Short name matching a key in datasets.yaml (e.g. "nemotron-sft-math-v4").
        tokens: Token budget for this dataset in the stage (overrides stage total_tokens).
        mix: Intra-epoch mixing ratio (default 1.0 = equal with other datasets).
             When multiple datasets share the stage, each dataset's share is
             mix / sum(all mix). Set mix=0 to disable.
        weight_decay: Optional per-dataset weight decay override.
        lr: Optional per-dataset learning rate override.
    """

    model_config = ConfigDict(frozen=True, from_attributes=True)
    key: str = "nemotron-pretrain-formal-logic"
    tokens: int = 0  # 0 = use stage total_tokens divided equally
    mix: float = 1.0
    weight_decay: float | None = None
    lr: float | None = None


@dataclass(init=False)
class DataConfig(BaseModel):
    """Data loading configuration."""

    model_config = ConfigDict(frozen=True, from_attributes=True)
    sequence_length: int = 16384
    batch_size: int = 1  # Number of sequences per training step (1 = single-sequence streaming)
    seq_len_cap: int | None = None  # Cap sequences to max length (None = no cap)
    num_epochs: int | None = None  # Number of full passes through the dataset (None = use total_tokens from config)
    tokenizer: str = "nvidia/NVIDIA-Nemotron-Nano-9B-v2"
    dataset_name: str = "nvidia/Nemotron-Pretraining-Specialized-v1.1"
    dataset_config: str = "Nemotron-Pretraining-Formal-Logic"  # First config in round-robin pretrain pipeline
    data_source: str = "huggingface"  # "huggingface", "mathcamps", "local"
    # Legacy: "littlelearner/LittleCurriculum-Chat" (disabled by default, use --dataset-name to enable)
    data_file: str = ""  # local parquet path when data_source="local"
    num_workers: int = 4  # DataLoader workers for parallel preprocessing (0 = single-threaded)
    # New: multi-dataset pipeline support
    datasets: list[DatasetEntry] = field(default_factory=list)


@dataclass(init=False)
class OptimConfig(BaseModel):
    """Optimizer configuration."""

    model_config = ConfigDict(frozen=True, from_attributes=True)
    name: str = "adamw"  # adamw, lion, sophia, muon
    lr: float = 3e-3
    min_lr_ratio: float = 0.1
    warmup_steps: int = 200
    weight_decay: float = 0.1
    decay_norms: bool = True
    beta1: float = 0.9
    beta2: float = 0.95
    grad_clip: float = 1.0
    # Sophia-G specific
    sophia_rho: float = 0.01  # GNB clipping bound
    sophia_update_interval: int = 10  # Hessian update frequency
    sophia_batch_tokens: int = 16384  # Batch tokens for GNB estimator
    # Muon specific
    muon_momentum: float = 0.95
    muon_ns_steps: int = 5  # Newton-Schulz iterations
    muon_ns_coefficients: str = "3.4445,-4.775,2.0315"  # Quintic NS coefficients
    muon_adjust_lr_fn: str = "match_rms_adamw"  # LR scaling strategy
    # AdEMAMix specific
    ademamix_alpha: float = 2.0  # Weight for slow EMA
    ademamix_beta3_warmup: int = 0  # Warmup steps for beta3 (0=disabled)
    ademamix_alpha_warmup: int = 0  # Warmup steps for alpha (0=disabled)
    # AdamP specific
    ademp_delta: float = 0.1  # Projection threshold
    ademp_wd_ratio: float = 0.1  # Relative weight decay for scale-invariant params


@dataclass(init=False)
class TrainConfig(BaseModel):
    """Training loop configuration."""

    model_config = ConfigDict(frozen=True, from_attributes=True)
    tokens_per_step: int = 16384
    total_tokens: int = 100_000_000
    min_tok_s: float = 30000.0  # stop training if throughput drops below this tok/s
    throughput_sample_every: int | None = None  # sample throughput every N steps (None=disabled, 0=every step)
    # Number of full passes through the dataset. When set, overrides
    # total_tokens (used by train-top to see data N times).
    num_epochs: int | None = None
    dtype: str = "fp32"
    seed: int = 0
    log_every: int = 100
    ckpt_every: int = 1000
    val_every: int = 500
    val_tokens: int = 1_048_576
    snapshot_every: int = 0  # Generate text snapshots every N steps (0 = disabled by default; set > 0 to enable for debugging)
    warmup_pct: float | None = None  # percentage-based warmup (overrides warmup_steps when set)
    wandb_project: str = "m2r"  # W&B project name (can be overridden via CLI)
    loss: str = "factorized"  # factorized, sampled, full
    full_positions: int = 4096
    n_negatives: int = 128
    negatives: str = "uniform"


@dataclass(init=False)
class Config(BaseModel):
    """Top-level configuration combining model, data, optim, train."""

    model_config = ConfigDict(frozen=True, from_attributes=True)
    model: ModelConfig = field(default_factory=ModelConfig)
    data: DataConfig = field(default_factory=DataConfig)
    optim: OptimConfig = field(default_factory=OptimConfig)
    train: TrainConfig = field(default_factory=TrainConfig)

    def model_post_init(self, __context) -> None:
        """Cross-field validation for Config (Pydantic v2 post-init)."""
        m = self.model
        d = self.data

        # d_model must be divisible by q_heads
        if m.d_model % m.q_heads != 0:
            raise ValueError(f"d_model ({m.d_model}) must be divisible by q_heads ({m.q_heads})")

        # sequence_length must be at least 128
        if d.sequence_length < 128:
            raise ValueError(f"sequence_length ({d.sequence_length}) must be >= 128")

        # q_heads must be divisible by kv_heads
        if m.q_heads % m.kv_heads != 0:
            raise ValueError(f"q_heads ({m.q_heads}) must be divisible by kv_heads ({m.kv_heads})")

        # window must be positive
        if m.window < 1:
            raise ValueError(f"window ({m.window}) must be >= 1")

    @property
    def steps(self) -> int:
        """Total training steps."""
        return self.train.total_tokens // self.train.tokens_per_step

    def to_dict(self) -> dict[str, Any]:
        """Convert to dictionary for serialization.

        Includes ALL fields from model, data, optim, and train configs.
        """
        return {
            "model": self.model.to_dict(),
            "data": {
                "sequence_length": self.data.sequence_length,
                "batch_size": self.data.batch_size,
                "seq_len_cap": self.data.seq_len_cap,
                "tokenizer": self.data.tokenizer,
                "data_source": self.data.data_source,
                "data_file": self.data.data_file,
                "dataset_name": self.data.dataset_name,
                "dataset_config": self.data.dataset_config,
                "num_epochs": self.data.num_epochs,
                "datasets": [{"key": e.key, "tokens": e.tokens, "mix": e.mix, "weight_decay": e.weight_decay, "lr": e.lr} for e in self.data.datasets],
            },
            "optim": {
                "name": self.optim.name,
                "lr": self.optim.lr,
                "min_lr_ratio": self.optim.min_lr_ratio,
                "warmup_steps": self.optim.warmup_steps,
                "weight_decay": self.optim.weight_decay,
                "decay_norms": self.optim.decay_norms,
                "beta1": self.optim.beta1,
                "beta2": self.optim.beta2,
                "grad_clip": self.optim.grad_clip,
                # Sophia-G specific
                "sophia_rho": self.optim.sophia_rho,
                "sophia_update_interval": self.optim.sophia_update_interval,
                "sophia_batch_tokens": self.optim.sophia_batch_tokens,
                # Muon specific
                "muon_momentum": self.optim.muon_momentum,
                "muon_ns_steps": self.optim.muon_ns_steps,
                "muon_ns_coefficients": self.optim.muon_ns_coefficients,
                "muon_adjust_lr_fn": self.optim.muon_adjust_lr_fn,
                # AdEMAMix specific
                "ademamix_alpha": self.optim.ademamix_alpha,
                "ademamix_beta3_warmup": self.optim.ademamix_beta3_warmup,
                "ademamix_alpha_warmup": self.optim.ademamix_alpha_warmup,
                # AdamP specific
                "ademp_delta": self.optim.ademp_delta,
                "ademp_wd_ratio": self.optim.ademp_wd_ratio,
            },
            "train": {
                "tokens_per_step": self.train.tokens_per_step,
                "total_tokens": self.train.total_tokens,
                "min_tok_s": self.train.min_tok_s,
                "throughput_sample_every": self.train.throughput_sample_every,
                "num_epochs": self.train.num_epochs,
                "dtype": self.train.dtype,
                "seed": self.train.seed,
                "log_every": self.train.log_every,
                "ckpt_every": self.train.ckpt_every,
                "val_every": self.train.val_every,
                "val_tokens": self.train.val_tokens,
                "snapshot_every": self.train.snapshot_every,
                "warmup_pct": self.train.warmup_pct,
                "wandb_project": self.train.wandb_project,
                "loss": self.train.loss,
                "full_positions": self.train.full_positions,
                "n_negatives": self.train.n_negatives,
                "negatives": self.train.negatives,
            },
        }

    def save(self, path: str | Path) -> None:
        """Save full config to YAML."""
        Path(path).write_text(yaml.dump(self.to_dict(), default_flow_style=False))

    @classmethod
    def from_yaml(cls, path: str | Path) -> "Config":
        """Load full config from YAML."""
        data = yaml.safe_load(Path(path).read_text())
        return cls.from_dict(data)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Config":
        """Load full config from dictionary."""
        return cls(
            model=ModelConfig.from_dict(data.get("model", {})),
            data=DataConfig(**data.get("data", {})),
            optim=OptimConfig(**data.get("optim", {})),
            train=TrainConfig(**data.get("train", {})),
        )
