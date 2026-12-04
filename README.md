# tinylab

Tiny causal language models for CPU training and CPU inference.

## Quick start

Clone the repo, install dependencies, and download datasets:

```bash
git clone https://github.com/claysauruswrecks/tinylab.git
cd tinylab
uv sync --dev
bash scripts/dl-datasets.sh
```

Run the main training pipeline:

```bash
make train-composition-optimized
```

This runs a 27-stage pipeline (50M tokens pretrain + 100M tokens SFT reasoning,
~2.04B total) with d_model=256, 3 layers, 3 rounds, window=128, Muon optimizer,
MoL, MOR router, LoGo attention, and torch.compile max-autotune.

## What this is

tinylab is a research codebase for developing, training, and evaluating tiny
causal language models. It is optimized for **CPU training and
inference** on Apple M-series chips, Intel Xeon, and other server-class CPUs.

It builds on the ideas from [Diamos AMX paper](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct)
and extends it with:

- **CompositionV3** — the flagship architecture: a looped transformer with
  LoGo (local-global) attention. The 128-token sliding window attends to all
  tokens inside the context window (16k to 128k / 131,072+). Sublinear scaling
  comes from Mamba-3 SSD layers (with Mamba-2 compatibility). Each layer uses a fused GLU MLP.
- **Input re-injection** — DeepLoop-style skip connections with a learnable
  boundary operator that re-injects the anchor layer (layer 0) output into
  every looped round.
- **LoGo attention** — two coupled branches: a local sliding-window branch
  and a global Mamba-3 SSD branch (with Mamba-2 compatibility). A learned gate weights them dynamically
  per token. Supports YaRN / NTK context extension on the local branch.
- **Mixture of Layers (MoL)** — 4 thin expert layers with k_active gating
  (arXiv:2605.09516).
- **Normalized Unicode byte encoder** — namespaced atomic special tokens.
- **torch.compile support** — full forward+loss compilation with
  `--compile --compile-mode max-autotune`.

See the [wiki](wiki/) for detailed architecture documentation and training methodology.

## How to cite

If you use this codebase in your work, please cite it:

```bibtex
@software{tinylab2026,
  author = {Richardson, Clay},
  title = {tinylab: Tiny causal language models on CPU},
  year = {2026},
  url = {https://github.com/claysauruswrecks/tinylab},
  version = {0.1.0},
  license = {MIT}
}
```

A machine-readable citation file is included as [`CITATION.cff`](CITATION.cff).

## Model registry

tinylab registers 18 model families in `tinylab/train/models.py`:

| Family | Class | Notes |
|--------|-------|-------|
| `v0` | `Model` | Base hybrid: SWA + linear attention blocks (see [Diamos AMX paper](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct)) |
| `v1` | `V1Model` | Unicode tokenizer, banded SWA + vectorized linear |
| `v2` | `V2Model` | All linear attention blocks |
| `hybrid` | `HybridModel` | 3 SWA + 3 linear, GRU readout |
| `hybridv2` | `HybridV2Model` | Refined GRU readout |
| `hybridv3` | `HybridV3Model` | GRU readout mixin |
| `composition` | `CompositionModel` | Sandwich + DeepLoop, LoGo, MoL, re-injection |
| `v0-coconut` | `CoconutModel` | Latent token architecture |
| `v0-rlt` | `RLTModel` | Recursive linear transformer |
| `v0-looped-sandwich` | `SandwichModel` | Looped depth with early exit |
| `v0-fprm` | `FPRMModel` | Fixed-point recurrent model |
| `simcot` | `SimCoTModel` | Structured SSM with chain-of-thought |
| `simcot-allswa` | `SimCoTAllSWAModel` | All-SWA SimCoT |
| `simv1` | `SimV1Model` | First SimCoT iteration |
| `lotus` | `LotusModel` | Pooling attention |
| `codi` | `CodiModel` | Codi attention |
| `codi-allswa` | `CodiAllSWAModel` | All-SWA Codi |
| `chain-pool` | `ChainPoolModel` | Chain pooling blocks |

