# M2R — Tiny Causal Language Model for Single-Core AMX Training

M2R is a minimal causal language model architecture designed to train efficiently
on a single CPU core with Intel AMX acceleration. It uses a hybrid attention
mechanism combining sliding-window attention and gated linear attention.

## Architecture (v0)

| Parameter        | Value              |
|------------------|--------------------|
| d_model          | 256                |
| n_layers         | 6                  |
| layer_types      | swa, lin, swa, lin, swa, lin |
| vocab_size       | 131,072            |
| Active params    | ~3.3M              |
| Model size (bf16)| ~15 MB             |
| Attention        | Sliding window (256) + linear gated |
| MLP              | GLU (SiLU-gated linear) |
| Readout          | Tied embeddings    |
| Loss             | Sampled softmax with importance correction |

## Quick Start

```python
from m2r.config import ModelConfig
from m2r.model.core import Model

cfg = ModelConfig()          # v0 defaults
model = Model(cfg)           # build

print(f"Parameters: {model.stored_params():,}")
```

## Training

```bash
# Train v0 model
python -m m2r.train --model v0 --wandb-project m2r-v0

# Train v1 model
python -m v1 train --model v1 --wandb-project m2r-v1

# Override defaults
python -m m2r.train --lr 1e-3 --warmup 500 --total-tokens 1000000000
```

## Inference

```python
from m2r.infer import load_tokenizer, build_prompt, decode_generation, generate

tokenizer = load_tokenizer("unicode")
prompt = build_prompt("The quick brown fox", "unicode", tokenizer)
output = generate(model, prompt, tokenizer, max_new_tokens=50)
print(decode_generation(output, "unicode", tokenizer))
```

## Benchmarking

```bash
# Run all benchmarks
python -m m2r.bench.runners.grid --dry-run

# Run certification bench
python -m m2r.bench.runners.grid --cert-total-tokens 1000
```

## Make Targets

The `Makefile` provides convenience commands for training and benchmarking:

```bash
# Training
make train              # Train all model types (250M tokens)
make train-all          # Alias for train
make train-full         # Train v0-rlt on 3 datasets
make dry-run            # Preview commands without running

# Benchmarking
make bench              # Run full benchmark suite
make bench-smoke        # Quick smoke test (speed + layers + v1)
make bench-all          # All 16 model families

# RLT Grid Search
make rlt-grid-smoke     # RLT grid: 1M tokens, smoke test
make rlt-grid           # Full RLT grid search
```

All targets use `uv run` from the `m2r/` directory.

## Project Structure

```
m2r/
  config.py          # ModelConfig, DataConfig, TrainConfig
  model/
    core.py          # Block, LinearAttentionBlock, Model, V2Model, HybridModel
    swa.py           # SlidingWindowAttention
    lin_attn.py      # LinearAttention
    moe.py           # MoEMLP
    v1/              # V1 model architecture
  train/             # Training package (cli, loop, snapshot, eval, etc.)
  data/              # Dataset and tokenizer utilities
  bench/             # Benchmark suites and runners
  elicitation/       # Reasoning elicitation tools
  training/          # Training methods (STaR, TPT, Quiet-STaR, GRPO)
```

## Requirements

- Python 3.11+
- PyTorch 2.5+
- tokenizers, transformers
- wandb (optional, for experiment tracking)
- pyyaml, safetensors

## Installation

### Using uv (recommended)

```bash
cd m2r
uv sync --extra dev
```

### Using pip

```bash
cd m2r
pip install -e .
```

### CLI entry points

After installation, use the `m2r-infer` command for inference:

```bash
m2r-infer --checkpoint checkpoints/v0-rlt-best.pt --interactive
m2r-infer --prompt "What is 2+2?" --temperature 0.7
```

Or run modules directly:

```bash
python -m m2r.train --model v0 --wandb-project m2r-v0
python -m m2r.bench.runners.grid --dry-run
```

## License

MIT License — see [LICENSE](LICENSE) for details.

## Acknowledgments

Built on research from the AMX reasoning project. Architecture inspired by
single-core efficient transformer research.
