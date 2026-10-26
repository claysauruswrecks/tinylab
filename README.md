# FastSimCoT — Tiny Causal Language Model for Collapse Research

FastSimCoT is a minimal causal language model (8M parameters) designed to study the **collapse-to-repetition** failure mode in small transformers trained on math problem data. This research repository documents the full scientific process of identifying, diagnosing, and resolving this failure mode.

## Architecture

| Parameter        | Value              |
|------------------|--------------------|
| d_model          | 256                |
| n_layers         | 6                  |
| layer_types      | swa, swa, swa, swa, swa, swa |
| vocab_size       | 16,384 (Unicode byte encoder) |
| Active params    | ~8.0M              |
| Model size (bf16)| ~32 MB             |
| Attention        | Banded sliding window (128) |
| MLP              | GLU (SiLU-gated linear) |
| Readout          | Tied embeddings    |
| Loss             | Standard cross-entropy |

## Collapse-to-Repetition Failure Mode

FastSimCoT models trained with a Unicode byte tokenizer (vocab=16,384) consistently collapse to repeating a single rare Unicode character during autoregressive generation:

- **Pre-fix**: Model collapses to tokens like 4535 (U+11B7 Hangul Jamo), 3863 (U+0F17 Tibetan), 7123 (U+1BD3 Batak) — all rare Unicode codepoints with zero training signal.
- **Root cause**: The Unicode tokenizer produces raw UTF-8 byte tokens (0-255) plus rare Unicode codepoints (256-16383). Collapse tokens are always in the rare range, where the model has no training data.
- **Resolution**: Ban tokens > 255 during generation. This forces the model to choose from valid UTF-8 bytes, which have training signal. Result: collapse to common characters like 'r', 'a', 'Ò' instead of rare Unicode.

### Key Discoveries (V5-V19)

| Experiment | Change | Collapse Token | 5-Axis Score | Result |
|------------|--------|----------------|--------------|--------|
| V5 (baseline) | Teacher-forced, window=128 | 7184 (Old Permic) | ~3,159 | Collapsed |
| V6 (GRU seq loss) | GRU sequence training | 4535 (Hangul) | 685 | Collapsed |
| V8 (larger window) | Window=256 | 4535 (Hangul) | 2,786 | Collapsed |
| V11 (banned >255) | Ban tokens 256-16383 | 210 (Ò, valid byte) | 3,599 | **FIXED** |
| V12 (ASCII-only) | Ban tokens 128-16383 | 'r' (ASCII 114) | 4,096 | **BEST** |
| V15 (Xavier) | Xavier init + ASCII ban | Space (ASCII 32) | 4,260 | **PEAK** |
| V19 (PUA-safe) | Xavier + preserve PUA bytes | Space | ~3,966 | Good |

**5-Axis Score** = geometric mean of log-normalized: (1) training throughput, (2) inference throughput, (3) 1/best_val_loss, (4) 1/L3 footprint, (5) 1/parameter count.

### Stable Collapse Attractor

Token 4535 (U+11B7 Hangul Jamo 'ᆷ') appears across V6 and V8 — despite different architectures (GRU seq loss vs larger window). This suggests token 4535 is a **stable collapse attractor** inherent to the model architecture and data, not a specific training procedure.

## Quick Start

### Installation

```bash
cd m2r
uv sync --extra dev
```

### Training

```bash
# Train baseline FastSimCoT (teacher-forced, no banned tokens)
python -m m2r.train --model fastsimcot --wandb-project fastsimcot-baseline

# Train with banned tokens (prevents collapse to rare Unicode)
python -m m2r.train --model fastsimcot --banned-tokens 256-16383

# Train with ASCII-only (bans all non-ASCII)
python -m m2r.train --model fastsimcot --banned-tokens 128-16383

# Train with Xavier initialization + ASCII-only
python scripts/train_fastsimcot_v15_xavier_init.py
```

### Inference

