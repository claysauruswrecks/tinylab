#!/usr/bin/env python3
"""Consolidated reference for all FastSimCoT experiments.

This file documents every experiment variant and its unique flags.
Historical scripts (v3-v19) use the HuggingFace cache path and are
kept for reference only. New experiments (v20+) use train_base.py.

To run a historical experiment with the modern config:
    python -m tinylab.train $(python scripts/consolidated_experiments.py --run v19)

Each line shows: experiment name -> unique flags beyond the base config.
"""

# ============================================================================
# EXPERIMENT REFERENCE
# ============================================================================
#
# Format: Vn -> (flags)
# Flags shown are ONLY the ones that differ from the base DEFAULT_CMD.
#
# === Historical (v3-v19, use HF cache path, won't be re-run) ===
#
# V3  -> lr=2e-05, warmup=2000, seq-len=4096, weight-decay=0.1, grad-clip=2.0, total-tokens=3.1B
# V4  -> lr=1e-05, warmup=2000, window=128, act=gelu, grad-clip=0.0, total-tokens=194M
# V5  -> sequence-loss (full-sequence loss)
# V6  -> gru-sequence-loss
# V7  -> autoregressive-loss
# V8  -> window=256 (larger SWA window)
# V9  -> d-model=512 (larger capacity)
# V10 -> tokenizer-type=amx_bpe (BPE tokenizer)
# V11 -> tokenizer-type=unicode, banned-tokens=256-16383
# V12 -> tokenizer-type=unicode, banned-tokens=128-16383 (ASCII-only)
# V13 -> d-model=512, banned-tokens=128-16383
# V14a-> gru-sequence-loss, banned-tokens=128-16383
# V14b-> autoregressive-loss, banned-tokens=128-16383
# V15 -> init-scheme=xavier, banned-tokens=128-16383
# V16 -> init-scheme=xavier, banned-tokens=128-16383 (full run)
# V17 -> d-model=512, init-scheme=xavier, banned-tokens=128-16383
# V18 -> init-scheme=orthogonal, banned-tokens=128-16383
# V19 -> init-scheme=xavier, banned-tokens=pua-safe
#
# === Modern (v20-v32, use local parquet, use train_base.py) ===
#
# V20 -> banned-tokens=256-16383 (wired through model builder)
# V21 -> banned-tokens=pua-safe
# V22 -> banned-tokens=pua-safe (wired)
# V23 -> banned-tokens=pua-safe, unicode tokenizer
# V24 -> tokenizer-type=amx_bpe
# V25 -> bce-loss
# V26 -> banned-tokens=pua-safe, bce-loss  (DIED — model outputs nothing)
# V27 -> unicode tokenizer, no bans  (collapsed to token 14222)
# V27b -> unicode tokenizer, pua-safe bans  (unstable, collapsed to 'n')
# V28 -> unicode tokenizer, pua-safe, continuation  (CLI resume bug)
# V29 -> unicode tokenizer, pua-safe, d_model=512  (hung during init)
# V30 -> unicode tokenizer, pua-safe, lr=5e-5  (collapsed to 'n')
# V31 -> unicode tokenizer, pua-safe, gru-sequence-loss  (too slow)
# V32 -> unicode tokenizer, pua-safe, d_model=512  (first ICL accuracy 0.020)
#
# === Results Summary ===
#
# V11 (banned 256-16383): Collapse token 210 (U+00D2 'Ò'), val_loss=0.0635
# V19 (banned pua-safe): Collapse token 210, val_loss=0.0952
# V23 (banned pua-safe, unicode): Collapse to valid bytes (227, 254, 187, 165)
# V24 (BPE): Collapse to punctuation (',' and '.'), val_loss=good
# V25 (BCE): Script hung during initialization
# V26 (BCE + banned): Model learned to output nothing (empty predictions)
#
# === Key Findings ===
#
# 1. Banning tokens > 255 prevents collapse to rare Unicode codepoints
# 2. BCE loss alone doesn't fix collapse (hung)
# 3. BCE + banned together is too restrictive (model outputs nothing)
# 4. BPE tokenizer prevents rare Unicode collapse but still collapses
# 5. PUA-safe banning preserves special token bytes
# 6. Training-time bans cause inf loss when data contains tokens > 255
#    (fixed by keeping unicode tokenizer)
# ============================================================================

