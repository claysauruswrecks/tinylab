#!/usr/bin/env python3
# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: 61 historical training scripts (v3–v43, codi, simcot, hybrid, nemotron, v0/v1) that predate the unified ``tinylab.train`` package. They use hardcoded paths, ad-hoc subprocess calls, and are superseded by YAML configs in experiments/ plus the composition model pipeline.
#
# Future integration plan: The experiment knowledge is preserved in scripts/consolidated_experiments.py (reference only). If any training technique (e.g., gru-sequence-loss, autoregressive-loss, specific init schemes) is still needed, it should be wired through the modern config system (tinylab/train/config.py) and tested in the composition ramp pipeline, not via standalone scripts.
# ============================================================================
#
"""Shared training configuration for FastSimCoT experiments.

All training scripts should import from this module instead of duplicating
the common CMD template. This keeps data paths, defaults, and CLI args
in one place.

Usage in experiment scripts:
    from scripts.train_base import BASE, build_cmd, build_cmd_hf, UV_RUN_CMD

    # Default (unicode tokenizer, no bans, CE loss) — local data
    cmd = build_cmd()
    subprocess.run(cmd, cwd=BASE)

    # Unicode + banned tokens
    cmd = build_cmd(banned_tokens="pua-safe")
    subprocess.run(cmd, cwd=BASE)

    # BPE tokenizer
    cmd = build_cmd(tokenizer_type="amx_bpe")
    subprocess.run(cmd, cwd=BASE)

    # BCE loss + banned
    cmd = build_cmd(banned_tokens="pua-safe", bce_loss=True)
    subprocess.run(cmd, cwd=BASE)

    # Larger capacity
    cmd = build_cmd(d_model=512)
    subprocess.run(cmd, cwd=BASE)

    # Larger window
    cmd = build_cmd(window=256)
    subprocess.run(cmd, cwd=BASE)

    # Xavier init
    cmd = build_cmd(init_scheme="xavier")
    subprocess.run(cmd, cwd=BASE)

    # HuggingFace Nemotron pretrain (local parquet)
    cmd = build_cmd_hf(dataset_type="pretrain", data_file=DATA_FILE)
    subprocess.run(cmd, cwd=BASE)

    # Print the full uv run command (for Makefile/dry-run)
    print(" ".join(UV_RUN_CMD + build_cmd()))
"""

import sys
from pathlib import Path

# Resolve paths relative to the repo root
SCRIPTS_DIR = Path(__file__).resolve().parent
BASE = SCRIPTS_DIR.parent  # /Users/couchetard/openagent-workspace/private/tinylab

# Canonical data file — use the OpenAgent public path (same data as HuggingFace cache)
# Symlink: ~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/...
# Points to: /Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet
OPENAGENT_PUBLIC = Path("/Users/couchetard/openagent-workspace/public")
DATA_FILE = str(OPENAGENT_PUBLIC / "littlelearner-chat" / "math.parquet")

# uv run entry point (consistent with Makefile)
UV_RUN_CMD = ["uv", "run", "-m", "tinylab.train"]

# Default CLI arguments shared by all FastSimCoT experiments
DEFAULT_CMD = [
    *UV_RUN_CMD,
    "--model", "fastsimcot",
    "--data-source", "local",
    "--data-file", DATA_FILE,
    "--seq-len", "1024",
    "--total-tokens", "194969600",
    "--tokens-per-step", "1024",
    "--lr", "1e-4",
    "--warmup", "100",
    "--log-every", "10",
    "--eval-every", "500",
    "--max-iter", "19000",
]


def build_cmd(
    model: str | None = None,
    d_model: int | None = None,
    n_layers: int | None = None,
    window: int | None = None,
    tokenizer_type: str | None = None,
    banned_tokens: str | None = None,
    bce_loss: bool = False,
    init_scheme: str | None = None,
    gru_sequence_loss: bool = False,
    autoregressive_loss: bool = False,
    extra_flags: list[str] | None = None,
) -> list[str]:
    """Build the full training CMD from defaults + variant flags.

    Args:
        model: Model architecture — "fastsimcot", "codi-allswa", "v0", etc.
               (default "fastsimcot").
        d_model: Hidden dimension (default 256).
        n_layers: Number of layers (default 6).
        window: SWA window size (default 128).
        tokenizer_type: Tokenizer type — "unicode" or "amx_bpe".
        banned_tokens: Ban mode — "256-16383", "128-16383", or "pua-safe".
        bce_loss: Use binary cross-entropy instead of cross-entropy.
        init_scheme: Initialization scheme — "xavier" or "orthogonal".
        gru_sequence_loss: Enable GRU sequence loss.
        autoregressive_loss: Enable autoregressive loss.
        extra_flags: Additional CLI flags.

    Returns:
        Full command list ready for subprocess.run().
    """
    cmd = list(DEFAULT_CMD)

    if model is not None:
        # Replace the --model flag from DEFAULT_CMD
        try:
            model_idx = cmd.index("--model")
            cmd[model_idx + 1] = model
        except ValueError:
            cmd.extend(["--model", model])

    if d_model is not None:
        cmd.extend(["--d-model", str(d_model)])
    if n_layers is not None:
        cmd.extend(["--n-layers", str(n_layers)])
    if window is not None:
        cmd.extend(["--window", str(window)])
    if tokenizer_type is not None:
        cmd.extend(["--tokenizer-type", tokenizer_type])
    if banned_tokens is not None:
        cmd.extend(["--banned-tokens", banned_tokens])
    if bce_loss:
        cmd.append("--bce-loss")
    if init_scheme is not None:
        cmd.extend(["--init-scheme", init_scheme])
    if gru_sequence_loss:
        cmd.append("--gru-sequence-loss")
    if autoregressive_loss:
        cmd.append("--autoregressive-loss")
    if extra_flags:
        cmd.extend(extra_flags)

    return cmd


