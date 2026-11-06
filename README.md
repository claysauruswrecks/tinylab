# tinylab

Tiny causal language models trained on single-core CPU hardware.

**Built on:** [amx-reasoning-v1-instruct](https://github.com/0xgang/amx-reasoning-v1-instruct), [LittleLearner](https://github.com/nousresearch/LittleLearner), [FastSimCoT](https://github.com/0xgang/fast-simcot).

## Quick start

```bash
pip install tinylab
```

```python
from tinylab.model import Model
from tinylab.config import ModelConfig

config = ModelConfig(d_model=256, n_layers=6, vocab_size=16384, max_seq_len=4096)
model = Model(config)
print(f"Parameters: {sum(p.numel() for p in model.parameters()):,}")
```

## What this is

tinylab is a research codebase for training and studying tiny causal language models
(under 10M parameters). It focuses on:

- **Single-core CPU training** — optimized for Apple Silicon AMX (Advanced Matrix
  Extension) acceleration via PyTorch's MPS backend
- **Structured state-space models** — hybrid architectures mixing linear attention,
  sliding window attention, and SSM blocks
- **Reasoning-aware training** — SimCoT, FastSimCoT, and GRPO-based RL training loops
  for reasoning and chain-of-thought capabilities
- **Benchmarking** — 40+ test suites covering loss, perplexity, reasoning, and
  architecture-specific evaluation

## What it builds on

tinylab extends prior work in tiny LM training:

- **amx-reasoning-v1-instruct** — the first tiny LM trained with AMX acceleration
  for reasoning tasks
- **LittleLearner** — the foundational training infrastructure for sub-10M parameter
  models
- **FastSimCoT** — structured state-space model research for efficient reasoning

See the [wiki](wiki/) for detailed architecture documentation and training methodology.

## How to cite

If you use this codebase in your work, please cite it:

```bibtex
@software{tinylab2026,
  author = {Gang, 0x},
  title = {tinylab: Tiny causal language models on single-core CPU},
  year = {2026},
  url = {https://github.com/0xgang/tinylab},
  version = {0.1.0},
  license = {MIT}
}
```

A machine-readable citation file is included as [`CITATION.cff`](CITATION.cff).

## Model variants

tinylab supports 16+ model architectures, all in [`tinylab/model/`](tinylab/model/):

| Model | Description |
|-------|-------------|
| `Model` | Base hybrid model with linear + SWA attention blocks |
| `V2Model` | V2 architecture with improved block structure |
| `SimCoTModel` | Structured state-space model with chain-of-thought |
| `SimCoTAllSWAModel` | All-SWA variant of SimCoT |
| `SimV1Model` | First SimCoT iteration |
| `FastSimCoTModel` | Optimized SimCoT with GRU cells |
| `FastSimCoTV2Model` | FastSimCoT v2 with improved gating |
| `HybridModel` | Hybrid architecture with GRU readout |
| `HybridV2Model` | Hybrid v2 with refined GRU |
| `HybridV3Model` | Hybrid v3 with GRU readout mixin |
| `CoconutModel` | Coconut architecture variant |
| `CodiModel` / `CodiAllSWAModel` | Codi attention variants |
| `LotusModel` | Lotus pooling attention |
| `RLTModel` | Recursive linear transformer |
| `UltraModel` / `UltraBlock` | Ultra-structured blocks |
| `SandwichModel` | Sandwich-structured blocks |
| `BestBlockModel` / `BestBlock` | Best-performing architecture |
| `CompositionModel` | Compositional architecture |
| `FPRMModel` | Fixed-point recurrent model |
| `SpecRouterModel` / `SpecRouterBlock` | Speculative routing blocks |
| `ChainPoolModel` / `ChainPoolBlock` | Chain pooling blocks |
| `AdaptiveSoftmaxModel` | Adaptive softmax head variant |

## Training

### Training pipeline

`tinylab/train/` — training loop, evaluation, metrics, and checkpointing:

- `train_loop.py` — main training loop with gradient accumulation
- `eval_loop.py` — evaluation and metric tracking
- `metrics.py` — loss, perplexity, accuracy metrics
- `snapshot.py` — model checkpoint saving/loading
- `data_loader.py` — streaming data loading
- `data_sampler.py` — curriculum and batch sampling
- `warmup.py` — learning rate warmup scheduling

### RL trainers

`tinylab/training/trainers/` — reinforcement learning training methods:

- `grpo_trainer.py` — Group Relative Policy Optimization (GRPO)
- `star_trainer.py` — Self-Tuning Alignment via Reinforcement learning
- `quiet_star_trainer.py` — Quiet STAR variant
- `tpt_trainer.py` — Test-Time Planning/Training
- `critic_free_rl_trainer.py` — Critic-free RL baseline

### Logging

Training logs are saved to the `logs/` directory (gitignored). W&B logging is
configured via `WANDB_API_KEY` in `.env`.

## Benchmarking

Run the benchmark harness:

```bash
python -m tinylab.bench.looping_benchmark \
    --model tinylab \
    --checkpoint checkpoints/final_v0__1l128__bpe__4096__20261017_0803.pt \
    --suite loss_functions
```

### Suite files

40+ test suites in `tinylab/bench/suites/`:

- **Loss functions** — cross-entropy, focal, label smoothing
- **Mixture of experts** — MoE routing quality, load balancing
- **All families** — cross-architecture comparison
- **Swa** — sliding window attention patterns
- **Attention** — attention head analysis
- **Spec router** — speculative routing benchmarks
- **Grpo** — RL training benchmarks
- **Simcot** — SimCoT-specific evaluation

### Runners

- `run_bench.py` — main benchmark runner
- `run_bench_sweep.py` — sweep across configurations
- `run_bench_single.py` — single model evaluation
- `certification_bench.py` — certification benchmarks

## Project structure

```
tinylab/
├── tinylab/                  # Package
│   ├── __init__.py           # Package entry point
│   ├── config.py             # ModelConfig, default hyperparameters
│   ├── api_server.py         # OpenAI-compatible API server
│   ├── model/                # Model architectures (27 files)
│   │   ├── core.py           # Base Model, Block, HybridModel
│   │   ├── simcot_model.py   # SimCoTModel
│   │   ├── fast_simcot_model.py  # FastSimCoTModel
│   │   ├── moe.py            # MoEMLP, MoRRouter
│   │   └── ...
│   ├── train/                # Training infrastructure
│   │   ├── train_loop.py     # Main training loop
│   │   ├── eval_loop.py      # Evaluation
│   │   ├── metrics.py        # Metrics
│   │   └── snapshot.py       # Checkpointing
│   ├── training/             # RL trainers
│   │   └── trainers/         # GRPO, STAR, TPT, KLPO
│   ├── bench/                # Benchmarking
│   │   ├── looping_benchmark.py  # Main harness
│   │   ├── suites/           # 40+ test suites
│   │   └── runners/          # Benchmark runners
│   ├── data/                 # Data utilities
│   └── utils/                # Shared utilities
├── scripts/                  # Training and utility scripts
├── plans/                    # Project planning documents
├── wiki/                     # Documentation wiki
├── checkpoints/              # Model checkpoints (gitignored)
├── pyproject.toml            # Package configuration
├── .gitignore
└── README.md
```

## License

MIT License — see [`LICENSE`](LICENSE).

## Acknowledgments

tinylab builds on research and infrastructure from:

- [amx-reasoning-v1-instruct](https://github.com/0xgang/amx-reasoning-v1-instruct) — AMX acceleration for tiny LMs
- [LittleLearner](https://github.com/nousresearch/LittleLearner) — tiny LM training infrastructure
- [FastSimCoT](https://github.com/0xgang/fast-simcot) — structured state-space models for reasoning
- [PyTorch](https://pytorch.org/) — deep learning framework
- [W&B](https://wandb.ai/) — experiment tracking
