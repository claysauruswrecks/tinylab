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
#   make clean              # Remove the latest run's output directory (safe)
#   make clean-all          # Remove all generated artifacts including checkpoints
#
# Output namespace:
#   Each run gets a timestamped directory under bench/output/:
#     bench/output/20261021_090000/
#       grid_run.log          — stderr/stdout capture
#       grid_metrics.jsonl    — aggregated metrics
#       fastest10.yaml        — top-N selection (from train-fast)
#       train_top.yaml        — best model config (from train-top)
#   bench/output/latest → symlink to the most recent run directory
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

# Override sequence lengths for bench-benchlayers (default: 64 128 256 512)
# Usage: make bench-benchlayers   # default seq lenses
#        make bench-benchlayers SEQ_LENS="64 256 1024"
SEQ_LENS ?= 64 128 256 512 1024 2048 4096
SEQ_LENS_ARGS := $(if $(SEQ_LENS),--seq-len $(SEQ_LENS),)

# ---------------------------------------------------------------------------
# Output namespace: timestamped directories with latest symlink
# ---------------------------------------------------------------------------

# Generate a unique run ID for this invocation
RUNID := $(shell date +%Y%m%d_%H%M%S)

# Output directory for this run
OUTPUT_DIR := bench/output/$(RUNID)

# Symlink to the most recent run (updated after each train-all)
LATEST := bench/output/latest

# ---------------------------------------------------------------------------
# Training: one W&B project per invocation, timestamped, all model types
# ---------------------------------------------------------------------------

.PHONY: train train-all train-all-smoke train-all-parallel bench bench-quick bench-smoke bench-smoke-all bench-speed bench-layers bench-v1 bench-all bench-families bench-benchlayers bench-grid bench-grid-smoke bench-grid-quick bench-grid-full bench-grid-production bench-grid-smoke-parallel bench-grid-quick-parallel bench-grid-full-parallel bench-grid-parallel dry-run rlt-grid rlt-1m rlt-grid-smoke train-full train-fast train-top train-pipeline test-all clean clean-all help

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
	@echo "  make bench-all          Full benchmark: all 5 suites, run twice (no-compile + compile)"
	@echo "  make bench-smoke        Speed/throughput smoke check"
	@echo "  make bench-smoke-all    All 16 families, 1 seq len"
	@echo "  make bench-families     All 16 families, configurable seq lengths"
	@echo "  make bench-speed        v0 vs v1 forward/backward speed comparison"
	@echo "  make bench-layers       Component-level latency benchmarks (v0)"
	@echo "  make bench-v1           v1 component benchmarks + equivalence tests"
	@echo "  make bench-benchlayers  Suite 24: all 18 catalog components + full model tok/s"
	@echo "  make bench-grid         Grid sweep: all families x d_model x n_layers x seq_len"
	@echo "  make bench-grid-smoke   Grid sweep smoke test (1 family, 1 d, 1 layer, 1 seq)"
	@echo "  make bench-grid-quick   Grid sweep quick (all families, d=64/128, l=1/2, seq=64..512)"
	@echo "  make bench-grid-full    Grid sweep full (all families, d=64/128/256, l=1/2/4/6/12, seq=64..4096)"
	@echo "  make bench-grid-production Grid sweep production (d=128/256/512/1024/2048/4096, l=1/2/4/6/12, seq=512..32768)"
	@echo "  make bench-grid-quick-parallel Parallel quick sweep (WORKERS=N)"
	@echo "  make bench-grid-parallel   Parallel production sweep (WORKERS=N)"
	@echo "  make bench-grid-smoke-parallel Parallel smoke test (WORKERS=N)"
	@echo "  make bench-grid-full-parallel    Parallel full sweep (WORKERS=N)"
	@echo ""
	@echo "  NOTE: --workers N enables parallel execution across families."
	@echo "  Each run writes to bench/<timestamp>/ and creates bench/latest symlink."
	@echo ""
	@echo "RLT Grid:"
	@echo "  make rlt-grid-smoke     RLT grid: 1M tokens, smoke test (4 exp)"
	@echo "  make rlt-grid-1m        RLT grid: 1M tokens (6 exp)"
	@echo "  make rlt-grid           RLT grid: $(TOTAL_TOKENS) tokens (6 exp)"
	@echo "  make rlt-grid-smoke-all # Full grid + all models: 1M tokens"
	@echo ""
	@echo "Testing:"
	@echo "  make test-all           Run ALL unit tests (no checkpoints needed)"
	@echo "  make integrate-all      Run ALL integration tests (requires trained checkpoints)"
	@echo ""
	@echo "Utility:"
	@echo "  make dry-run            Print training commands without executing"
	@echo "  make clean              Remove the latest run's output directory (safe)"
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
	@echo "  SEQ_LENS=N              Space-separated seq lengths for bench-benchlayers (default: 64 128 256 512)"
	@echo ""
	@echo "Output namespace:"
	@echo "  bench/output/$(RUNID)/  — timestamped run directory"
	@echo "  bench/output/latest →   — symlink to most recent run"
	@echo "  Each run is isolated; old runs are preserved on disk."