## Training

### CLI

After installing with `uv sync --dev`, run:

```bash
tinylab-train --model composition --config experiments/composition-d256-l3-r3-w128-optimized.yaml
```

### Makefile targets

The project ships a Makefile with 100+ targets. Key ones:

| Target | What it does |
|--------|-------------|
| `make train-all` | Run 500k-token grid of ~222 experiments |
| `make train-fast` | Select top-10 by composite score, re-run at 1B tokens |
| `make train-top` | Train best model at 5 epochs |
| `make train-composition-optimized` | CompositionV3: d256 l3 r3 w128, Muon+MoL+MOR+LoGo+compile |
| `make train-composition-optimized-smoke` | 27 stages, 1M tokens each (smoketest) |
| `make train-composition-optimized-infer` | Verify MoL/LoGo config, DRY-C + LZ penalties |
| `make train-pipeline` | train-all → train-fast → train-top |
| `make bench` | Run full suite of quick benchmarks |
| `make bench-all` | All 54 suites, run twice (no-compile + compile) |
| `make bench-composition-seq-sweep` | Composition seq_len 4k→128k (compiled + uncompiled) |
| `make bench-composition-full-frontier-sweep` | All components sweep: Spark, Hapax, LoGo, MoL, etc. |
| `make bench-composition-logo-sweep` | LoGo attention sweep |
| `make test-all` | Unit tests only |
| `make integrate-all` | 16 integration tests (checkpoints required) |

### Training infrastructure

`tinylab/train/` — training loop, evaluation, metrics, and checkpointing:

- `main.py` — CLI entry point
- `loop.py` — main training loop with gradient accumulation
- `eval.py` — evaluation and metric tracking
- `metrics.py` — loss, perplexity, accuracy metrics
- `snapshot.py` — model checkpoint saving/loading
- `trainers.py` — training method factory (TPT, Quiet-STaR, GRPO, Critic-Free RL)
- `optimizers.py` — optimizer selection (AdamW, Lion, Muon, etc.)
- `scheduler.py` — learning rate scheduling

### RL trainers

`tinylab/training/trainers/` — reinforcement learning methods:

- `grpo_trainer.py` — Group Relative Policy Optimization (GRPO)
- `star_trainer.py` — Self-Tuning Alignment via Reinforcement learning
- `quiet_star_trainer.py` — Quiet STAR variant
- `tpt_trainer.py` — Test-Time Planning/Training
- `critic_free_rl_trainer.py` — Critic-free RL baseline
- `score_center.py` — score centering utilities

### Logging

Training logs are saved to the `logs/` directory (gitignored). W&B logging is
configured via `WANDB_API_KEY` in `.env` — copy `env.example` to `.env` and fill
in your keys.

## Benchmarking

Run the benchmark harness:

```bash
python -m tinylab.bench.runners.grid --config <yaml> --total-tokens 500000
```

Or use the Makefile:

```bash
make bench-all          # All 54 suites, run twice
make bench-composition-seq-sweep   # Composition seq_len 4k→128k
```

### Suite files

54 suite files in `tinylab/bench/suites/`:

- **Loss functions** — cross-entropy, focal, label smoothing, adaptive softmax
- **Mixture of experts** — MoE routing quality, load balancing, entropy
- **All families** — cross-architecture comparison
- **Swa** — sliding window attention patterns
- **Attention** — LoGo, NoPE, WASI attention benchmarks
- **Spec router** — speculative routing benchmarks
- **RL** — GRPO, training methods
- **Speed** — forward/backward latency, throughput scaling
- **Context extension** — YaRN, NoPE, rope_window
- **Compiled** — torch.compile impact analysis
- **Data pipeline** — byte tokenizer, dataloader throughput
- **Composition** — ablation, frontier methods, logo/MoL sweep

### Runners

- `grid.py` — main grid sweep runner
- `parallel_grid.py` — parallel grid with `WORKERS=N`
- `certification_bench.py` — certification benchmarks
- `grid_bench.py` — component-level benchmarks

