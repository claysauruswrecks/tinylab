# SimCoT SFT Training on Nemotron SFT Math + OpenCodeReasoning
# Run after pretrain completes

set -e
cd /Users/couchetard/openagent-workspace/private/littlemachines

echo "=== SimCoT SFT Training on Nemotron SFT ==="
echo "Datasets: Nemotron-SFT-Math-v4 + OpenCodeReasoning"
echo "Starting from: pretrain checkpoint"
echo ""

# SFT Math + Code (100M tokens)
echo ">>> SFT Training (100M tokens)..."
uv run python -m m2r.train \
  --model simcot \
  --dtype bf16 --compile \
  --wandb-offline \
  --seq-len 2048 \
  --total-tokens 100000000 \
  --tokens-per-step 65536 \
  --lr 0.00005 --warmup 500 --weight-decay 0.1 --grad-clip 1.0 \
  --data-source huggingface \
  --dataset-name nvidia/Nemotron-SFT-Math-v4 \
  --tokenizer-type unicode \
  --wandb-project m2r-simcot-nemotron-full \
  --wandb-dir wandb-data \
  --wandb-run-name simcot-nemo-sft-100m \
  --log-every 100 \
  --eval-every 500

echo "=== SFT training complete ==="
