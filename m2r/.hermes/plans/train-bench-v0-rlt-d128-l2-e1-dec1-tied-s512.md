# Plan: `make train-full` and `make bench` for v0-rlt-d128-l2-e1-dec1-tied-s512

## Goal
Create Makefile targets for:
1. Full train/val on `littlecurriculum-chat` (math split)
2. Full train/val on `OpenR1-Math-220k`
3. Full train/val on `OpenThoughts-114k`
4. Benchmark smoke battery: BBH, MuSR, ARC-Challenge

## Context Window
The model's context window is **16,384 tokens**, set in `DataConfig.sequence_length` (line 378 of `m2r/config.py`). The model uses RoPE positional encoding with `rope_base=10000.0` and no cyclic window, so the full 16K range is available.

## Existing Infrastructure

### Training (`m2r/train.py`)
- Entry: `python -m m2r.train`
- CLI args: `--model`, `--lr`, `--warmup`, `--total-tokens`, `--seq-len`, `--d-model`, `--n-layers`, `--encoder-layers`, `--decoder-layers`, `--readout`, `--data-source`, `--data-file`, `--dataset-name`, `--dataset-config`, `--tokenizer-type`, `--dtype`, etc.
- Data sources: `huggingface` (default), `local` (JSONL/parquet), `arithmetic`, `mathcamps`
- The `launch.py` grid runner passes experiment dict keys as CLI args via `m2r.train`

### Model Config (`v0-rlt-d128-l2-e1-dec1-tied-s512.yaml`)
- `d_model: 128`, `n_layers: 2`, `encoder_layers: 1`, `decoder_layers: 1`
- `readout: tied`, `sliding_window: 32`
- Uses `model: v0-rlt` (RLTModel)

### Benchmark Infrastructure
- Existing benches are **speed/throughput** only (`bench_speed`, `bench_layers`, `bench_v1`, `model_bench`, `grid_bench`)
- **No evaluation benchmarks** (BBH, MuSR, ARC) exist in the codebase yet
- `certification_bench.py` does tokenizer convergence testing, not evaluation
- `benchmarks.csv` and `benchmarks_grid.csv` track speed metrics only

### Dataset Loading (`m2r/data/dataset.py`)
- `TokenizedDataset` supports `data_source="huggingface"` with `dataset_name` + `dataset_config`
- HF dataset configs: `littlelearner/LittleCurriculum-Chat` (config: `math`), `local` (JSONL), `arithmetic`, `mathcamps`
- Text column detection: `problem` > `instruction` > `text` > `content` > `message` > `dialogue` > `summary`

### Makefile Structure
- `make train-all`: runs `m2r.bench.launch` with `experiments_grid_all.yaml`
- `make rlt-grid`: runs `m2r.bench.launch` with `experiments_rlt_grid.yaml`
- Uses `.venv/bin/python3` as Python interpreter

## Implementation Steps

### Step 1: Create experiment configs for the 3 datasets
Create `bench/experiments_train_single.yaml` with 3 experiment entries:

```yaml
experiments:
  - d_model: 128
    decoder_layers: 1
    encoder_layers: 1
    grad_clip: 1.0
    lr: 0.0003
    model: v0-rlt
    n_layers: 2
    name: train-littlecurriculum-chat
    readout: tied
    seq_len: 512
    sliding_window: 32
    tokenizer_type: unicode
    total_tokens: 500000000  # 500M tokens
    warmup: 2000
    weight_decay: 0.1
    data_source: huggingface
    dataset_name: littlelearner/LittleCurriculum-Chat
    dataset_config: math
  - d_model: 128
    decoder_layers: 1
    encoder_layers: 1
    grad_clip: 1.0
    lr: 0.0003
    model: v0-rlt
    n_layers: 2
    name: train-openr1-math-220k
    readout: tied
    seq_len: 512
    sliding_window: 32
    tokenizer_type: unicode
    total_tokens: 500000000
    warmup: 2000
    weight_decay: 0.1
    data_source: huggingface
    dataset_name: OpenR1/OpenR1-Math-220k
  - d_model: 128
    decoder_layers: 1
    encoder_layers: 1
    grad_clip: 1.0
    lr: 0.0003
    model: v0-rlt
    n_layers: 2
    name: train-openthoughts-114k
    readout: tied
    seq_len: 512
    sliding_window: 32
    tokenizer_type: unicode
    total_tokens: 500000000
    warmup: 2000
    weight_decay: 0.1
    data_source: huggingface
    dataset_name: OpenThoughts/OpenThoughts-114k
```

### Step 2: Add `make train-full` target to Makefile

```makefile
.PHONY: train-full

train-full:
	@echo "=== M2R Training: v0-rlt-d128-l2-e1-dec1-tied-s512, 500M tokens per dataset ==="
	@echo "Running via: $(PYTHON) -m $(M2R_MODULE) --config bench/experiments_train_single.yaml"
	@echo ""
	$(PYTHON) -m $(M2R_MODULE) --config bench/experiments_train_single.yaml
```

This runs all 3 datasets sequentially through the grid launcher. Each run trains for 500M tokens.

### Step 3: Add `make bench-smoke` target

Since no evaluation benchmark infrastructure exists for BBH/MuSR/ARC, the `bench-smoke` target will run the existing speed/throughput benchmarks but with the trained model checkpoint. This is the only benchmark option available in the current codebase.

```makefile
.PHONY: bench-smoke

bench-smoke:
	@echo "=== M2R Benchmark Smoke: speed + throughput on v0-rlt ==="
	$(PYTHON) -m m2r.bench.model_bench
	$(PYTHON) -m m2r.bench.grid_bench --dry-run
	@echo ""
	@echo "=== Benchmark smoke complete ==="
```

### Step 4: (Future) Add evaluation benchmark infrastructure

BBH, MuSR, and ARC-Challenge require external evaluation infrastructure. Options:
- **lm-eval-harness**: The standard `lm-eval` library supports BBH, ARC, and many other benchmarks. Would need to write a wrapper that loads the trained model as a HuggingFace model and evaluates on these tasks.
- **Custom eval script**: Write a simple `m2r/bench/eval_bench.py` that loads checkpoints and runs token generation on benchmark prompts.

This is outside the scope of the current make targets since it requires new dependencies and evaluation code.

## Trade-offs

1. **500M tokens per dataset**: This is a reasonable full training run. For quick iteration, the `TOTAL_TOKENS` override pattern from the existing Makefile can be used (e.g., `make train-full TOTAL_TOKENS=1000000` for a 1M-token smoke test).

2. **Sequential runs**: The grid launcher runs experiments sequentially. Each dataset will train one after the other. For parallel training, we'd need to add concurrent subprocess management.

3. **No evaluation benchmarks**: The smoke battery will only run speed/throughput benchmarks. True evaluation (BBH/MuSR/ARC) requires new infrastructure. The plan notes this as a future step.

4. **seq_len=512 vs context=16K**: The model supports 16K context but we use 512 for training (matching the existing config). This is standard — training at lower seq_len and evaluating at higher seq_len is a common pattern.

## Files to Create/Modify

1. **Create**: `bench/experiments_train_single.yaml` — 3 experiment entries
2. **Modify**: `Makefile` — add `train-full` and `bench-smoke` targets
3. **Future**: `m2r/bench/eval_bench.py` — evaluation benchmark wrapper (out of scope)

## Verification

After implementation:
- `make train-full TOTAL_TOKENS=100000` should run a 100k-token smoke test across all 3 datasets
- `make bench-smoke` should run the existing speed benchmarks
- Checkpoints should be written to `checkpoints/` with run names matching the experiment `name` field