## Project structure

```
tinylab/
├── tinylab/                  # Package
│   ├── __init__.py           # Package entry point (v0.1.0)
│   ├── __main__.py           # `python -m tinylab` entry
│   ├── config.py             # ModelConfig, Config, default hyperparameters
│   ├── catalog.py            # Model catalog registry
│   ├── infer.py              # Inference CLI (`tinylab-infer`)
│   ├── api_server.py         # OpenAI-compatible API server
│   ├── model/                # Model architectures (49 .py files)
│   │   ├── core.py           # Model, V2Model, Block, LinearAttentionBlock
│   │   ├── composition_model.py   # CompositionModel (CompositionV3)
│   │   ├── logo_attention.py      # LoGoAttention (local + SSD global)
│   │   ├── ssd.py                # SSD (Mamba-3 chunkwise attention, Mamba-2 compatible)
│   │   ├── hybrid_global_mol.py  # HybridGlobalMoL (MoL + LoGo coupling)
│   │   ├── mixture_of_layers.py  # MoL: SplitStage, ThinBlock, SparseDispatch
│   │   ├── swa.py              # SlidingWindowAttention
│   │   ├── moe.py              # MoEMLP, MoRRouter
│   │   └── ...
│   ├── train/                # Training infrastructure
│   │   ├── main.py           # CLI entry point
│   │   ├── loop.py           # Main training loop
│   │   ├── eval.py           # Evaluation
│   │   ├── metrics.py        # Metrics
│   │   ├── snapshot.py       # Checkpointing
│   │   ├── trainers.py       # Training method factory
│   │   └── optimizers.py     # Optimizer selection
│   ├── training/             # RL trainers
│   │   └── trainers/         # GRPO, STAR, TPT, Critic-Free
│   ├── bench/                # Benchmarking
│   │   ├── runners/          # Grid, parallel grid, certification
│   │   ├── suites/           # 54 suite files
│   │   └── utils/            # Benchmark utilities
│   ├── data/                 # Data pipeline (12 .py files)
│   │   ├── byte_tokenizer.py # Normalized Unicode byte encoder
│   │   ├── tokenizer.py      # BPE tokenizer
│   │   └── special_tokens.py # Namespaced atomic special tokens
│   ├── elicitation/          # Trace generation, filtering, retraining
│   └── inference/            # API server, composition server
├── scripts/                  # 90 utility and profiling scripts
├── experiments/              # 45 YAML experiment configs
├── wiki/                     # Documentation wiki (333 pages)
├── benchmarks/               # Benchmark outputs (gitignored)
├── checkpoints/              # Model checkpoints (gitignored)
├── pyproject.toml            # Package configuration
├── Makefile                  # 100+ make targets
├── CITATION.cff              # Machine-readable citation
├── LICENSE                   # MIT License
└── README.md
```

## License

MIT License — see [`LICENSE`](LICENSE).

## Acknowledgments

Originally written 100% local artisanal (M4 Max 48G) with [unsloth/Qwen3.6-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF):
```bash
/opt/homebrew/bin/llama-server \
  --alias "qwen36-35b-a3b-q6k" \
  --log-verbosity 3 \
  --cache-type-k q8_0 \
  --cache-type-v q8_0 \
  --kv-unified \
  --threads 16 \
  --threads-batch 16 \
  --spec-type draft-mtp,ngram-mod \
  --spec-ngram-mod-n-match 24 \
  --spec-ngram-mod-n-min 48 \
  --spec-ngram-mod-n-max 64 \
  --spec-draft-n-max 24 \
  --spec-draft-n-min 4 \
  --spec-draft-p-min 0.6 \
  --spec-draft-ngl all \
  --batch-size 16384 \
  --cache-prompt \
  --cache-ram 4096 \
  --cache-reuse 256 \
  --ctx-size 131072 \
  --dry-allowed-length 2 \
  --dry-base 1.75 \
  --dry-multiplier 0.0 \
  --flash-attn on \
  --frequency-penalty 0.0 \
  --host $LLAMA_HOST \
  --jinja \
  --metrics \
  --min-p 0.0 \
  --model $MODEL \
  --n-gpu-layers all \
  --parallel 1 \
  --port $LLAMA_PORT \
  --presence-penalty 0.0 \
  --reasoning off \
  --no-reasoning-preserve \
  --reasoning-budget 0 \
  --repeat-last-n 12000 \
  --repeat-penalty 1.0 \
  --temp 0.75 \
  --timeout 3600 \
  --top-k 20 \
  --top-p 0.9 \
  --ubatch-size 4096
```

