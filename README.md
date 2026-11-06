# tinylab — Tiny Causal Language Model

**tinylab** is a tiny causal language model (~3.3M active parameters) built for single-core AMX training. It recreates the architecture from the [amx-reasoning-v1-instruct](https://huggingface.co/amx-reasoning-v1-instruct) model, providing a clean, well-tested reference implementation for research and experimentation.

## Quick Overview

| Property | Value |
|---|---|
| Parameters | ~3.3M active (7.5M stored) |
| Model dimension | 256 |
| Layers | 6 (mix of SWA + Linear Attention) |
| Vocabulary | 16,384 tokens |
| Sequence length | Up to 32,768 |
| Size (bf16) | ~15 MB |
| License | MIT |

## Architecture

tinylab uses a hybrid attention pattern across its 6 layers:

```
Input → Tied Embedding → [Block₀, Block₁, Block₂, Block₃, Block₄, Block₅] → RMSNorm → Tied Output
```

Each block is either **Sliding Window Attention (SWA)** or **Linear Attention (Lin)**:

```
Layer 0: SWA    — 256-token sliding window with RoPE
Layer 1: Lin    — O(T) linear attention with gated decay
Layer 2: SWA    — Sliding window
Layer 3: Lin    — O(T) linear attention
Layer 4: SWA    — Sliding window
Layer 5: Lin    — O(T) linear attention
```

**Key design choices:**

- **Tied embeddings**: Output weight matrix is shared with input embedding (`W_OV = I`), saving memory
- **GLU MLP**: Each block uses a SiLU-gated linear unit (gate, up, down projections)
- **RMSNorm**: Pre-normalization on both attention and MLP branches
- **Sampled softmax**: Importance-corrected sampled softmax with negative pool for efficient training
- **MoE support**: Optional Mixture-of-Experts MLP in selected layers (off by default)

### Three Model Variants

| Model | Description |
|---|---|
| `Model` | V0 architecture: SWA + Lin mix, MoE support |
| `V2Model` | All LinearAttentionBlock layers, O(T) throughput |
| `HybridModel` | 3 SWA + 3 LinearAttention for balanced learning/speed |

## Installation

### Requirements

- Python 3.11+
- PyTorch 2.5+
- macOS (AMX) or Linux (CPU/GPU)

### From source

```bash
git clone https://github.com/your-org/tinylab.git
cd tinylab
uv sync
```

### With optional dependencies

```bash
# Development dependencies (pytest, numpy)
uv sync --extra dev

# Benchmarking dependencies
uv sync --extra bench
```

## Quickstart

```python
from tinylab.config import ModelConfig
from tinylab.model.core import Model

# Build the model with v0 defaults
cfg = ModelConfig()
model = Model(cfg)

# Verify parameter count
print(f"Parameters: {model.stored_params():,}")
# → Parameters: 7,492,448

# Run a forward pass
import torch
batch, seq = 1, 32
idx = torch.randint(0, cfg.vocab_size, (batch, seq))
mask = torch.tril(torch.ones(seq, seq)).unsqueeze(0)

loss = model.loss(idx, idx, mask)
print(f"Loss: {loss.item():.4f}")

# Save and load
torch.save(model.state_dict(), "checkpoint.pt")
model.load_state_dict(torch.load("checkpoint.pt", weights_only=True))
```

## Project Structure

```
tinylab/
├── tinylab/                    # Package source
│   ├── __init__.py         # Package entry, version
│   ├── config.py           # ModelConfig dataclass
│   ├── model/              # Model architectures
│   │   ├── core.py         # Block, Model, V2Model, HybridModel
│   │   ├── swa.py          # Sliding window attention
│   │   ├── lin_attn.py     # Linear attention (V0 style)
│   │   ├── linear_attention.py  # Linear attention (prefix-scan)
│   │   ├── mlp.py          # RMSNorm, GLU-MLP
│   │   ├── moe.py          # Mixture-of-Experts MLP
│   │   ├── rope.py         # Rotary position embeddings
│   │   └── adaptive_softmax.py  # Adaptive softmax head
│   └── data/               # Data utilities
├── bench/                  # Benchmarking harness
│   ├── launch.py           # Experiment launcher
│   └── experiments_*.yaml  # Experiment configs
├── pyproject.toml          # Build config (hatchling)
├── Makefile                # Common commands
└── README.md               # This file
```

## Training

tinylab is designed for single-core CPU training. The reference training loop uses PyTorch with optional `torch.compile` acceleration:

```python
from tinylab.model.core import Model
from tinylab.config import ModelConfig

model = Model(ModelConfig())
model.enable_compile("reduce-overhead")  # Optional: torch.compile

# Training loop with sampled loss
for batch in dataloader:
    idx, tgt, mask = batch
    loss = model.loss(idx, tgt, mask)
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()
```

## Benchmarking

Run the benchmarking harness:

```bash
# 1M smoke for every trainable family. Does not start the 20M grid.
python -m tinylab.bench.runners.launch --profile smoke --dry-run

# Full grid from the catalog. 20M tokens per row.
python -m tinylab.bench.runners.launch --profile grid --dry-run
```

## License

This project is licensed under the [MIT License](LICENSE).

## Acknowledgments

tinylab recreates the architecture from the [amx-reasoning-v1-instruct](https://huggingface.co/amx-reasoning-v1-instruct) model by GDiamos. The implementation is a clean-room recreation for research and educational purposes.
