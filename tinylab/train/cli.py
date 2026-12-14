"""CLI argument parsing for M2R training.

Contains the full ``parse_args()`` function that builds the argparse
parser with all training, model, data, and reasoning-mode options.
"""

from __future__ import annotations

import argparse

from ..catalog import trainable_names


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="M2R training loop")
    p.add_argument(
        "--model",
        type=str,
        default="v1",
        choices=list(trainable_names()),
        help="Model variant (default: v1)",
    )
    p.add_argument("--lr", type=float, default=None, help="Override learning rate")
    p.add_argument("--warmup", type=int, default=None, help="Override warmup steps")
    p.add_argument("--weight-decay", type=float, default=None)
    p.add_argument("--grad-clip", type=float, default=None)
    p.add_argument("--total-tokens", type=int, default=None)
    p.add_argument(
        "--min-tok-s",
        type=float,
        default=None,
        help="Stop training if throughput drops below this tok/s threshold (default: 50000.0)",
    )
    p.add_argument(
        "--throughput-sample-every",
        type=int,
        default=None,
        help="Sample throughput every N steps to capture ramp-over-time trajectory (None=disabled, 0=every step)",
    )
    p.add_argument(
        "--num-epochs",
        type=int,
        default=None,
        help="Number of full passes through the dataset. Overrides --total-tokens when set (used by train-top).",
    )
    p.add_argument("--tokens-per-step", type=int, default=None)
    p.add_argument("--batch-size", type=int, default=None,
                   help="Number of sequences per training step (default: 1)")
    p.add_argument("--wandb-project", type=str, default=None)
    p.add_argument("--wandb-run-name", type=str, default=None)
    p.add_argument("--wandb-entity", type=str, default=None)
    p.add_argument(
        "--wandb-dir",
        type=str,
        default=None,
        help="Directory for local W&B run files (default: ./wandb)",
    )
    p.add_argument("--ckpt-dir", type=str, default="checkpoints")
    p.add_argument(
        "--seq-len",
        type=int,
        default=None,
        help="Override sequence length (default: config value)",
    )
    p.add_argument(
        "--tokenizer-type",
        type=str,
        default=None,
        choices=["amx_bpe", "bpe", "unicode"],
        help="Tokenizer type: 'amx_bpe' (AMX vendor 16k ByteLevel BPE, default for v0), 'bpe' (HF tokenizer), or 'unicode' (default for v1)",
    )
    p.add_argument(
        "--data-source",
        type=str,
        default=None,
        choices=["huggingface", "mathcamps", "local", "arithmetic"],
        help="Data source: 'huggingface' (default), 'mathcamps', 'local', or 'arithmetic'.",
    )
    p.add_argument(
        "--dataset-name",
        type=str,
        default=None,
        help="HuggingFace dataset repo (default: config value).",
    )
    p.add_argument(
        "--dataset-config",
        type=str,
        default=None,
        help="Dataset config name (e.g. 'math', 'general_knowledge').",
    )
    p.add_argument(
        "--data-file",
        type=str,
        default=None,
        help="Local parquet file path when data_source='local'.",
    )
    p.add_argument(
        "--log-every",
        type=int,
        default=None,
        help="Log metrics every N steps (default: config.train.log_every)",
    )
    p.add_argument(
        "--eval-every",
        type=int,
        default=None,
        help="Run full evaluation every N steps (default: config.train.val_every)",
    )
    p.add_argument(
        "--dtype",
        type=str,
        default=None,
        choices=["bf16", "fp32", "fp16"],
        help="Training dtype (default: bf16). fp16 may produce NaN on this CPU/PyTorch build.",
    )
    p.add_argument(
        "--use-checkpointing",
        action="store_true",
        default=False,
        help="Enable gradient checkpointing in Model.body() to save activation memory.",
    )
    p.add_argument(
        "--seq-len-cap",
        type=int,
        default=None,
        help="Cap sequence length to max tokens (truncates longer sequences).",
    )
    p.add_argument(
        "--compile",
        action="store_true",
        default=False,
        help="Enable torch.compile for the model forward pass.",
    )
    p.add_argument(
        "--compile-mode",
        type=str,
        default="reduce-overhead",
        choices=["default", "reduce-overhead", "max-autotune"],
        help="torch.compile mode when --compile is set. 'reduce-overhead' (default) minimizes kernel launch overhead. 'max-autotune' runs autotuning at startup for peak performance. 'default' uses PyTorch defaults.",
    )
    p.add_argument(
        "--dff",
        type=int,
        default=None,
        help="Override d_ff for ablation (e.g. 640→256). Defaults to config value.",
    )
    p.add_argument(
        "--window",
        type=int,
        default=None,
        help="Override SWA window size. Defaults to config value (256).",
    )
    p.add_argument(
        "--d-model",
        type=int,
        default=None,
        help="Override d_model. Defaults to config value (256).",
    )
    p.add_argument(
        "--n-layers",
        type=int,
        default=None,
        help="Override n_layers. Defaults to config value (6).",
    )
    p.add_argument(
        "--encoder-layers",
        type=int,
        default=None,
        help="Override encoder_layers for RLT models. Defaults to n_layers // 2.",
    )
    p.add_argument(
        "--decoder-layers",
        type=int,
        default=None,
        help="Override decoder_layers for RLT models. Defaults to n_layers - encoder_layers.",
    )
    p.add_argument(
        "--readout",
        type=str,
        default=None,
        choices=["tied", "factorized"],
        help="Readout mode: 'tied' (default) or 'factorized' (separate head).",
    )
    p.add_argument(
        "--sliding-window",
        type=int,
        default=None,
        help="Override sliding_window for RLT models. Defaults to config value (32).",
    )
    p.add_argument(
        "--d-state",
        type=int,
        default=None,
        help="Override d_state for v1/v2 models. Defaults to config value (64).",
    )
    p.add_argument(
        "--act",
        type=str,
        default=None,
        help="Override activation for v1/v2 models (relu2, silu, gelu, relu). Defaults to config value.",
    )
    p.add_argument(
        "--layer-types",
        type=str,
        default=None,
        help="Override layer types for v1 models as comma-separated list (e.g. banded_swa,vectorized_lin). Defaults to config value.",
    )
    p.add_argument(
        "--bf16",
        action="store_true",
        default=False,
        help="Alias for --dtype=bf16 mixed precision training.",
    )
    p.add_argument(
        "--wandb-offline",
        action="store_true",
        default=False,
        help="Skip W&B authentication (set WANDB_MODE=offline).",
    )
    # Phase 15: Adaptive softmax + closed vocab
    p.add_argument(
        "--adaptive-softmax",
        action="store_true",
        default=False,
        help="Enable adaptive softmax (factorized head) instead of full softmax.",
    )
    # Phase 4: Randomized training depth
    p.add_argument(
        "--depth-mu",
        type=float,
        default=None,
        help="Log-normal μ for depth sampling (None → uniform). Default 3.0 ≈ mean R≈20.",
    )
    p.add_argument(
        "--depth-sigma",
        type=float,
        default=None,
        help="Log-normal σ for depth sampling (None → uniform). Default 0.5.",
    )
    p.add_argument(
        "--depth-lambda",
        type=int,
        default=None,
        help="Poisson λ for depth sampling floor (None → pure log-normal). Default 5.",
    )
    p.add_argument(
        "--early-exit",
        action="store_true",
        default=False,
        help="Enable adaptive early exit based on hidden-state convergence.",
    )
    p.add_argument(
        "--exit-threshold",
        type=float,
        default=None,
        help="Step-size convergence threshold for early exit (default: 1e-4).",
    )
    p.add_argument(
        "--exit-patience",
        type=int,
        default=None,
        help="Consecutive steps below threshold to exit (default: 2).",
    )
    p.add_argument(
        "--max-r",
        type=int,
        default=None,
        help="Maximum R when using depth sampling (default: 64).",
    )
    p.add_argument(
        "--prelude-layers",
        type=int,
        default=None,
        help="Sandwich prelude SWA layers (default 2). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--core-blocks",
        type=int,
        default=None,
        help="Sandwich unique core SWA blocks (default 4). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--loop-r",
        type=int,
        default=None,
        help="Sandwich core loop rounds R (default 4). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--coda-layers",
        type=int,
        default=None,
        help="Sandwich coda SWA layers (default 2). Ignored unless --model=v0-looped-sandwich.",
    )
    p.add_argument(
        "--moe-routing",
        action="store_true",
        help="Enable MoR per-token depth routing on sandwich LoopBlock.",
    )
    p.add_argument(
        "--moe-routes",
        type=int,
        default=None,
        help="MoR depth levels (1..4). Default 4 when --moe-routing is set.",
    )
    p.add_argument(
        "--coconut",
        action="store_true",
        default=False,
        help="Use Coconut latent-token looping model (v0-coconut).",
    )
    p.add_argument(
        "--latent-tokens",
        type=int,
        default=4,
        help="Number of latent tokens for Coconut model (default 4).",
    )
    # FPRM: Fixed-Point Reasoning Model
    p.add_argument(
        "--fprm",
        action="store_true",
        default=False,
        help="Use FPRM fixed-point adaptive halting model.",
    )
    p.add_argument(
        "--max-iter",
        type=int,
        default=64,
        help="FPRM max iteration cap (default 64).",
    )
    p.add_argument(
        "--fp-thresh",
        type=float,
        default=1e-4,
        help="FPRM convergence threshold (default 1e-4).",
    )
    p.add_argument(
        "--training-mode",
        type=str,
        default="det",
        choices=["det", "gamma", "expon"],
        help="FPRM training mode: det (deterministic), gamma (stochastic), expon (exponential decay). Default: det.",
    )
    p.add_argument(
        "--stepsize",
        type=float,
        default=0.01,
        help="FPRM initial stepsize (default 0.01).",
    )
    p.add_argument(
        "--stepsize-decay",
        type=float,
        default=0.99,
        help="FPRM stepsize decay per iteration (default 0.99).",
    )
    p.add_argument(
        "--decay-patience",
        type=int,
        default=3,
        help="FPRM patience for decay-based halting (default 3).",
    )
    p.add_argument(
        "--init-std",
        type=float,
        default=0.02,
        help="FPRM initialization std (default 0.02).",
    )
    p.add_argument(
        "--fixed-init",
        action="store_true",
        default=False,
        help="Use fixed (non-random) init for FPRM.",
    )
    # Quiet-STaR-Lite: reasoning-mode thought generation + REINFORCE
    p.add_argument(
        "--reasoning-mode",
        action="store_true",
        default=False,
        help="Enable Quiet-STaR-Lite: generate <|atom:tinylab:v0:think|>thought<|atom:tinylab:v0:eot|><|atom:tinylab:v0:answer|>answer<|atom:tinylab:v0:eot|> sequences and apply REINFORCE advantage upweighting for thoughts that improve answer likelihood.",
    )
    p.add_argument(
        "--think-min-len",
        type=int,
        default=4,
        help="Minimum thought length in tokens (default 4).",
    )
    p.add_argument(
        "--think-max-len",
        type=int,
        default=256,
        help="Maximum thought length in tokens (default 256).",
    )
    p.add_argument(
        "--think-temperature",
        type=float,
        default=1.0,
        help="Sampling temperature for thought generation (default 1.0).",
    )
    p.add_argument(
        "--think-top-p",
        type=float,
        default=0.95,
        help="Nucleus sampling top-p for thought generation (default 0.95).",
    )
    p.add_argument(
        "--reinforce-baseline",
        type=str,
        default="ema",
        choices=["none", "ema", "running"],
        help="REINFORCE baseline type: 'none' (no baseline), 'ema' (exponential moving average), 'running' (per-step running average). Default: ema.",
    )
    p.add_argument(
        "--reinforce-baseline-alpha",
        type=float,
        default=0.99,
        help="EMA decay for REINFORCE baseline (default 0.99).",
    )
    p.add_argument(
        "--reinforce-advantage-clip",
        type=float,
        default=2.0,
        help="Clip REINFORCE advantage to [-value, +value] (default 2.0).",
    )
    p.add_argument(
        "--reinforce-lambda",
        type=float,
        default=1.0,
        help="REINFORCE loss weight multiplier (default 1.0).",
    )
    p.add_argument(
        "--reasoning-mode-log-every",
        type=int,
        default=None,
        help="Log reasoning metrics every N steps. Overrides --log-every for reasoning mode.",
    )
    p.add_argument(
        "--training-method",
        type=str,
        default="standard",
        choices=["standard", "tpt", "quiet-star", "grpo", "critic-free"],
        help="Training method: 'standard' (supervised), 'tpt' (Think-Prune-Train), "
        "'quiet-star' (generate only for uncertain), 'grpo' (Group Relative Policy Optimization), "
        "'critic-free' (GRPO-like without critic model).",
    )
    p.add_argument(
        "--loss",
        type=str,
        default="cross_entropy",
        choices=["cross_entropy", "bce"],
        help="Loss function to use: 'cross_entropy' (default, softmax over vocab) or 'bce' (binary cross-entropy with separate head). BCE is only available for SimCoTModel.",
    )
    # YaRN context extension
    p.add_argument(
        "--yarn-factor",
        type=float,
        default=None,
        help="YaRN context extension factor (default: None → no extension).",
    )
    p.add_argument(
        "--yarn-temp",
        type=float,
        default=None,
        help="YaRN attention temperature override (default: None → auto).",
    )
    p.add_argument(
        "--yarn-mode",
        type=str,
        default=None,
        choices=["ntk", "ntk_by_parts"],
        help="YaRN mode: 'ntk' (simple base scaling) or 'ntk_by_parts' (true NTK-by-parts ramp).",
    )
    # NoPE (no positional encoding) layers
    p.add_argument(
        "--nope-layers",
        type=str,
        default=None,
        help="Comma-separated layer indices to use NoPE (no positional encoding). Defaults to None.",
    )
    p.add_argument(
        "--nope-log-a",
        type=float,
        default=None,
        help="NoPE log_a parameter for learned positional embeddings. Defaults to None.",
    )
    # Extension mode: when to apply YaRN/NoPE/NTK-by-parts
    p.add_argument(
        "--extension-mode",
        type=str,
        default=None,
        choices=["auto", "training", "inference", "both"],
        help="Extension mode: 'auto' (config-driven, default), 'training' (always during training), "
        "'inference' (only in torch.no_grad), or 'both' (always).",
    )
    # Composition model args
    p.add_argument(
        "--n-rounds",
        type=int,
        default=None,
        help="Composition: number of depth-loop rounds (default: 3). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--n-experts",
        type=int,
        default=None,
        help="Composition: number of MoR experts (default: 4). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--depth-scale",
        type=float,
        default=None,
        help="Composition: DeepLoop residual scale (default: 0.1). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--re-inject",
        action="store_true",
        default=False,
        help="Composition: Enable input re-injection via beta. Ignored unless --model=composition.",
    )
    # AMX v1 training fixes for composition model
    p.add_argument(
        "--route-stat",
        type=str,
        default=None,
        choices=["prefix", "windowed"],
        help="Composition: routing statistic mode (default: None → use config). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--imitation-lambda",
        type=float,
        default=None,
        help="Composition: imitation loss weight (DYSI-style). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--adaptive-softmax-sample-softmax",
        action="store_true",
        default=False,
        help="Composition: use sampled softmax in AdaptiveSoftmaxHead (AMX v1 style).",
    )
    p.add_argument(
        "--neg-power",
        type=float,
        default=None,
        help="Sampled softmax: power-law exponent for proposal distribution q ∝ (count + smoothing)^power (default: 0.75 = Word2Vec). Ignored unless --adaptive-softmax-sample-softmax.",
    )
    p.add_argument(
        "--neg-floor",
        type=int,
        default=None,
        help="Sampled softmax: minimum count per token before power-law (default: 0 = disabled; 32 = AMX paper). Bumps zero-count vocab rows to prevent ghost-token attractors. Ignored unless --adaptive-softmax-sample-softmax.",
    )
    p.add_argument(
        "--n-negatives",
        type=int,
        default=None,
        help="Composition: number of negative samples for sampled softmax (default: 128).",
    )
    p.add_argument(
        "--imitation-use-hidden-mse",
        action="store_true",
        default=False,
        help="Composition: add hidden-state MSE to imitation loss (DYSI-style exposure bias fix).",
    )
    # Token-level unlikelihood loss for repetition suppression
    p.add_argument(
        "--unlikelihood-alpha",
        type=float,
        default=None,
        help="Composition: unlikelihood loss weight (arXiv:2304.10611). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--unlikelihood-level",
        type=str,
        default=None,
        choices=["token", "sequence", "both"],
        help="Composition: unlikelihood loss level (default: token). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--unlikelihood-window",
        type=int,
        default=None,
        help="Composition: lookback window for token-level unlikelihood loss (default: 128). Ignored unless --model=composition.",
    )
    # MoE normalized sigmoid gating (DeepSeekMoE, arXiv:2505.10860)
    p.add_argument(
        "--gating-type",
        type=str,
        default=None,
        choices=["softmax", "sigmoid"],
        help="MoE router gating type (default: softmax). Sigmoid provides 2x sample efficiency. Ignored unless --model=composition with n_experts > 0.",
    )
    # Spark Transformer: activation sparsity in FFN (arXiv:2506.06644)
    p.add_argument(
        "--spark-density",
        type=float,
        default=None,
        help="Spark Transformer FFN neuron density (0.0-1.0, default: None → use config). 0.08 = 8%% density = 12.5x sparsity. Set to 1.0 to disable.",
    )
    # Hapax: loss masking for induction-predictable tokens (arXiv:2511.05743)
    p.add_argument(
        "--hapax",
        action="store_true",
        default=False,
        help="Enable Hapax loss masking for induction-predictable tokens. Zero compute overhead. Ignored unless --model=composition.",
    )
    p.add_argument(
        "--hapax-window",
        type=int,
        default=None,
        help="Hapax bigram lookback window (default: 128). Ignored unless --model=composition and --hapax.",
    )
    # LookupFFN: replace GEMM FFN with memory lookups (arXiv:2403.07221)
    p.add_argument(
        "--lookup-ffn",
        action="store_true",
        default=False,
        help="Enable LookupFFN (replace GLU-MLP with hash-table lookups). 8x FLOP reduction. Ignored unless --model=composition.",
    )
    p.add_argument(
        "--lookup-hash-bits",
        type=int,
        default=None,
        help="LookupFFN hash bits (2^bits = number of buckets, default: 8 = 256 buckets).",
    )
    p.add_argument(
        "--lookup-n-hashes",
        type=int,
        default=None,
        help="LookupFFN number of hash projections (default: 4).",
    )
    # Stochastic activations (arXiv:2509.22358)
    p.add_argument(
        "--stochastic-act",
        action="store_true",
        default=False,
        help="Enable stochastic activations (Bernoulli SiLU/ReLU mixture during training, ReLU at inference). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--stochastic-sparsity",
        type=float,
        default=None,
        help="Stochastic activation sparsity (default: 0.9). Ignored unless --model=composition and --stochastic-act.",
    )
    # 2:4 Activation Sparsity (Venom, arXiv:2602.06183)
    p.add_argument(
        "--venom-sparsity",
        type=float,
        default=None,
        help="Venom 2:4 activation sparsity ratio (0.0-1.0, default: None → disabled). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--n-shared",
        type=int,
        default=None,
        help="Composition: number of shared experts in MoE (DeepSeekMoE style, always active). Ignored unless --model=composition with n_experts > 0.",
    )
    # WASI attention (arXiv:2510.09160)
    p.add_argument(
        "--wasi-rank",
        type=int,
        default=None,
        help="WASI attention subspace rank (0 = disabled, >0 = enable SVD subspace iteration). Ignored unless --model=composition.",
    )
    # Mixture of Layers (arXiv:2605.09516)
    p.add_argument(
        "--mol-enabled",
        action="store_true",
        default=None,
        help="Enable Mixture of Layers (replace blocks with thin-block routing). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--mol-d-thin",
        type=int,
        default=None,
        help="MoL: reduced dimensionality for thin blocks (default: 256). Ignored unless --mol-enabled.",
    )
    p.add_argument(
        "--mol-n-blocks",
        type=int,
        default=None,
        help="MoL: number of parallel thin blocks K (default: 4). Ignored unless --mol-enabled.",
    )
    p.add_argument(
        "--mol-k-active",
        type=int,
        default=None,
        help="MoL: number of active blocks per token k (default: 1). Ignored unless --mol-enabled.",
    )
    p.add_argument(
        "--mol-d-ff",
        type=int,
        default=None,
        help="MoL: feed-forward dimension for thin blocks (default: 512). Ignored unless --mol-enabled.",
    )
    p.add_argument(
        "--mol-n-shared",
        type=int,
        default=None,
        help="MoL: number of shared softmax blocks S (default: 1). Ignored unless --mol-enabled.",
    )
    p.add_argument(
        "--mol-lb-coef",
        type=float,
        default=None,
        help="MoL: load balancing loss coefficient (default: 0.01). Ignored unless --mol-enabled.",
    )
    p.add_argument(
        "--mol-layers",
        type=str,
        default=None,
        help="MoL: comma-separated layer indices to replace (e.g. '0,1,2'). Empty = all layers. Ignored unless --mol-enabled.",
    )
    # LoGo attention (arXiv:2608.29539)
    p.add_argument(
        "--logo",
        action="store_true",
        default=None,
        help="Enable LoGo dynamic local-global attention (replaces SWA in swa layers). Ignored unless --model=composition.",
    )
    p.add_argument(
        "--logo-pool-ratio",
        type=int,
        default=None,
        help="LoGo: global branch pooling ratio (default: 4). Ignored unless --logo.",
    )
    # LoGo attention config flags
    p.add_argument(
        "--logo-local-mode",
        type=str,
        default=None,
        choices=["swa", "ssd"],
        help="LoGo: local branch mode (default: ssd). Ignored unless --logo.",
    )
    p.add_argument(
        "--logo-gate",
        action="store_true",
        default=False,
        help="LoGo: enable learned gate MLP. Ignored unless --logo.",
    )
    p.add_argument(
        "--logo-ctx-norm",
        action="store_true",
        default=False,
        help="LoGo: enable ContextNorm head-wise RMSNorm. Ignored unless --logo.",
    )
    p.add_argument(
        "--logo-hymba",
        action="store_true",
        default=False,
        help="LoGo: enable Hymba-style per-channel blending. Ignored unless --logo.",
    )
    p.add_argument(
        "--logo-window",
        type=int,
        default=None,
        help="LoGo: override window for LoGo local branch (default: use --window).",
    )
    p.add_argument(
        "--logo-local-window",
        type=int,
        default=None,
        help="LoGo: override window size for local branch.",
    )
    p.add_argument(
        "--logo-local-chunk-size",
        type=int,
        default=None,
        help="LoGo: chunk size for local SSD branch.",
    )
    p.add_argument(
        "--logo-global-window",
        type=int,
        default=None,
        help="LoGo: override window for global branch.",
    )
    p.add_argument(
        "--logo-global-chunk-size",
        type=int,
        default=None,
        help="LoGo: chunk size for global SSD branch.",
    )
    p.add_argument(
        "--chunk-size",
        type=int,
        default=None,
        help="SSD chunk size (legacy compat — prefer logo_local/global_chunk_size).",
    )
    p.add_argument(
        "--logo-local-recurrent",
        action="store_true",
        default=False,
        help="LoGo: sequential chunk loop for local SSD branch.",
    )
    p.add_argument(
        "--logo-global-recurrent",
        action="store_true",
        default=False,
        help="LoGo: sequential chunk loop for global SSD branch.",
    )
    p.add_argument(
        "--logo-n-state",
        type=int,
        default=None,
        help="LoGo: SSM state dim per head for SSD (overrides d_head//2).",
    )
    p.add_argument(
        "--logo-dt-min",
        type=float,
        default=None,
        help="LoGo: minimum delta for SSD.",
    )
    p.add_argument(
        "--logo-dt-max",
        type=float,
        default=None,
        help="LoGo: maximum delta for SSD.",
    )
    p.add_argument(
        "--logo-reinject-chunk-size",
        type=int,
        default=None,
        help="LoGo: chunk size for re-inject SSD (layer0_out cross-sequence mixing).",
    )
    p.add_argument(
        "--logo-anchor-local-mode",
        type=str,
        default=None,
        choices=["swa", "ssd"],
        help="LoGo: local mode for layer0 (anchor) block (default: swa). Ignored unless --logo.",
    )
    p.add_argument(
        "--logo-looped-local-mode",
        type=str,
        default=None,
        choices=["swa", "ssd"],
        help="LoGo: local mode for looped blocks (default: ssd). Ignored unless --logo.",
    )
    # Attention config (GQA/MQA)
    p.add_argument(
        "--d-head",
        type=int,
        default=None,
        help="Override d_head (head dimension). Defaults to config value.",
    )
    p.add_argument(
        "--kv-heads",
        type=int,
        default=None,
        help="Override kv_heads (number of KV heads for GQA/MQA). Defaults to config value.",
    )
    p.add_argument(
        "--q-heads",
        type=int,
        default=None,
        help="Override q_heads (number of query heads). Defaults to config value.",
    )
    p.add_argument(
        "--vocab-size",
        type=int,
        default=None,
        help="Override vocab_size. Defaults to config value. For unicode/byte tokenizers use 256.",
    )
    # YAML experiment config (staged pipeline)
    p.add_argument(
        "--config",
        type=str,
        default=None,
        help="Path to YAML experiment config with model/train/data/pipeline sections. Overrides CLI args for matching fields.",
    )
    # Checkpoint resume
    p.add_argument(
        "--resume-from",
        type=str,
        default=None,
        help="Path to checkpoint .pt file to resume training from (loads model state, optimizer state, step counter).",
    )
    p.add_argument(
        "--debug",
        action="store_true",
        default=False,
        help="Enable debug output: per-step timing logs ([TIMING] prints) in the training loop. Disabled by default to avoid stdout flush overhead on training throughput.",
    )
    p.add_argument(
        "--device",
        type=str,
        default="cpu",
        choices=["cpu", "mps"],
        help="Device to run training on: 'cpu' (default) or 'mps' (M4 Max/M2 Max GPU). MPS gives ~2.7x throughput on M4 Max.",
    )
    return p.parse_args()