tinylab builds on research and infrastructure from:

- [amx-reasoning-v1-instruct](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct) - AMX acceleration for tiny LMs (vendored in `vendor/amx-reasoning-v1-instruct/`)
- [littlecurriculum-filter](https://github.com/littlelearner-ll/littlecurriculum-filter) - tiny LM training infrastructure (vendored in `vendor/littlecurriculum-filter/`)
- [Fixed-Point Reasoners paper](https://arxiv.org/abs/2606.18206) (vendored in `vendor/fprm/`)

### Research papers

tinylab implements or draws from the following published research:

**State space / linear attention:**
- [arXiv:2405.21060](https://arxiv.org/abs/2405.21060) — Mamba-2 (Selective State Space Models) — Gu & Dao
- [arXiv:2006.16236](https://arxiv.org/abs/2006.16236) — Linformer (Linear Attention) — Wang et al.
- [arXiv:2106.12481](https://arxiv.org/abs/2106.12481) — Performers (Kernelized Linear Attention) — Choromanski et al.

**Attention architectures:**
- [arXiv:2608.29539](https://arxiv.org/abs/2608.29539) — LoGo (Dynamic Local-Global Attention Coupling)
- [arXiv:2510.09160](https://arxiv.org/abs/2510.09160) — WASI Attention
- [arXiv:2602.06183](https://arxiv.org/abs/2602.06183) — Venom (2:4 Activation Sparsity)

**Mixture / routing:**
- [arXiv:2605.09516](https://arxiv.org/abs/2605.09516) — Mixture of Layers (MoL) — Ternovtsii & Bilak
- [arXiv:2505.10860](https://arxiv.org/abs/2505.10860) — DeepSeekMoE (Normalized Sigmoid Gating) — Yang et al.

**Looped / recurrent architectures:**
- [arXiv:2609.19107](https://arxiv.org/abs/2609.19107) — Boundary Operators — Chen, Vegesna, Dahal, Wilson (Q Labs)
- [arXiv:2602.11451](https://arxiv.org/abs/2602.11451) — LoopFormer (Iterative Supervision)
- [arXiv:2412.06769](https://arxiv.org/abs/2412.06769) — Coconut (Latent Token Looping) — Hao et al.

**Training methods:**
- [arXiv:2301.13753](https://arxiv.org/abs/2301.13753) — Quiet-STaR — Lin et al.
- [arXiv:2511.05743](https://arxiv.org/abs/2511.05743) — Hapax — Sahin et al.
- [arXiv:2509.22358](https://arxiv.org/abs/2509.22358) — Stochastic Activations
- [arXiv:2506.06644](https://arxiv.org/abs/2506.06644) — SparkMLP (CPU MLP optimization)

**Data / curriculum:**
- [arXiv:2608.13545](https://arxiv.org/abs/2608.13545) — LittleLearner (Qwen3-dense on K-5 curriculum)
- [arXiv:1910.09362](https://arxiv.org/abs/1910.09362) — AMX — Damos et al.

**Embeddings / penalties:**
- [arXiv:2403.07221](https://arxiv.org/abs/2403.07221) — 4-Bit Colored Hashed Embeddings — Dettmers et al.
- [arXiv:2304.10611](https://arxiv.org/abs/2304.10611) — DRY (Contextual Repetition Penalty)
- [arXiv:2407.04811](https://arxiv.org/abs/2407.04811) — PQN (Positional Query Network)
