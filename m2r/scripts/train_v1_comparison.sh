#!/usr/bin/env bash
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
