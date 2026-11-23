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
## SimCoT Inference Verification
# Start API server and test with curl

set -e
cd /Users/couchetard/openagent-workspace/private/tinylab

echo "=== SimCoT Inference Verification ==="

# Find latest checkpoint
CHECKPOINT=$(ls -t checkpoints/final_simcot*.pt | head -1)
echo "Using checkpoint: $CHECKPOINT"

# Start API server in background
echo "Starting OAI-compatible API server..."
uv run python -m m2r.api_server \
  --checkpoint "$CHECKPOINT" \
  --port 8000 &
SERVER_PID=$!
echo "Server PID: $SERVER_PID"

# Wait for server to start
sleep 5

# Test 1: Math reasoning
echo ""
echo ">>> Test 1: Math reasoning"
curl -s http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "simcot",
    "messages": [{"role": "user", "content": "What is the square root of 144?"}],
    "max_tokens": 100,
    "temperature": 0.7
  }' | python3 -m json.tool

# Test 2: Code generation
echo ""
echo ">>> Test 2: Code generation"
curl -s http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "simcot",
    "messages": [{"role": "user", "content": "Write a Python function to compute Fibonacci numbers"}],
    "max_tokens": 200,
    "temperature": 0.7
  }' | python3 -m json.tool

# Test 3: Open-ended text generation
echo ""
echo ">>> Test 3: Open-ended generation"
curl -s http://localhost:8000/v1/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "simcot",
    "prompt": "The future of artificial intelligence",
    "max_tokens": 150,
    "temperature": 0.8
  }' | python3 -m json.tool

# Stop server
echo ""
echo "Stopping server..."
kill $SERVER_PID 2>/dev/null || true
echo "=== Verification complete ==="
