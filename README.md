# tinylab

tinylab is a research codebase for developing, training, evaluating, and serving tiny causal language models. It is optimized for **CPU training and inference** on Apple M-series chips, Intel Xeon, and other server-class CPUs.

It builds on the ideas from [Diamos AMX paper](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct)
and extends them into a composable framework:

- **Architecture & component sweep** — sweeps models and components across training pipelines for custom performance.
- **CompositionV3** — the flagship architecture: a looped transformer with
  LoGo (local-global) attention. The 64-token sliding window attends to all
  tokens inside the context window (16k to 128k / 131,072+). Sublinear scaling
  comes from Mamba-3 SSD layers. Each layer uses a fused GLU MLP.
- **Input re-injection** — DeepLoop-style skip connections with a learnable
  boundary operator that re-injects the anchor layer (layer 0) output into
  every looped round.
- **LoGo attention** — two coupled branches: a local sliding-window branch
  and a global Mamba-3 SSD branch. A learned gate weights them dynamically
  per token. Supports YaRN / NTK context extension on the local branch.
- **Mixture of Layers (MoL)** — 4 thin expert layers with k_active gating
  (arXiv:2605.09516).
- **Block-routed MoE** — per-block expert selection with shared GEMM fusion,
  causal routing, and a growing expert bank (arXiv:2505.10860).
- **Normalized Unicode byte encoder** — namespaced atomic special tokens.
- **torch.compile support** — full forward+loss compilation with
  `--compile --compile-mode max-autotune`.
- **Hapax** — loss masking for induction-predictable tokens, zero compute overhead,
  masks ~31.7% of tokens by bigram matching (arXiv:2511.05743).
- **SparkMLP** — top-k activation masking on FFN hidden units, 2.5x FLOP reduction
  and 1.64-1.79x CPU speedup (arXiv:2506.06644).
- **Venom sparsity** — structured 2:4 activation sparsity, 1.4-1.7x CPU training speedup
  (arXiv:2602.06183).
- **Stochastic activations** — Bernoulli SiLU/ReLU mixture during pretrain, ReLU-only at
  inference. 90% FFN sparsity, 1.65x CPU speedup (arXiv:2509.22358).
- **Iterative supervision** — loss computed at every loop step with configurable weight
  schemes (final-only, equal, decay), enables depth extrapolation beyond training horizon
  (arXiv:2602.11451).
- **NoPE attention** — full causal attention without positional encoding. Develops implicit
  positional awareness through the causal mask alone. Logarithmic scaling for length
  extrapolation (SWAN, EMNLP 2025).
- **WASI attention** — SVD subspace iteration for compressed attention, 62x memory reduction
  and 2x FLOP reduction (arXiv:2510.09160).
- **LookupFFN** — replaces GEMM FFN with memory lookups via Hadamard projections and 4-bit
  colored hashed embeddings. 8x FLOP reduction, 2.51x CPU inference speedup (arXiv:2403.07221).

See the [wiki](wiki/) for detailed architecture documentation and training methodology.


## Quick start

Clone the repo, install dependencies, and download datasets:

```bash
git clone https://github.com/claysauruswrecks/tinylab.git
cd tinylab
uv sync --dev
bash scripts/dl-datasets.sh
```

Training logs are saved to the `logs/` directory (gitignored). W&B logging is
configured via `WANDB_API_KEY` in `.env` — copy `env.example` to `.env` and fill
in your keys.

Run the main training pipeline:

```bash
make train-composition-optimized
```

This command produces a 2.7m (2,794,246) parameter pretrained base model. Pretraining uses a 20-stage pipeline, 1 epoch on each context window length, scaling from 16k, 32k, 64k, 128k with 8x rope support for 1m.

Total (145.6B tokens, 52,107 toks/param) on MPS (M4 Max 100k-130k tok/s train) or CPU (M4 Max ~20k-27k tok/s).