# Mapping of experiment names to their build_cmd() arguments
EXPERIMENTS = {
    # Historical (HF cache path, won't re-run)
    "v3": {
        "lr": "2e-05", "warmup": "2000", "seq_len": "4096",
        "weight_decay": "0.1", "grad_clip": "2.0",
        "total_tokens": "3145728000",
        "extra_flags": ["--tokenizer-type", "unicode", "--dtype", "fp32"],
    },
    "v4": {
        "lr": "1e-05", "warmup": "2000", "window": "128",
        "extra_flags": ["--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v5": {
        "extra_flags": ["--sequence-loss"],
    },
    "v6": {
        "extra_flags": ["--gru-sequence-loss"],
    },
    "v7": {
        "extra_flags": ["--autoregressive-loss"],
    },
    "v8": {
        "window": "256",
        "extra_flags": ["--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v9": {
        "d_model": "512",
        "extra_flags": ["--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v10": {
        "extra_flags": ["--tokenizer-type", "amx_bpe",
                       "--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v11": {
        "extra_flags": ["--tokenizer-type", "unicode", "--banned-tokens", "256-16383",
                       "--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v12": {
        "extra_flags": ["--tokenizer-type", "unicode", "--banned-tokens", "128-16383"],
    },
    "v13": {
        "d_model": "512",
        "extra_flags": ["--banned-tokens", "128-16383",
                       "--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v14_gru": {
        "extra_flags": ["--gru-sequence-loss", "--banned-tokens", "128-16383",
                       "--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v14_mixed": {
        "extra_flags": ["--autoregressive-loss", "--banned-tokens", "128-16383",
                       "--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v15": {
        "extra_flags": ["--init-scheme", "xavier", "--banned-tokens", "128-16383",
                       "--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v16": {
        "extra_flags": ["--init-scheme", "xavier", "--banned-tokens", "128-16383",
                       "--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v17": {
        "d_model": "512",
        "extra_flags": ["--init-scheme", "xavier", "--banned-tokens", "128-16383",
                       "--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v18": {
        "extra_flags": ["--init-scheme", "orthogonal", "--banned-tokens", "128-16383",
                       "--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    "v19": {
        "extra_flags": ["--init-scheme", "xavier", "--banned-tokens", "pua-safe",
                       "--act", "gelu", "--grad-clip", "0.0", "--dtype", "fp32"],
    },
    # Modern (local parquet, use train_base.py)
    "v20": {
        "banned_tokens": "256-16383",
    },
    "v21": {
        "banned_tokens": "pua-safe",
    },
    "v22": {
        "banned_tokens": "pua-safe",
    },
    "v23": {
        "banned_tokens": "pua-safe",
    },
    "v24": {
        "tokenizer_type": "amx_bpe",
    },
    "v25": {
        "bce_loss": True,
    },
    "v26": {
        "banned_tokens": "pua-safe",
        "bce_loss": True,
    },
    "v27": {
        "tokenizer_type": "unicode",
    },
    "v27b": {
        "tokenizer_type": "unicode",
        "banned_tokens": "pua-safe",
    },
    "v32": {
        "d_model": "512",
        "tokenizer_type": "unicode",
        "banned_tokens": "pua-safe",
    },
}


def main():
    import sys
    import argparse

    parser = argparse.ArgumentParser(description="Get flags for a FastSimCoT experiment")
    parser.add_argument("run", help="Experiment name (e.g., v19, v23)")
    args = parser.parse_args()

    run = args.run.lower()
    if run not in EXPERIMENTS:
        print(f"Unknown experiment: {run}")
        print(f"Available: {', '.join(EXPERIMENTS.keys())}")
        sys.exit(1)

    exp = EXPERIMENTS[run]
    flags = []

    if exp.get("d_model"):
        flags.extend(["--d-model", exp["d_model"]])
    if exp.get("window"):
        flags.extend(["--window", exp["window"]])
    if exp.get("tokenizer_type"):
        flags.extend(["--tokenizer-type", exp["tokenizer_type"]])
    if exp.get("banned_tokens"):
        flags.extend(["--banned-tokens", exp["banned_tokens"]])
    if exp.get("bce_loss"):
        flags.append("--bce-loss")
    if exp.get("init_scheme"):
        flags.extend(["--init-scheme", exp["init_scheme"]])
    if exp.get("extra_flags"):
        flags.extend(exp["extra_flags"])

    print(" ".join(flags))


if __name__ == "__main__":
    main()
