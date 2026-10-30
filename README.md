# FastSimCoT — Tiny Causal Language Model for Collapse Research

FastSimCoT is a minimal causal language model (~18M parameters) designed to study the **collapse-to-repetition** failure mode in small transformers trained on math problem data. This research repository documents the full scientific process of identifying, diagnosing, and resolving this failure mode.

## Architecture

| Parameter        | Value                        |
|------------------|------------------------------|
| d_model          | 512                          |
| n_layers         | 6                            |
| layer_types      | swa, swa, swa, swa, swa, swa |
| vocab_size       | 16,384 (Unicode byte encoder) |
| Stored params    | ~17.9M                       |
| Model size (bf16)| ~72 MB                       |
| Attention        | Banded sliding window (256)  |
| MLP              | GLU (SiLU-gated linear)      |
| Readout          | Tied embeddings              |
| Memory           | GRU cell (d_mem=512)         |
| Loss             | Cross-entropy (sequence-level) |

## What is Collapse-to-Repetition?

FastSimCoT models trained with a Unicode byte tokenizer (vocab=16,384) consistently collapse to repeating a single rare Unicode character during autoregressive generation. This is a failure mode where the model produces no meaningful output — just one character repeated thousands of times.

### The Fix

1. **Unicode byte encoding**: The tokenizer produces raw UTF-8 byte tokens (0-255) plus rare Unicode codepoints (256-16383). The collapse tokens are always in the rare range where the model has no training signal.

2. **PUA-safe token bans**: Ban tokens 256-16383 during generation. This forces the model to choose from valid UTF-8 bytes (0-127) plus PUA special token bytes (128-142, 176, 243) which have training signal.

3. **Sequence-level GRU training**: Train the GRU memory on the full sequence (not just the last token) so the GRU learns to handle multi-step input, matching autoregressive generation.

## Quick Start

### Installation

```bash
uv sync --extra dev
```

### Training

```bash
# Train with GRU sequence loss, banned tokens, and weighted 5-axis scoring
python scripts/train_fastsimcot_v33.py

# Or train directly via CLI
uv run python -m m2r.train \
  --model fastsimcot \
  --tokenizer-type unicode \
  --banned-tokens 256-16383 \
  --d-model 512 \
  --n-layers 6 \
  --window 256 \
  --lr 0.0001 \
  --warmup 1000 \
  --total-tokens 50000000 \
  --tokens-per-step 1024 \
  --data-source local \
  --data-file /path/to/math.parquet \
  --init-scheme xavier \
  --gru-sequence-loss
```

### Inference

```python
import torch
from m2r.config import ModelConfig
from m2r.model.fast_simcot_model import FastSimCoTModel

# Load model
cfg = ModelConfig(d_model=512, n_layers=6, d_ff=1024, window=256, vocab_size=16384)
model = FastSimCoTModel(cfg, n_layers=6, d_mem=512, gru_sequence_loss=True)

state = torch.load("checkpoints/final_fastsimcot__d512__6l512__lr5e-05__uni__64__20261026_1708.pt", weights_only=True)
model.load_state_dict(state["model_state"], strict=False)

# Generate with banned tokens
model.banned_tokens = tuple(range(256, 16384))
model.eval()

# Use m2r.infer.generate for autoregressive generation
```

### Inference via OpenAI-Compatible API

```bash
# Start the API server
uv run python -m m2r.api_server \
  --checkpoint checkpoints/final_fastsimcot__d512__6l512__lr5e-05__uni__64__20261026_1708.pt \
  --model-type fastsimcot \
  --banned-tokens 256-16383 \
  --port 8000

# Query the model
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "m2r",
    "messages": [{"role": "user", "content": "Solve: 2 + 2 = ?"}],
    "max_tokens": 100,
    "temperature": 0.7
  }'
```

## Experiment History

| Version | Change | Result |
|---------|--------|--------|
| V5-V23 | BPE tokenizer (NVIDIA Nemotron) | Complete collapse to rare Unicode |
| V27 | Unicode tokenizer + banned tokens | Partial fix, still collapses |
| V32 | Unicode + PUA-safe bans + d_model=512 | First non-zero ICL accuracy (0.020) |
| V33 | GRU sequence loss (in progress) | Training with full-sequence loss |

See `m2r/docs/whitepaper_fastsimcot.md` and `wiki/concepts/fastsimcot-collapse-experiment-suite.md` for the full experiment history.

## Project Structure

```
m2r/
  config.py          # ModelConfig, DataConfig, TrainConfig
  model/
    fast_simcot_model.py  # FastSimCoT model (SWA + GRU)
    core.py              # Block, body, forward
    swa.py               # SlidingWindowAttention
    banded_swa.py        # BandedSlidingWindowAttention
    mixin.py             # TiedReadoutMixin (applies banned tokens)
  train/
    main.py              # Training entry point
    cli.py               # CLI argument parser
    loop.py              # Training loop
    config.py            # Config assembly
    models.py            # Model registry and factory
    model_kwargs.py      # Model kwargs builder
  data/
    dataset.py           # TokenizedDataset
    tokenizer.py         # UnicodeTokenizer
    byte_tokenizer.py    # Byte tokenizer
    special_tokens.py    # PUA special tokens
  bench/                 # Benchmark suites
  infer.py               # Inference utilities
  api_server.py          # OpenAI-compatible API server
scripts/
  train_fastsimcot_v33.py  # GRU sequence loss training
m2r/docs/
  whitepaper_fastsimcot.md # Research whitepaper
```

## Requirements

- Python 3.12+
- PyTorch 2.14+ (CPU)
- tokenizers, transformers
- wandb (optional, for experiment tracking)

## License

MIT License — see [LICENSE](LICENSE) for details.

## Research

This work is part of the **littlemachines** research program. See the whitepaper for full methodology and results.