Model config:
```yaml
model:
  d_ff: 256
  d_head: 64
  d_model: 256
  kv_heads: 1
  logo: true
  logo_anchor_local_mode: swa
  logo_looped_local_mode: ssd
  logo_local_window: null
  # SSD state dimension — Mamba-3 paper recommends C=N=P=d_head=64.
  # Current default is d_head//2=32; 64 is the optimal Mamba-3 setting.
  logo_n_state: 64
  # Time-step bounds for the SSM delta parameter.
  # Mamba-3 standard: dt_min=0.001, dt_max=0.1.
  logo_dt_min: 0.001
  logo_dt_max: 0.1
  # Chunk size for intra-chunk softmax attention in SSD.
  # Mamba-3 optimal: C=N=P=d_head=64.
  logo_local_chunk_size: 64
  logo_global_chunk_size: 64
  logo_reinject_chunk_size: 64  # Re-inject SSD (layer0_out cross-sequence mixing)
  # Default chunk size for LoGo global branch (used when logo_global_chunk_size is null).
  logo_chunk_size: 64
  # Window override for LoGo local branch (null = use model.window).
  logo_window: null
  logo_global_window: null
  n_layers: 3
  n_rounds: 2
  q_heads: 2
  rms_eps: 1e-6
  rope_base: 262144
  type: composition
  re_inject: true
  vocab_size: 256
  window: 64        # SWA window for non-logo mixer blocks
  # Mamba-3 alignment (arXiv:2603.15569)
  mamba3_mimo_rank: 2    # MIMO SSM rank (0=disabled/SISO, R=1=Mamba-2, R=2=Mamba-3)
  mamba3_trapezoidal: true  # Exponential-trapezoidal discretization
  mamba3_bc_norm: true      # RMS normalization after B,C projections
  # LoGo gate: learned MLP gate replaces fixed 50/50 blend.
  # Prevents SSD branch from dominating gradient flow (component collapse).
  # Gate initialized to sigmoid(0.5)~0.62, learns to weight local vs global.
  logo_gate: true
  # ContextNorm: head-wise RMSNorm per branch before blending.
  # Prevents magnitude mismatch so the gate learns span preference,
  # not just compensating for one branch being numerically larger.
  logo_ctx_norm: true
```

### Inference

Load and run a trained checkpoint with the CLI harness:

```bash
# Greedy decode from checkpoint
python -m tinylab.infer --checkpoint checkpoints/final_composition__d256__5l256__lr0p01__uni__16384__20261204_1229.pt --tokenizer-type unicode

# Sampled generation
python -m tinylab.infer --checkpoint checkpoints/final_composition__d256__5l256__lr0p01__uni__16384__20261204_1229.pt --temperature 0.7 --top-p 0.95

# Single prompt (non-interactive)
python -m tinylab.infer --checkpoint checkpoints/final_composition__d256__5l256__lr0p01__uni__16384__20261204_1229.pt --prompt "What is 2+2?"

# Interactive chat
python -m tinylab.infer --checkpoint checkpoints/final_composition__d256__5l256__lr0p01__uni__16384__20261204_1229.pt --interactive

# Evaluate on dataset samples
python -m tinylab.infer --checkpoint checkpoints/final_composition__d256__5l256__lr0p01__uni__16384__20261204_1229.pt --eval-samples 5
```

#### OpenAI-compatible API server

Run a local HTTP server exposing `/v1/chat/completions`:

```bash
python -m tinylab.api_server \
  --checkpoint checkpoints/final_composition__d256__5l256__lr0p01__uni__16384__20261204_1229.pt \
  --tokenizer-type unicode \
  --device cpu \
  --port 8000
```

Then call from any OpenAI-compatible client:

```bash
curl http://localhost:8000/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model":"tinylab","messages":[{"role":"user","content":"What is 2+2?"}]}'
```

Supported model types: `v0`, `v1`, `v2`, `hybrid`, `simcot`, `lotus`, `codi`, `composition`, `v0-coconut`, `v0-fprm`, `v0-rlt`, `v0-looped-sandwich`.

The server also exposes `/v1/models` (model listing) and `/health` (health check).


## How to cite

If you use this codebase in your work, please cite it:

```bibtex
@software{tinylab2026,
  author = {Richardson, Clay},
  title = {TinyLab: Tiny causal language models on CPU},
  year = {2026},
  url = {https://github.com/claysauruswrecks/tinylab},
  version = {0.1.0},
  license = {MIT}
}
```

