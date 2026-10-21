# M2R training and benchmarking Makefile
#
# Usage:
#   make help               # Show this help message and all available targets
#   make train-all          # Run 500k-token grid of ~222 experiments
#   make train-fast         # Select top-10 by composite score, re-run at 1B tokens
#   make train-top          # Train best model at 5 epochs (5x entire math dataset)
#   make train-pipeline     # Run train-all → train-fast → train-top sequentially
#   make train              # Alias for train-all
#   make train-full         # Train v0-rlt-d128-l2-e1-dec1-tied-s512 on 3 datasets
#   make train-all-smoke    # 1M-token smoke test (all model types)
#   make train-all-parallel # Parallel grid runner (requires WORKERS=N)
#   make bench              # Alias for bench-quick
#   make bench-quick        # Run the full suite of quick benchmarks
#   make bench-smoke        # Speed/throughput smoke check (no eval benchmarks yet)
#   make bench-smoke-all    # Unified smoke test: all 16 families, 1 seq len
#   make bench-all          # Unified benchmark: all 16 families, configurable seq lengths
#   make bench-speed        # v0 vs v1 forward/backward speed comparison
#   make bench-layers       # Component-level latency benchmarks (v0)
#   make bench-v1           # v1 component benchmarks + equivalence tests
#   make dry-run            # Print training commands without executing
#   make rlt-grid-smoke     # RLT grid: 1M tokens, smoke test (4 exp)
#   make rlt-grid-1m        # RLT grid: 1M tokens (6 exp)
#   make rlt-grid           # RLT grid: $(TOTAL_TOKENS) tokens (6 exp)
#   make rlt-grid-smoke-all # Full grid + all models: 1M tokens
#   make clean              # Remove metrics, output, and log files (safe)
#   make clean-all          # Remove all generated artifacts including checkpoints
#
# All targets use `uv run` from the m2r/ directory.
#
# Pipeline: make train-all → make train-fast → make train-top

SHELL := /bin/bash
M2R_MODULE := m2r.bench.runners
GRID_CONFIG := bench/experiments_grid_reduced.yaml
RLT_CONFIG := bench/experiments_rlt_grid.yaml
UV_RUN := PYTHONPATH=.. uv run

# Override total tokens per run (default 500k for train-all).
# Use short values for quick tests:
#   make train-all TOTAL_TOKENS=100000   # 100k tokens (~30s per model)
#   make train-all TOTAL_TOKENS=1000000  # 1M tokens (~5m per model)
#   make train-all TOTAL_TOKENS=500000   # 500k tokens (default, ~2.5m per model)
TOTAL_TOKENS ?= 500000

# Override top-N for train-fast (default 10)
N ?= 10

# ---------------------------------------------------------------------------
# Training: one W&B project per invocation, timestamped, all model types
# ---------------------------------------------------------------------------

.PHONY: train train-all train-all-smoke train-all-parallel bench bench-quick bench-smoke bench-smoke-all bench-speed bench-layers bench-v1 bench-all dry-run rlt-grid rlt-grid-1m rlt-grid-smoke train-full train-fast train-top train-pipeline clean clean-all help

# ---------------------------------------------------------------------------
# Default: help — list all available targets (first target = default)
# ---------------------------------------------------------------------------

.DEFAULT_GOAL := help

