#!/bin/bash
# ============================================================================
# ARCHIVED — mark for archival
# ============================================================================
# This file is marked for archival in the tinylab cleanup (2026-11-23).
# It is dead weight: superseded by the modern training pipeline
# (``python -m tinylab.train``) and the golden on-ramps
# (``make train-composition-ramp`` / ``make bench-composition-*``).
#
# Reason: Legacy shell script / backup file that predates the unified
# training pipeline. Not used by the golden on-ramp.
#
# Future integration plan: None expected. These are artifacts from
# historical training runs.
# ============================================================================
##!/usr/bin/env bash
# Run v1 training with Unicode tokenizer.
# V1 should only use Unicode byte encoding (UBE).
# Usage: bash m2r/scripts/train_v1_comparison.sh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

TOTAL_TOKENS=10000000
SEQ_LEN_UNICODE=8192
LR=3e-3
WARMUP=200
CKPT_DIR="checkpoints"

echo "=== V1 Unicode Training ==="
python -m m2r.train \
    --model v1 \
    --tokenizer-type unicode \
    --seq-len $SEQ_LEN_UNICODE \
    --lr $LR \
    --warmup $WARMUP \
    --total-tokens $TOTAL_TOKENS \
    --ckpt-dir "$CKPT_DIR" \
    --wandb-project m2r-v1-unicode \
    "$@"

echo "=== Training Complete ==="
echo "Checkpoint: $CKPT_DIR/best_v1.pt"