A machine-readable citation file is included as [`CITATION.cff`](CITATION.cff).

## Model registry

tinylab registers 33 model families in `tinylab/catalog.py`:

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
| `fast-simcot` | `FastSimCoTModel` | Optimized SimCoT |
| `fast-simcot-v2` | `FastSimCoTV2Model` | Optimized SimCoT v2 |
| `simcot-allswa` | `SimCoTAllSWAModel` | All-SWA SimCoT |
| `simv1` | `SimV1Model` | First SimCoT iteration |
| `lotus` | `LotusModel` | Pooling attention |
| `codi` | `CodiModel` | Codi attention |
| `codi-allswa` | `CodiAllSWAModel` | All-SWA Codi |
| `chain-pool` | `ChainPoolModel` | Chain pooling blocks |
| `best-block` | `BestBlockModel` | Best single block (not trainable) |
| `spec-router` | `SpecRouterModel` | Speculative routing (not trainable) |
| `ultra` | `UltraModel` | Ultra-scale variant (not trainable) |

### Makefile targets

The project ships a Makefile with 100+ targets. Key ones:

| Target | What it does |
|--------|-------------|
| `make train-all` | Run 500k-token grid of ~222 experiments |
| `make train-fast` | Select top-10 by composite score, re-run at 1B tokens |
| `make train-top` | Train best model at 5 epochs |
| `make train-composition-optimized` | CompositionV3: d256 l5 r2 w128, Muon+MoL+LoGo+compile on MPS |
| `make train-composition-optimized-smoke` | 25 stages, 5M tokens each (smoketest) |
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
- `__main__.py` — `python -m tinylab.train` entry
- `cli.py` — CLI argument parsing
- `loop.py` — main training loop with gradient accumulation
- `eval.py` — evaluation and metric tracking
- `metrics.py` — loss, perplexity, accuracy metrics
- `metrics_struct.py` — metric data structures
- `snapshot.py` — model checkpoint saving/loading
- `trainers.py` — training method factory (TPT, Quiet-STaR, GRPO, Critic-Free RL)
- `optimizers.py` — optimizer selection (AdamW, Lion, Muon, etc.)
- `scheduler.py` — learning rate scheduling
- `session.py` — training session state management
- `config.py` — training configuration
- `models.py` — model registry and factory
- `icl_structs.py` — in-context learning data structures
- `model_kwargs.py` — model keyword argument helpers
- `model_kwargs_struct.py` — model kwargs data structures

### RL trainers

`tinylab/training/` — training utilities:

- `next_token.py` — next token prediction
- `tracer.py` — training trace collection
- `train_results.py` — training result data structures
- `__init__.py` — package init

`tinylab/training/trainers/` — reinforcement learning methods:

- `grpo_trainer.py` — Group Relative Policy Optimization (GRPO)
- `star_trainer.py` — Self-Tuning Alignment via Reinforcement learning
- `quiet_star_trainer.py` — Quiet STAR variant
- `tpt_trainer.py` — Test-Time Planning/Training
- `critic_free_rl_trainer.py` — Critic-free RL baseline
- `score_center.py` — score centering utilities
- `_helpers.py` — trainer helper utilities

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
- `launch.py` — experiment launcher
- `suite4_smoke.py` — smoke test runner
- `experiment_def.py` — experiment definitions
- `experiment_structs.py` — experiment data structures
- `certification_structs.py` — certification data structures

## Project structure

