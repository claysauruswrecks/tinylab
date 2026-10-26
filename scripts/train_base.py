#!/usr/bin/env python3
"""Shared training configuration for FastSimCoT experiments.

All training scripts should import from this module instead of duplicating
the common CMD template. This keeps data paths, defaults, and CLI args
in one place.

Usage in experiment scripts:
    from scripts.train_base import BASE, build_cmd, UV_RUN_CMD

    # Default (unicode tokenizer, no bans, CE loss)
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

    # Print the full uv run command (for Makefile/dry-run)
    print(" ".join(UV_RUN_CMD + build_cmd()))
"""

import sys
from pathlib import Path

# Resolve paths relative to the repo root
SCRIPTS_DIR = Path(__file__).resolve().parent
BASE = SCRIPTS_DIR.parent  # /Users/couchetard/openagent-workspace/private/littlemachines

# Canonical data file — use the OpenAgent public path (same data as HuggingFace cache)
# Symlink: ~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/...
# Points to: /Users/couchetard/openagent-workspace/public/littlelearner-chat/math.parquet
OPENAGENT_PUBLIC = Path("/Users/couchetard/openagent-workspace/public")
DATA_FILE = str(OPENAGENT_PUBLIC / "littlelearner-chat" / "math.parquet")

# uv run entry point (consistent with Makefile)
UV_RUN_CMD = ["uv", "run", "-m", "m2r.train"]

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