def build_cmd_hf(
    dataset_type: str = "pretrain",
    data_file: str | None = None,
    model: str = "fastsimcot",
    seq_len: int = 1024,
    total_tokens: int = 194969600,
    lr: float = 1e-4,
    warmup: int = 100,
    log_every: int = 10,
    eval_every: int = 500,
    max_iter: int = 19000,
    d_model: int | None = None,
    n_layers: int | None = None,
    window: int | None = None,
    tokenizer_type: str = "unicode",
    banned_tokens: str | None = None,
    init_scheme: str | None = None,
    gru_sequence_loss: bool = False,
    extra_flags: list[str] | None = None,
) -> list[str]:
    """Build a training CMD using HuggingFace Nemotron datasets.

    When data_file is provided, uses local parquet (cached HF data on disk).
    When data_file is None, uses data_source="huggingface" to stream from HF.

    This allows every existing experiment to be reproduced with Nemotron data
    without modifying the original script. The same hyperparameters apply,
    only the data source changes.

    Args:
        dataset_type: "pretrain" for Nemotron-Pretraining-Specialized-v1.1,
                      "sft_math" for Nemotron-SFT-Math-v4,
                      "sft_code" for OpenCodeReasoning.
        data_file: Path to local parquet file (cached HF data), or None for HF streaming.
        model: Model architecture (default "fastsimcot").
        seq_len: Sequence length (default 1024).
        total_tokens: Total training tokens (default 194969600).
        lr: Learning rate (default 1e-4).
        warmup: Warmup steps (default 100).
        log_every: Log interval (default 10).
        eval_every: Eval interval (default 500).
        max_iter: Max iterations (default 19000).
        d_model: Hidden dimension override.
        n_layers: Number of layers override.
        window: SWA window size override.
        tokenizer_type: Tokenizer type (default "unicode").
        banned_tokens: Ban mode override.
        init_scheme: Init scheme override.
        gru_sequence_loss: Enable GRU sequence loss.
        extra_flags: Additional CLI flags.

    Returns:
        Full command list ready for subprocess.run().

    Example:
        # Reproduce V27 with Nemotron pretrain data (local parquet)
        cmd = build_cmd_hf(
            data_file="/path/to/math.parquet",
            model="fastsimcot",
            d_model=256,
            n_layers=6,
        )

        # Stream directly from HuggingFace
        cmd = build_cmd_hf(
            dataset_type="pretrain",
            data_file=None,  # streams from HF
            model="fastsimcot",
        )
    """
    # Build base command
    cmd = list(UV_RUN_CMD)
    cmd.extend(["--model", model])
    cmd.extend(["--seq-len", str(seq_len)])
    cmd.extend(["--total-tokens", str(total_tokens)])
    cmd.extend(["--tokens-per-step", str(seq_len)])
    cmd.extend(["--lr", str(lr)])
    cmd.extend(["--warmup", str(warmup)])
    cmd.extend(["--log-every", str(log_every)])
    cmd.extend(["--eval-every", str(eval_every)])
    cmd.extend(["--max-iter", str(max_iter)])
    cmd.extend(["--tokenizer-type", tokenizer_type])

    # Data source
    if data_file is not None:
        # Local parquet file (cached HF data)
        cmd.extend(["--data-source", "local"])
        cmd.extend(["--data-file", data_file])
    else:
        # Stream from HuggingFace
        cmd.extend(["--data-source", "huggingface"])
        if dataset_type == "pretrain":
            cmd.extend(["--dataset-name", "nvidia/Nemotron-Pretraining-Specialized-v1.1"])
            cmd.extend(["--dataset-config", "Nemotron-Pretraining-Formal-Logic"])
        elif dataset_type == "sft_math":
            cmd.extend(["--dataset-name", "nvidia/Nemotron-SFT-Math-v4"])
        elif dataset_type == "sft_code":
            cmd.extend(["--dataset-name", "nvidia/OpenCodeReasoning"])
            cmd.extend(["--dataset-config", "split_0"])
        else:
            raise ValueError(f"Unknown dataset_type: {dataset_type}")

    # Model overrides
    if d_model is not None:
        cmd.extend(["--d-model", str(d_model)])
    if n_layers is not None:
        cmd.extend(["--n-layers", str(n_layers)])
    if window is not None:
        cmd.extend(["--window", str(window)])
    if banned_tokens is not None:
        cmd.extend(["--banned-tokens", banned_tokens])
    if init_scheme is not None:
        cmd.extend(["--init-scheme", init_scheme])
    if gru_sequence_loss:
        cmd.append("--gru-sequence-loss")
    if extra_flags:
        cmd.extend(extra_flags)

    return cmd