```
tinylab/
├── tinylab/                  # Package
│   ├── __init__.py           # Package entry point (v0.0.0)
│   ├── __main__.py           # `python -m tinylab` entry
│   ├── catalog.py            # Model family registry (33 families)
│   ├── config.py             # ModelConfig, Config, default hyperparameters
│   ├── infer.py              # Inference CLI
│   └── api_server.py         # OpenAI-compatible API server
│   ├── model/                # Model architectures (50 .py files)
│   │   ├── core.py           # Model, V2Model, Block, LinearAttentionBlock
│   │   ├── composition_model.py   # CompositionModel (CompositionV3)
│   │   ├── logo_attention.py      # LoGoAttention (local + SSD global)
│   │   ├── ssd.py                # SSD (Mamba-3 chunkwise attention)
│   │   ├── hybrid_global_mol.py  # HybridGlobalMoL (MoL + LoGo coupling)
│   │   ├── mixture_of_layers.py  # MoL: SplitStage, ThinBlock, SparseDispatch
│   │   ├── swa.py              # SlidingWindowAttention
│   │   ├── moe.py              # MoEMLP, MoRRouter
│   │   ├── simcot_model.py     # SimCoTModel
│   │   ├── fast_simcot_model.py    # FastSimCoTModel
│   │   ├── fast_simcot_v2_model.py # FastSimCoTV2Model
│   │   ├── lotus_model.py      # LotusModel
│   │   ├── codi_model.py       # CodiModel
│   │   ├── coconut_model.py    # CoconutModel
│   │   ├── rlt_model.py        # RLTModel
│   │   ├── sandwich_model.py   # SandwichModel
│   │   ├── fprm_model.py       # FPRMModel
│   │   ├── v1/                 # V1 model family (9 .py files)
│   │   └── ...
│   ├── train/                  # Training infrastructure (18 .py files)
│   │   ├── main.py             # CLI entry point
│   │   ├── loop.py             # Main training loop
│   │   ├── eval.py             # Evaluation
│   │   ├── metrics.py          # Metrics
│   │   ├── snapshot.py         # Checkpointing
│   │   ├── trainers.py         # Training method factory
│   │   ├── optimizers.py       # Optimizer selection
│   │   ├── scheduler.py        # Learning rate scheduling
│   │   ├── session.py          # Training session state
│   │   ├── cli.py              # CLI argument parsing
│   │   ├── config.py           # Training configuration
│   │   ├── models.py           # Model registry and factory
│   │   └── ...
│   ├── training/               # Training utilities
│   │   ├── next_token.py       # Next token prediction
│   │   ├── tracer.py           # Training trace collection
│   │   ├── train_results.py    # Training result data structures
│   │   └── trainers/           # RL trainers (8 .py files)
│   ├── bench/                  # Benchmarking
│   │   ├── runners/            # Grid, parallel grid, certification (11 .py)
│   │   ├── suites/             # 54 suite files
│   │   └── utils/              # Benchmark utilities (7 .py files)
│   ├── data/                   # Data pipeline (13 .py files)
│   │   ├── byte_tokenizer.py   # Normalized Unicode byte encoder
│   │   ├── tokenizer.py        # BPE tokenizer
│   │   ├── special_tokens.py   # Namespaced atomic special tokens
│   │   └── ...
│   ├── elicitation/            # Trace generation, filtering, retraining (5 .py)
│   └── inference/              # API server, composition server (4 .py)
├── scripts/                    # 84 utility and profiling scripts
├── experiments/                # YAML experiment configs
├── wiki/                       # Documentation wiki
├── benchmarks/                 # Benchmark outputs (gitignored)
├── checkpoints/                # Model checkpoints (gitignored)
├── archive/                    # Archived research notes
├── wandb/                      # W&B offline runs
├── vendor/                     # Vendored research repos
├── pyproject.toml              # Package configuration
├── requirements.txt            # Pip dependencies
├── Makefile                    # 100+ make targets
├── CITATION.cff                # Machine-readable citation
├── CONTRIBUTING.md             # Contributing guidelines
├── LICENSE                     # MIT License
└── README.md
```

## License

MIT License — see [`LICENSE`](LICENSE).

## Acknowledgments