help:
	@echo "M2R Training and Benchmarking Makefile"
	@echo "======================================"
	@echo ""
	@echo "Training:"
	@echo "  make train-all          Run 500k-token grid of ~222 experiments"
	@echo "  make train-fast         Select top-10 by composite score, re-run at 1B tokens"
	@echo "  make train-top          Train best model at 5 epochs (5x entire math dataset)"
	@echo "  make train-pipeline     Run train-all → train-fast → train-top sequentially"
	@echo "  make train              Alias for train-all"
	@echo "  make train-full         Train v0-rlt-d128-l2-e1-dec1-tied-s512 on 3 datasets"
	@echo "  make train-all-smoke    1M-token smoke test (all model types)"
	@echo "  make train-all-parallel Parallel grid runner (requires WORKERS=N)"
	@echo ""
	@echo "Benchmarking:"
	@echo "  make bench              Alias for bench-quick"
	@echo "  make bench-quick        Run the full suite of quick benchmarks"
	@echo "  make bench-smoke        Speed/throughput smoke check"
	@echo "  make bench-smoke-all    All 16 families, 1 seq len"
	@echo "  make bench-all          All 16 families, configurable seq lengths"
	@echo "  make bench-speed        v0 vs v1 forward/backward speed comparison"
	@echo "  make bench-layers       Component-level latency benchmarks (v0)"
	@echo "  make bench-v1           v1 component benchmarks + equivalence tests"
	@echo ""
	@echo "RLT Grid:"
	@echo "  make rlt-grid-smoke     RLT grid: 1M tokens, smoke test (4 exp)"
	@echo "  make rlt-grid-1m        RLT grid: 1M tokens (6 exp)"
	@echo "  make rlt-grid           RLT grid: $(TOTAL_TOKENS) tokens (6 exp)"
	@echo "  make rlt-grid-smoke-all Full grid + all models: 1M tokens"
	@echo ""
	@echo "Utility:"
	@echo "  make dry-run            Print training commands without executing"
	@echo "  make clean              Remove metrics, output, and log files (safe)"
	@echo "  make clean-all          Remove all generated artifacts including checkpoints"
	@echo ""
	@echo "Pipeline:"
	@echo "  make train-pipeline     Full pipeline: train-all → train-fast → train-top"
	@echo ""
	@echo "Variables:"
	@echo "  TOTAL_TOKENS=N          Override token count (default: 500000)"
	@echo "  N=N                     Override top-N for train-fast (default: 10)"
	@echo "  WORKERS=N               Number of parallel workers (default: 4)"
	@echo "  SEQ_LENS=4096           Comma-separated seq lengths for bench-all"

# ---------------------------------------------------------------------------
# Cleanup targets (safe default is help, not clean)
# ---------------------------------------------------------------------------

clean:
	@echo "=== Cleaning training outputs ==="
	@rm -rf wandb-data/metrics-*.json
	@rm -rf bench/output/
	@echo "Cleaned wandb-data/ and bench/output/"