```python
from m2r.config import ModelConfig
from m2r.model.fast_simcot_model import FastSimCoTModel
from m2r.infer import generate

# Load model
cfg = ModelConfig()
model = FastSimCoTModel(cfg)
state = torch.load("checkpoints/final/fastsimcot-banned255.pt", weights_only=True)
model.load_state_dict({k: v for k, v in state.items() if not k.startswith("_mem_buf") and not k.startswith("_aux")})

# Generate (with banned tokens)
model.config.banned_tokens = tuple(range(256, 16384))
output = generate(model, prompt_tokens, tokenizer, max_new_tokens=50)
```

## Inference via OpenAI-Compatible API

```bash
# Start the API server
python -m m2r.api_server --checkpoint checkpoints/final/fastsimcot-banned255.pt --port 8000

# Query the model
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{
    "model": "littlemachines/fastsimcot-banned255",
    "messages": [{"role": "user", "content": "Solve: 2 + 2 = ?"}],
    "max_tokens": 100,
    "temperature": 0.7
  }'
```

## Project Structure

```
m2r/
  config.py          # ModelConfig, DataConfig, TrainConfig
  model/
    fast_simcot_model.py  # FastSimCoT model (SWA-only)
    core.py              # Block, body, forward
    swa.py               # SlidingWindowAttention
    banded_swa.py        # BandedSlidingWindowAttention
    mixin.py             # TiedReadoutMixin (applies banned tokens)
  train/
    main.py              # Training entry point
    cli.py               # CLI argument parser
    loop.py              # Training loop
    config.py            # Config assembly
    model_kwargs.py      # Model kwargs builder
  data/
    dataset.py           # TokenizedDataset
    tokenizer.py         # UnicodeTokenizer
    special_tokens.py    # PUA special tokens
  bench/                 # Benchmark suites
  infer.py               # Inference utilities
  api_server.py          # OpenAI-compatible API server
scripts/
  train_fastsimcot_v11_banned.py   # Banned tokens experiment
  train_fastsimcot_v12_ascii_only.py  # ASCII-only experiment
  train_fastsimcot_v15_xavier_init.py  # Xavier init experiment
  train_fastsimcot_v19_pua_safe.py    # PUA-safe experiment
  prepare_final_checkpoints.py       # Strip training state, save clean checkpoints
  monitor_training.py                # Early-stopping monitor
checkpoints/final/                   # Clean inference-ready checkpoints
docs/
  whitepaper_fastsimcot.md           # Research whitepaper
wiki/
  concepts/fastsimcot-collapse-experiment-suite.md
  articles/fastsimcot-collapse-experiment-results.md
```

## Results Summary

| Model | Checkpoint | Best Val Loss | 5-Axis Score | Throughput |
|-------|-----------|---------------|--------------|------------|
| FastSimCoT-Xavier (V15) | `final_fastsimcot_xavier.pt` | 0.7490 | 4,260 | ~253k tok/s |
| FastSimCoT-ASCII-only (V12) | `final_fastsimcot_ascii_only.pt` | 0.0635 | 4,096 | ~266k tok/s |
| FastSimCoT-Banned255 (V11) | `final_fastsimcot_banned255.pt` | 0.0635 | 3,599 | ~253k tok/s |
| FastSimCoT-v4 | `final_fastsimcot_v4.pt` | 0.0390 | 2,766 | ~185k tok/s |
| FastSimCoT-v3 | `final_fastsimcot_v3.pt` | 0.0635 | 1,825 | ~105k tok/s |
| SimCoT | `final_simcot.pt` | 0.0390 | 568 | ~40k tok/s |

## Requirements

- Python 3.11+
- PyTorch 2.5+ (CPU)
- tokenizers, transformers
- wandb (optional, for experiment tracking)
- pyyaml, safetensors

## Installation

```bash
cd m2r
uv sync --extra dev
```

## License

MIT License — see [LICENSE](LICENSE) for details.

## Research Citations

- AMX Reasoning paper: "Tiny reasoning LLMs on a single core"
- FastSimCoT collapse research: documented in `docs/whitepaper_fastsimcot.md` and `wiki/`
- 5-axis scoring: geometric mean of training throughput, inference throughput, inverse val loss, inverse L3 footprint, inverse parameter count