# ---------------------------------------------------------------------------
# Cleanup targets (safe default is help, not clean)
# ---------------------------------------------------------------------------

clean:
	@echo "=== Cleaning latest run output ==="
	@if [ -L bench/output/latest ]; then \
		LATEST_TARGET=$$(readlink bench/output/latest); \
		echo "Removing latest run: bench/output/$$LATEST_TARGET/"; \
		rm -rf "bench/output/$$LATEST_TARGET"; \
		rm -f bench/output/latest; \
	else \
		echo "No latest symlink found. Nothing to clean."; \
	fi
	@echo "Cleaned."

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
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Running via: $(UV_RUN) -m $(M2R_MODULE) --config $(GRID_CONFIG) --output-dir $(OUTPUT_DIR)"
	@echo ""
	PYTHONUNBUFFERED=1 $(UV_RUN) -m $(M2R_MODULE) --config $(GRID_CONFIG) --total-tokens $(TOTAL_TOKENS) --output-dir $(OUTPUT_DIR)
	@echo ""
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# Parallel grid runner — faster with multiple workers
train-all-parallel:
	@echo "=== M2R Train-All (parallel): $(TOTAL_TOKENS) tokens, $(WORKERS) workers ==="
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Running: $(UV_RUN) -m m2r.bench.runners.parallel_grid --config $(GRID_CONFIG) --total-tokens $(TOTAL_TOKENS) --workers $(WORKERS) --output-dir $(OUTPUT_DIR)"
	@echo ""
	$(UV_RUN) -m m2r.bench.runners.parallel_grid --config $(GRID_CONFIG) --total-tokens $(TOTAL_TOKENS) --workers $(WORKERS) --output-dir $(OUTPUT_DIR) || true
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# Full pipeline: train-all → select top-N → train-fast → train-top
# ---------------------------------------------------------------------------

.PHONY: train-pipeline

train-pipeline:
	@echo "=== M2R Full Training Pipeline ==="
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Step 1: Grid run ($(TOTAL_TOKENS) tokens, ~222 experiments)"
	$(MAKE) train-all
	@echo ""
	@echo "Step 2: Select top $(N) by composite score → train-fast"
	$(MAKE) train-fast
	@echo ""
	@echo "Step 3: Train best model at 5 epochs → train-top"
	$(MAKE) train-top
	@echo ""
	@echo "=== Pipeline complete ==="
	@echo "Output: $(OUTPUT_DIR)/"
	@echo "Latest: bench/output/latest → $(RUNID)"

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
# Testing: unit tests only (no checkpoints)
# ---------------------------------------------------------------------------

.PHONY: test-all

test-all:
	@echo "=== M2R Test-All: unit tests only ==="
	@PYTHONPATH=.. uv run python -m pytest tests/ scripts/test_stored_params.py --tb=short -q --color=yes

# ---------------------------------------------------------------------------
# Integration: checkpoint-dependent tests
# ---------------------------------------------------------------------------

.PHONY: integrate-all

INTEGRATION_TESTS := \
	tests/test_d512_bpe.py \
	tests/test_d512_correct.py \
	tests/test_d512_gru_match.py \
	tests/test_d512_patched_body.py \
	tests/test_d512_quick.py \
	tests/test_fastsimcot_bpe.py \
	tests/test_fastsimcot_coherent.py \
	tests/test_hybrid_v41_inference.py \
	tests/test_simcot_coherent.py \
	tests/test_v1_byte.py \
	tests/test_v1_debug.py \
	tests/test_v1_final.py \
	tests/test_v1_inference.py \
	tests/test_v1_inference2.py \
	tests/test_v41_inference_latest.py \
	tests/test_v43_3d_body.py \
	tests/test_v43_inference.py

