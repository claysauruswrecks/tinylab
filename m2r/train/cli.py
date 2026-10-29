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
        "--num-epochs",
        type=int,
        default=None,
        help="Number of full passes through the dataset. Overrides --total-tokens when set (used by train-top).",
    )
    p.add_argument("--tokens-per-step", type=int, default=None)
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
        "--label-smoothing",
        type=float,
        default=None,
        help="Label smoothing factor (0.0 = disabled, 0.1 = standard). Prevents mode collapse.",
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
        help="Enable torch.compile (mode=reduce-overhead) for the model forward pass.",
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
        "--d-mem",
        type=int,
        default=None,
        help="Override d_mem for simcot/simv1/fastsimcot models. Defaults to config value.",
    )
    p.add_argument(
        "--imitation-loss",
        action="store_true",
        default=False,
        help="Enable imitation loss from DYSI (Lin & Joty, 2023). Adds MSE penalty between teacher-forced and self-generated GRU hidden states to bridge exposure bias.",
    )
    p.add_argument(
        "--imitation-lambda",
        type=float,
        default=0.5,
        help="Weight for imitation loss term (default: 0.5). Total loss = CE + lambda * imitation_loss.",
    )
    p.add_argument(
        "--professor-forcing",
        action="store_true",
        default=False,
        help="Enable Professor Forcing (Wu et al. 2016). Adds noise to input embeddings during teacher forcing to train the model to denoise and recover from its own mistakes.",
    )
    p.add_argument(
        "--noise-scale",
        type=float,
        default=0.3,
        help="Initial noise scale for Professor Forcing (default: 0.3). Noise decreases linearly to 0.5x over training.",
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
        help="Enable Quiet-STaR-Lite: generate <|scx:v1:think|>thought<|scx:v1:/think|><|scx:v1:answer|>answer<|scx:v1:/answer|> sequences and apply REINFORCE advantage upweighting for thoughts that improve answer likelihood.",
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
        "--debug-dump",
        action="store_true",
        default=False,
        help="Load the first training record, render it with special tokens visible, print it, and exit without training.",
    )
    p.add_argument(
        "--reasoning-mode-log-every",
        type=int,
        default=None,
        help="Log reasoning metrics every N steps. Overrides --log-every for reasoning mode.",
    )
    p.add_argument(
        "--sequence-loss",
        action="store_true",
        default=False,
        help="Enable full-sequence loss for FastSimCoT (overwrites last-position-only). Prevents mode collapse by training on all positions.",
    )
    p.add_argument(
        "--gru-sequence-loss",
        action="store_true",
        default=False,
        help="Enable GRU sequence loss for FastSimCoT (overwrites all other loss modes). Trains the GRU readout with sequence data by feeding encoder hidden states sequentially. Fixes autoregressive collapse by matching training distribution to inference distribution.",
    )
    p.add_argument(
        "--autoregressive-loss",
        action="store_true",
        default=False,
        help="Enable autoregressive loss for FastSimCoT (Experiment 4). Trains the model step-by-step, encoding each prefix separately and feeding it through the GRU one step at a time. Directly addresses H4: training-task mismatch.",
    )
    p.add_argument(
        "--bce-loss",
        action="store_true",
        default=False,
        help="Enable binary cross-entropy loss for FastSimCoT. Instead of softmax over all vocab, uses sigmoid + BCE per token. Prevents the 'competition' problem where rare tokens lose to common ones in softmax denominator. Addresses H1: distribution mismatch.",
    )
    p.add_argument(
        "--banned-tokens",
        type=str,
        default=None,
        help="Ban token IDs during training/inference. Format: 'start-end' (e.g. '256-16383') or comma-separated (e.g. '4535,3863,7123'). For UnicodeTokenizer, use 'pua-safe' to ban all tokens outside valid UTF-8 byte range (0-127) plus tokens 256-16383, while preserving PUA special token bytes (128, 129, 130, 131, 132, 133, 134, 135, 136, 137, 138, 139, 140, 141, 142, 176, 243).",
    )
    p.add_argument(
        "--scheduled-sampling",
        action="store_true",
        default=False,
        help="Enable scheduled sampling for GRU sequence loss. Randomly replaces ground-truth tokens with model predictions during training (10%% to 50%% linearly increasing). Forces GRU to learn recovery from its own mistakes.",
    )
    p.add_argument(
        "--init-scheme",
        type=str,
        default=None,
        choices=["kaiming", "xavier", "orthogonal"],
        help="Weight initialization scheme for FastSimCoT: 'kaiming' (default, current behavior), 'xavier' (sqrt(6/(fan_in+fan_out)) for better gradient flow with non-square matrices), or 'orthogonal' (orthogonal matrix initialization).",
    )
    p.add_argument(
        "--resume-from",
        type=str,
        default=None,
        help="Path to a checkpoint .pt file to resume training from. Loads model weights, optimizer state, and scheduler state.",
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
    return p.parse_args()