Originally written 100% local artisanal (M4 Max 48G) with [unsloth/Qwen3.6-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen3.6-35B-A3B-GGUF) and [Hermes Agent](https://github.com/nousresearch/hermes-agent):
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

Upgraded on 2026-12-27 to [unsloth/Qwen4-35B-A3B-GGUF](https://huggingface.co/unsloth/Qwen4-35B-A3B-GGUF):
```bash
/opt/homebrew/bin/llama-server \
  --alias "qwen4-35b-a3b-q6k:latest" \
  --log-verbosity 3 \
  --cache-type-k q8_0 \
  --cache-type-v q8_0 \
  --kv-unified \
  --threads 16 \
  --threads-batch 16 \
  --spec-type draft-mtp,ngram-mod \
  --spec-ngram-mod-n-match 24 \
  --spec-ngram-mod-n-min 48 \
  --spec-ngram-mod-n-max 96 \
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
  --reasoning on \
  --load-mode mmap \
  --lazy-mode on \
  -ot per_layer_token_embd=CPU \
  --no-reasoning-preserve \
  --reasoning-budget 8192 \
  --repeat-last-n 8192 \
  --repeat-penalty 1.0 \
  --temp 1.0 \
  --timeout 3600 \
  --top-k 20 \
  --top-p 0.90 \
  --ubatch-size 4096
```

tinylab builds on research and infrastructure from:

- [amx-reasoning-v1-instruct](https://huggingface.co/gdiamos/amx-reasoning-v1-instruct) - AMX acceleration for tiny LMs (vendored in `vendor/amx-reasoning-v1-instruct/`)
- [Fixed-Point Reasoners paper](https://arxiv.org/abs/2606.18206) (vendored in `vendor/fprm/`)
- [littlecurriculum-filter](https://github.com/littlelearner-ll/littlecurriculum-filter) - tiny LM training infrastructure (vendored in `vendor/littlecurriculum-filter/`)

- State space / linear attention:
  - [arXiv:2405.21060](https://arxiv.org/abs/2405.21060) — Mamba-2 (Selective State Space Models) — Gu & Dao
  - [arXiv:2006.16236](https://arxiv.org/abs/2006.16236) — Linformer (Linear Attention) — Wang et al.
  - [arXiv:2106.12481](https://arxiv.org/abs/2106.12481) — Performers (Kernelized Linear Attention) — Choromanski et al.

- Attention architectures:
  - [arXiv:2608.29539](https://arxiv.org/abs/2608.29539) — LoGo (Dynamic Local-Global Attention Coupling)
  - [arXiv:2510.09160](https://arxiv.org/abs/2510.09160) — WASI Attention
  - [arXiv:2602.06183](https://arxiv.org/abs/2602.06183) — Venom (2:4 Activation Sparsity)

- Mixture / routing:
  - [arXiv:2605.09516](https://arxiv.org/abs/2605.09516) — Mixture of Layers (MoL) — Ternovtsii & Bilak
  - [arXiv:2505.10860](https://arxiv.org/abs/2505.10860) — DeepSeekMoE (Normalized Sigmoid Gating) — Yang et al.

- Looped / recurrent architectures:
  - [arXiv:2609.19107](https://arxiv.org/abs/2609.19107) — Boundary Operators — Chen, Vegesna, Dahal, Wilson (Q Labs)
  - [arXiv:2602.11451](https://arxiv.org/abs/2602.11451) — LoopFormer (Iterative Supervision)
  - [arXiv:2412.06769](https://arxiv.org/abs/2412.06769) — Coconut (Latent Token Looping) — Hao et al.

- Training methods:
  - [arXiv:2301.13753](https://arxiv.org/abs/2301.13753) — Quiet-STaR — Lin et al.
  - [arXiv:2511.05743](https://arxiv.org/abs/2511.05743) — Hapax — Sahin et al.
  - [arXiv:2509.22358](https://arxiv.org/abs/2509.22358) — Stochastic Activations
  - [arXiv:2506.06644](https://arxiv.org/abs/2506.06644) — SparkMLP (CPU MLP optimization)

- Data / curriculum:
  - [arXiv:2608.13545](https://arxiv.org/abs/2608.13545) — LittleLearner (Qwen3-dense on K-5 curriculum)
  - [arXiv:1910.09362](https://arxiv.org/abs/1910.09362) — AMX — Damos et al.

- Embeddings / penalties:
  - [arXiv:2403.07221](https://arxiv.org/abs/2403.07221) — 4-Bit Colored Hashed Embeddings — Dettmers et al.
  - [arXiv:2304.10611](https://arxiv.org/abs/2304.10611) — DRY (Contextual Repetition Penalty)
  - [arXiv:2407.04811](https://arxiv.org/abs/2407.04811) — PQN (Positional Query Network)