integrate-all:
	@echo "=== M2R Integration-All: checkpoint-dependent tests ==="
	@PYTHONPATH=.. uv run python -m pytest $(INTEGRATION_TESTS) --tb=short -q --color=yes

# ---------------------------------------------------------------------------
# Benchmark: speed/throughput smoke check (no eval benchmarks yet)
# ---------------------------------------------------------------------------

bench bench-quick: bench-speed bench-layers bench-v1
	@echo ""
	@echo "=== Quick benchmark suite complete ==="

# ---------------------------------------------------------------------------
# Full benchmark: all suites, run twice (no-compile, then compile)
# ---------------------------------------------------------------------------

bench-all:
	@echo ""
	@echo "============================================================"
	@echo "FULL BENCHMARK SUITE (no-compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@$(MAKE) _bench-single COMPILE_ARG="" OUTPUT_DIR=$(OUTPUT_DIR)
	@echo ""
	@echo "============================================================"
	@echo "FULL BENCHMARK SUITE (torch.compile)"
	@echo "============================================================"
	@$(MAKE) _bench-single COMPILE_ARG="--compile" OUTPUT_DIR=$(OUTPUT_DIR)
	@echo ""
	@echo "=== Full benchmark suite complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@echo "---"
	@echo "Benchmark metadata:" > $(OUTPUT_DIR)/README.md
	@echo "  Run ID: $(RUNID)" >> $(OUTPUT_DIR)/README.md
	@echo "  Date: $$(date -u '+%Y-%m-%d %H:%M:%S UTC')" >> $(OUTPUT_DIR)/README.md
	@echo "  PyTorch: $$(uv run python -c 'import torch; print(torch.__version__)')" >> $(OUTPUT_DIR)/README.md
	@echo "  Platform: $$(uname -s -r -m)" >> $(OUTPUT_DIR)/README.md
	@echo "  Suites: bench_speed, bench_layers, bench_v1, bench_compile, bench_all_families" >> $(OUTPUT_DIR)/README.md
	@echo "  Seq lengths: $(SEQ_LENS)" >> $(OUTPUT_DIR)/README.md
	@echo "  Runs: no-compile + torch.compile" >> $(OUTPUT_DIR)/README.md
	@echo "---" >> $(OUTPUT_DIR)/README.md
	@echo "Files:" >> $(OUTPUT_DIR)/README.md
	@ls -lh $(OUTPUT_DIR) | grep -v "^total" | awk '{print "  - " $$NF " (" $$5 ")"}' >> $(OUTPUT_DIR)/README.md
	@echo ""
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# Internal target: run all 5 suites with optional --compile flag
.PHONY: _bench-single
_bench-single:
	@echo ""
	@echo "Step 1/5: Speed benchmark (v0 vs v1)..."
	@$(UV_RUN) -m m2r.bench.suites.bench_speed --output-dir $(OUTPUT_DIR) $(COMPILE_ARG)
	@echo ""
	@echo "Step 2/5: Component latency benchmarks (all 18 catalog components)..."
	@$(UV_RUN) -m m2r.bench.suites.bench_layers $(SEQ_LENS_ARGS) --output-dir $(OUTPUT_DIR) $(COMPILE_ARG)
	@echo ""
	@echo "Step 3/5: v1 benchmarks + equivalence tests..."
	@$(UV_RUN) -m m2r.bench.suites.bench_v1 --output-dir $(OUTPUT_DIR) $(COMPILE_ARG)
	@echo ""
	@echo "Step 4/5: torch.compile impact (bench_compile)..."
	@if [ -z "$(COMPILE_ARG)" ]; then \
		$(UV_RUN) -m m2r.bench.suites.bench_compile --seq-lens $(SEQ_LENS) --output-dir $(OUTPUT_DIR); \
	else \
		echo "(skipped — already running with compile)"; \
	fi
	@echo ""
	@echo "Step 5/5: All 16 model families..."
	@$(UV_RUN) -m m2r.bench.suites.bench_all_families --seq-len $(SEQ_LENS) --output-dir $(OUTPUT_DIR) $(COMPILE_ARG)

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

bench-benchlayers:
	@echo ""
	@echo "=== Suite 24: all 18 catalog components + full model tok/s ==="
	$(UV_RUN) -m m2r.bench.suites.bench_layers $(SEQ_LENS_ARGS)

