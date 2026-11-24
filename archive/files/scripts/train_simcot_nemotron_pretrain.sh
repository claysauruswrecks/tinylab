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
## SimCoT Full Pretrain on all 4 Nemotron configs
# Run each config sequentially for 100M tokens (quick pretrain)
# Total: 400M tokens across all configs (~8.5 hours on CPU)

set -e
cd /Users/couchetard/openagent-workspace/private/tinylab

echo "=== SimCoT Full Pretrain on Nemotron ==="
echo "Total: 4 configs × 100M tokens = 400M tokens"
echo ""

# Formal-Logic
echo ">>> Formal-Logic (100M tokens)..."
uv run python -m m2r.train \
  --model simcot \
  --dtype bf16 --compile \
  --wandb-offline \
  --seq-len 2048 \
  --total-tokens 100000000 \
  --tokens-per-step 65536 \
  --lr 0.0001 --warmup 1000 --weight-decay 0.1 --grad-clip 1.0 \
  --data-source huggingface \
  --dataset-name nvidia/Nemotron-Pretraining-Specialized-v1.1 \
  --dataset-config Nemotron-Pretraining-Formal-Logic \
  --tokenizer-type unicode \
  --wandb-project m2r-simcot-nemotron-full \
  --wandb-dir wandb-data \
  --wandb-run-name simcot-nemo-formal-logic-100m \
  --log-every 100 \
  --eval-every 500

# Economics
echo ">>> Economics (100M tokens)..."
uv run python -m m2r.train \
  --model simcot \
  --dtype bf16 --compile \
  --wandb-offline \
  --seq-len 2048 \
  --total-tokens 100000000 \
  --tokens-per-step 65536 \
  --lr 0.0001 --warmup 1000 --weight-decay 0.1 --grad-clip 1.0 \
  --data-source huggingface \
  --dataset-name nvidia/Nemotron-Pretraining-Specialized-v1.1 \
  --dataset-config Nemotron-Pretraining-Economics \
  --tokenizer-type unicode \
  --wandb-project m2r-simcot-nemotron-full \
  --wandb-dir wandb-data \
  --wandb-run-name simcot-nemo-economics-100m \
  --log-every 100 \
  --eval-every 500

# Multiple-Choice
echo ">>> Multiple-Choice (100M tokens)..."
uv run python -m m2r.train \
  --model simcot \
  --dtype bf16 --compile \
  --wandb-offline \
  --seq-len 2048 \
  --total-tokens 100000000 \
  --tokens-per-step 65536 \
  --lr 0.0001 --warmup 1000 --weight-decay 0.1 --grad-clip 1.0 \
  --data-source huggingface \
  --dataset-name nvidia/Nemotron-Pretraining-Specialized-v1.1 \
  --dataset-config Nemotron-Pretraining-Multiple-Choice \
  --tokenizer-type unicode \
  --wandb-project m2r-simcot-nemotron-full \
  --wandb-dir wandb-data \
  --wandb-run-name simcot-nemo-mc-100m \
  --log-every 100 \
  --eval-every 500

# Unconditional-Algorithmic
echo ">>> Unconditional-Algorithmic (100M tokens)..."
uv run python -m m2r.train \
  --model simcot \
  --dtype bf16 --compile \
  --wandb-offline \
  --seq-len 2048 \
  --total-tokens 100000000 \
  --tokens-per-step 65536 \
  --lr 0.0001 --warmup 1000 --weight-decay 0.1 --grad-clip 1.0 \
  --data-source huggingface \
  --dataset-name nvidia/Nemotron-Pretraining-Specialized-v1.1 \
  --dataset-config Nemotron-Pretraining-Unconditional-Algorithmic \
  --tokenizer-type unicode \
  --wandb-project m2r-simcot-nemotron-full \
  --wandb-dir wandb-data \
  --wandb-run-name simcot-nemo-algo-100m \
  --log-every 100 \
  --eval-every 500

echo "=== Full pretrain complete ==="
echo "Final checkpoint: checkpoints/final_simcot__d256__6l256__lr0p0001__uni__2048__*.pt"