clean-all:
	@echo "=== Cleaning ALL generated artifacts ==="
	@rm -rf wandb-data/
	@rm -rf bench/output/
	@rm -rf checkpoints/
	@rm -f wandb/*.log wandb/*.json
	@rm -f train-all-*.log
	@rm -f output.log
	@echo "Cleaned wandb-data/, bench/output/, checkpoints/, and log files."

# ---------------------------------------------------------------------------
# Training: one W&B project per invocation, timestamped, all model types
# ---------------------------------------------------------------------------

train train-all:
	@echo "=== M2R Train-All: $(TOTAL_TOKENS) tokens, all model types ==="
	@echo "Running via: $(UV_RUN) -m $(M2R_MODULE) --config $(GRID_CONFIG)"
	@echo ""
	PYTHONUNBUFFERED=1 $(UV_RUN) -m $(M2R_MODULE) --config $(GRID_CONFIG) --total-tokens $(TOTAL_TOKENS)

# Parallel grid runner — faster with multiple workers
train-all-parallel:
	@echo "=== M2R Train-All (parallel): $(TOTAL_TOKENS) tokens, $(WORKERS) workers ==="
	@echo "Running: $(UV_RUN) -m m2r.bench.runners.parallel_grid --config $(GRID_CONFIG) --total-tokens $(TOTAL_TOKENS) --workers $(WORKERS)"
	@echo ""
	$(UV_RUN) -m m2r.bench.runners.parallel_grid --config $(GRID_CONFIG) --total-tokens $(TOTAL_TOKENS) --workers $(WORKERS) || true

# ---------------------------------------------------------------------------
# Full pipeline: train-all → select top-N → train-fast → train-top
# ---------------------------------------------------------------------------

.PHONY: train-pipeline

train-pipeline:
	@echo "=== M2R Full Training Pipeline ==="
	@echo "Step 1: Grid run (500k tokens, ~222 experiments)"
	$(MAKE) train-all
	@echo ""
	@echo "Step 2: Select top $(N) by composite score → train-fast"
	$(MAKE) train-fast
	@echo ""
	@echo "Step 3: Train best model at 5 epochs → train-top"
	$(MAKE) train-top
	@echo ""
	@echo "=== Pipeline complete ==="

train-all-smoke:
	@echo "=== M2R Train-All: 1M tokens, smoke test ==="
	@echo "Running via: $(UV_RUN) -m $(M2R_MODULE) --config $(GRID_CONFIG)"
	@echo ""
	$(UV_RUN) -m $(M2R_MODULE) --config $(GRID_CONFIG) --total-tokens 1000000

# ---------------------------------------------------------------------------
# Train v0-rlt-d128-l2-e1-dec1-tied-s512 on 3 datasets sequentially
# ---------------------------------------------------------------------------

.PHONY: train-full

train-full:
	@echo "=== M2R Training: v0-rlt-d128-l2-e1-dec1-tied-s512, 500M tokens per dataset ==="
	@echo "Datasets: littlecurriculum-chat, OpenR1-Math-220k, OpenThoughts-114k"
	@echo "Running via: $(UV_RUN) -m $(M2R_MODULE) --config bench/experiments_train_single.yaml"
	@echo ""
	$(UV_RUN) -m $(M2R_MODULE) --config bench/experiments_train_single.yaml --total-tokens $(TOTAL_TOKENS)

# ---------------------------------------------------------------------------
# Benchmark: speed/throughput smoke check (no eval benchmarks yet)
# ---------------------------------------------------------------------------

.PHONY: bench-smoke

bench-smoke: bench-speed bench-layers bench-v1
	@echo ""
	@echo "=== Benchmark smoke complete ==="
	@echo "NOTE: BBH, MuSR, ARC-Challenge require lm-eval-harness integration."
	@echo "      Current benches are speed/throughput only."

# ---------------------------------------------------------------------------
# RLT-only grid: tied vs factorized, 1e+1d / 2e+2d / 2e+1d variants
# ---------------------------------------------------------------------------

rlt-grid-smoke:
	@echo "=== M2R RLT Grid: 1M tokens, smoke test ==="
	@echo "Running via: $(UV_RUN) -m $(M2R_MODULE) --config $(RLT_CONFIG)"
	@echo ""
	$(UV_RUN) -m $(M2R_MODULE) --config $(RLT_CONFIG) --total-tokens 1000000

rlt-grid-1m:
	@echo "=== M2R RLT Grid: 1M tokens ==="
	@echo "Running via: $(UV_RUN) -m $(M2R_MODULE) --config $(RLT_CONFIG)"
	@echo ""
	$(UV_RUN) -m $(M2R_MODULE) --config $(RLT_CONFIG) --total-tokens 1000000

rlt-grid:
	@echo "=== M2R RLT Grid: $(TOTAL_TOKENS) tokens ==="
	@echo "Running via: $(UV_RUN) -m $(M2R_MODULE) --config $(RLT_CONFIG)"
	@echo ""
	$(UV_RUN) -m $(M2R_MODULE) --config $(RLT_CONFIG) --total-tokens $(TOTAL_TOKENS)

dry-run:
	@echo "=== M2R Training: dry-run (no execution) ==="
	$(UV_RUN) -m $(M2R_MODULE) --config $(GRID_CONFIG) --dry-run

# ---------------------------------------------------------------------------
# Quick benchmarks: full suite (speed + layers + v1)
# ---------------------------------------------------------------------------

bench bench-quick: bench-speed bench-layers bench-v1
	@echo ""
	@echo "=== Quick benchmark suite complete ==="

bench-speed:
	@echo ""
	@echo "=== Speed benchmark: v0 vs v1 ==="
	$(UV_RUN) -m m2r.bench.suites.bench_speed

bench-layers:
	@echo ""
	@echo "=== Layer benchmarks: v0 components ==="
	$(UV_RUN) -m m2r.bench.suites.bench_layers

bench-v1:
	@echo ""
	@echo "=== v1 benchmarks + equivalence tests ==="
	$(UV_RUN) -m m2r.bench.suites.bench_v1

# ---------------------------------------------------------------------------
# Bench-all: unified benchmark for all 16 model families
# ---------------------------------------------------------------------------

.PHONY: bench-all bench-smoke-all

bench-smoke-all:
	@echo "=== All-family benchmark (smoke): 1 seq len, 1 layer, 3 steps ==="
	@echo "Running via: $(UV_RUN) -m m2r.bench.suites.bench_all_families --smoke"
	@echo ""
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --smoke

bench-all:
	@echo "=== All-family benchmark: all 16 families, $(SEQ_LENS) seq lengths ==="
	@echo "Running via: $(UV_RUN) -m m2r.bench.suites.bench_all_families --seq-len $(SEQ_LENS)"
	@echo ""
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --seq-len $(SEQ_LENS)

# ---------------------------------------------------------------------------
# Train-fast: select top-N fastest experiments and re-run them at 1B tokens
# ---------------------------------------------------------------------------

.PHONY: train-fast

train-fast:
	@echo "=== M2R Train-Fast: selecting top $(N) fastest experiments by composite score ==="
	@echo "Composite score = throughput_tok_s x inference_tok_s (geometric mean)"
	@echo "Re-running at 1B tokens on top models..."
	@echo ""
	@PYTHONPATH=.. uv run -m m2r.bench.select_fastest --input bench/output/grid_metrics.jsonl --top $(N) --output bench/output/fastest$(N).yaml
	@rm -f bench/output/grid_run.log bench/output/fast$(N)_run.log
	@PYTHONUNBUFFERED=1 PYTHONPATH=.. uv run -m m2r.bench.runners --config bench/output/fastest$(N).yaml --total-tokens 1000000000

# ---------------------------------------------------------------------------
# Train-top: train the best model from train-fast at 5 epochs (5x entire dataset)
# Best model = #1 entry from fastest10.yaml (top composite score from train-fast)
# 5 epochs = 79,543 seq x 4,096 tokens x 5 = 1,629,040,640 tokens
# ---------------------------------------------------------------------------

.PHONY: train-top

train-top:
	@echo "=== M2R Train-Top: best composite-score model, 5 epochs (1.6B tokens) ==="
	@echo "Selecting best model from bench/output/fastest10.yaml..."
	@BEST_MODEL=$$(python3 -c "import yaml; d=yaml.safe_load(open('bench/output/fastest10.yaml')); exp=d['experiments'][0]; print(exp['name']); [print(f'  {k}: {v}') for k,v in exp.items() if k not in ('wandb_project','data_source')]"); \
	echo "Best model: $$BEST_MODEL"; \
	echo "Generating train-top config..."; \
	PYTHONPATH=.. uv run python3 -c " \
import yaml, sys, datetime, os; \
d = yaml.safe_load(open('bench/output/fastest10.yaml')); \
exp = d['experiments'][0]; \
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%d_%H%M%S'); \
top_config = { \
    'wandb_project': 'm2r-train-top', \
    'data_source': exp.get('data_source', 'local'), \
    'data_file': exp.get('data_file', os.path.expanduser('~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet')), \
    'experiments': [{ \
        'name': f\"top-5epoch-{exp['name']}\", \
        **{k: v for k, v in exp.items() if k not in ('wandb_project', 'data_source', 'data_file', 'name', 'total_tokens')}, \
        'total_tokens': 1629040640, \
        'num_epochs': 5, \
    }] \
}; \
yaml.dump(top_config, open('bench/output/train_top.yaml', 'w'), default_flow_style=False); \
print(f'Config written to bench/output/train_top.yaml'); \
print(f'  Model: {exp[\"name\"]}'); \
print(f'  Tokens: 1,629,040,640 (5 epochs)'); \
"; \
	echo ""; \
	PYTHONUNBUFFERED=1 $(UV_RUN) -m $(M2R_MODULE) --config bench/output/train_top.yaml --wandb-offline