# ---------------------------------------------------------------------------
# Grid sweep: all families x d_model x n_layers x seq_len
# ---------------------------------------------------------------------------

.PHONY: bench-grid bench-grid-smoke bench-grid-quick bench-grid-full bench-grid-production

bench-grid-smoke:
	@echo "=== Grid sweep smoke: 1 family, d=64, l=1, seq=128 ==="
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --smoke --families v0-allswa

bench-grid-quick:
	@echo "=== Grid sweep quick: all families, d=64/128, l=1/2, seq=64..512 ==="
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --tier quick

bench-grid-full:
	@echo "=== Grid sweep full: all families, d=64/128/256, l=1/2/4/6/12, seq=64..4096 ==="
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --tier full

bench-grid-production:
	@echo "=== Grid sweep production: d=128/256/512/1024/2048/4096, l=1/2/4/6/12, seq=512..32768 ==="
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --tier production

bench-grid:\
	@echo "=== Grid sweep: all families, d=64/128/256/512/1024/2048/4096, l=1/2/4/6/12, seq=64..32768 ==="\
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --tier production --compile
	@echo ""
	@echo "=== Grid sweep (compiled): all families, d=64/128/256/512/1024/2048/4096, l=1/2/4/6/12, seq=512..32768 ==="\
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --tier production --compile

# Parallel grid sweep targets
.PHONY: bench-grid-smoke-parallel bench-grid-quick-parallel bench-grid-full-parallel bench-grid-parallel

bench-grid-smoke-parallel:
	@echo "=== Grid sweep smoke (parallel): 1 family, WORKERS=$(WORKERS) ==="\
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --smoke --families v0-allswa --workers $(WORKERS)

bench-grid-quick-parallel:
	@echo "=== Grid sweep quick (parallel): all families, WORKERS=$(WORKERS) ==="\
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --tier quick --workers $(WORKERS)

bench-grid-full-parallel:
	@echo "=== Grid sweep full (parallel): all families, WORKERS=$(WORKERS) ==="\
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --tier full --workers $(WORKERS)

bench-grid-parallel:
	@echo "=== Grid sweep production (parallel): all families, WORKERS=$(WORKERS) ==="\
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --tier production --workers $(WORKERS)

# ---------------------------------------------------------------------------
# Bench-families: unified benchmark for all 16 model families
# ---------------------------------------------------------------------------

.PHONY: bench-families bench-smoke-all

bench-smoke-all:
	@echo "=== All-family benchmark (smoke): 1 seq len, 1 layer, 3 steps ==="
	@echo "Running via: $(UV_RUN) -m m2r.bench.suites.bench_all_families --smoke"
	@echo ""
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --smoke

bench-families:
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
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Composite score = throughput_tok_s x inference_tok_s / (throughput_tok_s + inference_tok_s)"
	@echo "(harmonic mean).  Re-running at 1B tokens on top models..."
	@echo ""
	@PYTHONPATH=.. uv run -m m2r.bench.select_fastest \
		--input $(LATEST)/grid_metrics.jsonl \
		--top $(N) \
		--output $(OUTPUT_DIR)/fastest$(N).yaml
	@PYTHONUNBUFFERED=1 PYTHONPATH=.. uv run -m m2r.bench.runners \
		--config $(OUTPUT_DIR)/fastest$(N).yaml \
		--total-tokens 1000000000 \
		--wandb-project m2r-train-fast \
		--output-dir $(OUTPUT_DIR)
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# Train-top: train the best model from train-fast at 5 epochs (5x entire dataset)
# Best model = #1 entry from fastest10.yaml (top composite score from train-fast)
# 5 epochs = 79,543 seq x 4,096 tokens x 5 = 1,629,040,640 tokens
# ---------------------------------------------------------------------------

.PHONY: train-top

train-top:
	@echo "=== M2R Train-Top: best composite-score model, 5 epochs (1.6B tokens) ==="
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Selecting best model from $(LATEST)/fastest10.yaml..."
	@PYTHONPATH=.. uv run -m m2r.bench.gen_train_top \
		--input $(LATEST)/fastest10.yaml \
		--output $(OUTPUT_DIR)/train_top.yaml
	@echo ""
	@PYTHONUNBUFFERED=1 $(UV_RUN) -m $(M2R_MODULE) \
		--config $(OUTPUT_DIR)/train_top.yaml \
		--output-dir $(OUTPUT_DIR)
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"
