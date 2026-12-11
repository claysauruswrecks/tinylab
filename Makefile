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
#   make train-131k         # 131k context: global-mixing models (v2, v0-allswa, hybrid)
#   make train-production-reasoning-global  All global token mixing families (117 configs)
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
M2R_MODULE := tinylab.bench.runners
GRID_CONFIG := tinylab/bench/experiments_grid_reduced.yaml
RLT_CONFIG := tinylab/bench/experiments_rlt_grid.yaml
UV_RUN := PYTHONPATH=.. uv run
# Disable inductor precompiled headers to avoid stale PCH crashes across staged training runs.
# See: https://maskray.me/blog/precompiled-headers (clang PCH mtime validation)
# Each torch.compile stage rebuilds the graph; PCH timestamps diverge between stages.
INDUCTOR_FLAGS := env TORCHINDUCTOR_CPP_CACHE_PRECOMPILE_HEADERS=0

# Override total tokens per run (default 500k for train-all).
# Use short values for quick tests:
#   make train-all TOTAL_TOKENS=100000   # 100k tokens (~30s per model)
#   make train-all TOTAL_TOKENS=1000000  # 1M tokens (~5m per model)
#   make train-all TOTAL_TOKENS=500000   # 500k tokens (default, ~2.5m per model)
TOTAL_TOKENS ?= 25000000

# Override top-N for train-fast (default 10)
N ?= 10

# Override sequence lengths for bench-benchlayers (default: 64 128 256 512)
# Usage: make bench-benchlayers   # default seq lenses
#        make bench-benchlayers SEQ_LENS="64 256 1024"
SEQ_LENS ?= 64 128 256 512 1024 2048 4096
SEQ_LENS_ARGS := $(if $(SEQ_LENS),--seq-len $(SEQ_LENS),)

# Default number of parallel workers (used by bench-*-parallel targets)
WORKERS ?= 4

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

.PHONY: train train-all train-all-smoke train-all-parallel train-131k train-production-reasoning-global train-production-reasoning-global-parallel train-production-reasoning-global-short train-composition-pretrain train-composition-ramp train-composition-ramp-smoke train-composition-optimized train-composition-optimized-smoke train-composition-optimized-infer bench bench-quick bench-smoke bench-smoke-all bench-speed bench-layers bench-v1 bench-all bench-families bench-benchlayers bench-grid bench-grid-smoke bench-grid-quick bench-grid-full bench-grid-production bench-grid-production-reasoning bench-grid-smoke-parallel bench-grid-quick-parallel bench-grid-full-parallel bench-grid-parallel bench-compile bench-v1-model bench-v1-tokenizers bench-model bench-variants bench-suite bench-model-architecture bench-training-methods bench-optimization-features bench-loss-functions bench-elicitation bench-moe-routing bench-loop-block bench-v2-model bench-speed-benchmark bench-component-benchmarks bench-data-pipeline bench-component bench-composed-models bench-seq-len-scaling bench-moe-routing-quality bench-loop-block-scaling bench-speed-scaling bench-component-bench-all bench-context-window-extension bench-composition-seq-sweep bench-composition-frontier-sweep bench-composition-frontier-sweep-compile bench-composition-full-amx-seq-sweep bench-composition-full-amx-seq-sweep-compile bench-composition-full-amx-seq-sweep-uncompiled bench-composition-cpu-native-sweep bench-composition-cpu-native-sweep-compile bench-composition-full-frontier-sweep-8k bench-composition-full-frontier-sweep-16k bench-composition-full-frontier-sweep-8k-compile bench-composition-full-frontier-sweep-16k-compile bench-composition-hybrid-seq-sweep bench-composition-hybrid-seq-sweep-compile bench-composition-hybrid-seq-sweep-uncompiled bench-composition-ssd-inject-sweep bench-composition-ssd-inject-sweep-compile bench-composition-ssd-inject-sweep-uncompiled bench-composition-ssd-inject-profile dry-run rlt-grid rlt-1m rlt-grid-smoke train-full train-fast train-top train-pipeline test-all integrate-all test-all-parallel integrate-all-parallel clean clean-all help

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
	@echo "  make train-131k         131k context via YaRN 8x: v2, v0-allswa, hybrid, composition (16k train → 131k eff)"
	@echo "  make train-production-reasoning-global  All global token mixing families (serial, 25M tokens)"
	@echo "  make train-production-reasoning-global-parallel  Same but with 4 parallel workers (WORKERS=N)"
	@echo "  make train-production-reasoning-global-short  Short-seq grid: composition d128 l3 r3 at 1k/2k/4k/8k/16k (serial)"
	@echo "  make train-composition-pretrain                  Staged pretrain: composition d128 l3 r3 w128 (6 stages, ~8.5B tokens)"
	@echo "  make train-composition-ramp                  Ramp: 27 stages, 8k→16k→32k→64k + 7 reasoning (2.1B tokens)"
	@echo "  make train-composition-ramp-smoke            Ramp smoketest: 27 stages, 1M tokens each"
	@echo "  make train-composition-optimized             Optimized: Muon + MoL + MOR + LoGo + max-autotune, d256 l3 r3 w128, d_thin=128"
	@echo "  make train-composition-optimized-smoke       Optimized smoketest: 27 stages, 1M tokens each, d_thin=128"
	@echo "  make train-composition-optimized-infer       Optimized inference: verify MoL/LoGo, DRY-C + LZ penalties"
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
	@echo "  make bench-grid-production-reasoning Grid sweep production-reasoning (d=512/1024/2048, l=6/8/12, seq=8192..32768) + 131k global mixing + all_families baseline"
	@echo "  make bench-grid-quick-parallel Parallel quick sweep (WORKERS=N)"
	@echo "  make bench-grid-parallel   Parallel production sweep (WORKERS=N)"
	@echo "  make bench-grid-smoke-parallel Parallel smoke test (WORKERS=N)"
	@echo "  make bench-compile             torch.compile impact (Suite 4)"
	@echo "  make bench-v1-model            V1Model vs v0 full forward/backward"
	@echo "  make bench-v1-tokenizers       BPE vs unicode checkpoint compare"
	@echo "  make bench-model               Composed model end-to-end pass"
	@echo "  make bench-variants            v0 vs v1 serial CPU compare"
	@echo "  make bench-suite SUITE=<name>  Run any suite by name"
	@echo "  make bench-model-architecture  Suite 4: 16 families x metrics"
	@echo "  make bench-training-methods    Suite 5: STaR, TPT, Quiet-STaR, GRPO"
	@echo "  make bench-optimization-features Suite 6: checkpointing, rope loop, bf16"
	@echo "  make bench-loss-functions      Suite 7: CE vs adaptive softmax"
	@echo "  make bench-elicitation         Suite 8: trace gen, filter, retrain"
	@echo "  make bench-moe-routing         Suite 9: MoEMLP, MoRRouter balance"
	@echo "  make bench-loop-block          Suite 10: LoopBlock depth sweep"
	@echo "  make bench-v2-model            Suite 11: V2Model, HybridModel"
	@echo "  make bench-speed-benchmark     Suite 13: V1Model fwd/bwd by layer"
	@echo "  make bench-component-benchmarks Suite 14: v0 block forward time"
	@echo "  make bench-data-pipeline       Suite 15: byte tokenizer, window cache"
	@echo "  make bench-component           Suite 16: throughput, loss, cache, TPS/LPS"
	@echo "  make bench-composed-models     Suite 17: BestBlock, ChainPool, SpecRouter"
	@echo "  make bench-seq-len-scaling     Suite 19: inference throughput vs seq len"
	@echo "  make bench-moe-routing-quality Suite 20: MoE balance, entropy, latency"
	@echo "  make bench-loop-block-scaling  Suite 22: LoopBlock depth, throughput"
	@echo "  make bench-speed-scaling       Suite 23: speed across model sizes"
	@echo "  make bench-component-bench-all Suite 24: all catalog component latencies"
	@echo "  make bench-context-window-extension Suite 25: YaRN, NoPE, rope_window"
	@echo "  make bench-composition-seq-sweep    Composition d256 l3 r3 w128 seq_len 4k→128k (compiled + uncompiled)"
	@echo "  make bench-composition-frontier-sweep   Frontier methods: unlikelihood, sampled/adaptive softmax, combinations"
	@echo "  make bench-composition-frontier-sweep-compile  Frontier methods with torch.compile"
	@echo "  make bench-composition-full-amx-seq-sweep    Full AMX stack: seq_len 4k→32k (compiled + uncompiled)"
	@echo "  make bench-composition-full-amx-seq-sweep-compile  Full AMX stack with torch.compile"
	@echo "  make bench-composition-cpu-native-sweep      CPU-native methods: Spark, Hapax, LookupFFN, Sigmoid Gating, combos"
	@echo "  make bench-composition-full-frontier-sweep-8k    Full frontier sweep at seq_len=8192 (19 exp)"
	@echo "  make bench-composition-full-frontier-sweep-16k   Full frontier sweep at seq_len=16384 (19 exp)"
	@echo "  make bench-composition-full-frontier-sweep-8k-compile    Full frontier sweep at 8k (compiled)"
	@echo "  make bench-composition-full-frontier-sweep-16k-compile   Full frontier sweep at 16k (compiled)"
	@echo "  make bench-composition-cpu-native-sweep-compile  CPU-native methods with torch.compile"
	@echo "  make bench-composition-hybrid-seq-sweep    HybridGlobalMoL (MoL+LoGo): seq_len 1k→128k (compiled + uncompiled)"
	@echo "  make bench-composition-hybrid-seq-sweep-compile    HybridGlobalMoL with torch.compile"
	@echo "  make bench-composition-ssd-inject-sweep    SSD re-inject: d256 l5 r2 seq_len 4k→128k (compiled + uncompiled)"
	@echo "  make bench-composition-ssd-inject-profile  SSD re-inject: seq_len 16k with per-step profiling (forward/backward breakdown)"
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
	@echo "  make test-all           Run unit tests only (no checkpoints)"
	@echo "  make integrate-all      Run 16 integration tests (checkpoints required)"
	@echo "  make test-all-parallel  Unit tests with pytest-xdist (-n auto)"
	@echo "  make integrate-all-parallel  Integration tests with pytest-xdist"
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
	@echo "Running: $(UV_RUN) -m tinylab.bench.runners.parallel_grid --config $(GRID_CONFIG) --total-tokens $(TOTAL_TOKENS) --workers $(WORKERS) --output-dir $(OUTPUT_DIR)"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid --config $(GRID_CONFIG) --total-tokens $(TOTAL_TOKENS) --workers $(WORKERS) --output-dir $(OUTPUT_DIR) || true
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
# Train all global token mixing families: codi, simcot, lotus, composition,
# v0, v0-allswa, v1, v2, hybrid — sweeping from fastest parameters upward
# with window, d_model, layers, seq_len, and YaRN context extension sweeps.
#
# Throughput ramps over several minutes on CPU. We use 10M tokens to let
# throughput stabilize before the run ends, and sample every 10 steps to
# capture the ramp trajectory for analysis.
#
# Usage:
#   make train-production-reasoning-global          # serial, 25M tokens
#   make train-production-reasoning-global TOKENS=500000   # quick test
# ---------------------------------------------------------------------------

.PHONY: train-production-reasoning-global

train-production-reasoning-global:
	@echo "=== M2R Train-Production-Reasoning-Global: all global token mixing families ==="
	@echo "Families: codi, simcot, lotus, composition, v0, v0-allswa, v1, v2, hybrid"
	@echo "Sweep: window=64..512, d=64..512, layers=1..3, seq=4k..16k, yarn=0/2x/4x/8x"
	@echo "Early stop: min_tok_s=50000"
	@echo "Throughput sample: every 10 steps (captures ramp-over-time trajectory)"
	@echo "Dataset: LittleCurriculum-Chat math.parquet"
	@echo "Config: bench/experiments_grid_global_new.yaml"
	@echo ""
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid --config bench/experiments_grid_global_new.yaml --total-tokens $(TOTAL_TOKENS) --throughput-sample-every 10 --mode serial --output-dir $(OUTPUT_DIR)
	@echo ""
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# Short sequence grid sweep: composition d128 l3 r3 w64/128/256 at 1k/2k/4k
#
# Usage:
#   make train-production-reasoning-global-short   # serial, 25M tokens
# ---------------------------------------------------------------------------

.PHONY: train-production-reasoning-global-short

train-production-reasoning-global-short:
	@echo "=== M2R Short-Seq Grid Sweep: composition d128 l3 r3 w64/128/256 at 1k/2k/4k/8k/16k ==="
	@echo "Seq lengths: 1024, 2048, 4096, 8192, 16384"
	@echo "Windows: 64, 128, 256"
	@echo "D models: 128, 256"
	@echo "Total experiments: 30 (5 seq × 3 window × 2 d)"
	@echo "Total tokens: $(TOTAL_TOKENS)"
	@echo "Config: bench/experiments_grid_short_seq_full.yaml"
	@echo ""
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid --config bench/experiments_grid_short_seq_full.yaml --total-tokens $(TOTAL_TOKENS) --throughput-sample-every 10 --mode serial --output-dir $(OUTPUT_DIR)
	@echo ""
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# Train Production Reasoning Global: parallel mode (4 workers)
# ---------------------------------------------------------------------------
# Usage:
#   make train-production-reasoning-global-parallel          # parallel, 25M tokens
#   make train-production-reasoning-global-parallel WORKERS=2  # 2 workers
# ---------------------------------------------------------------------------

.PHONY: train-production-reasoning-global-parallel

train-production-reasoning-global-parallel:
	@echo "=== M2R Train-Production-Reasoning-Global PARALLEL: all global token mixing families ==="
	@echo "Families: codi, simcot, lotus, composition, v0, v0-allswa, v1, v2, hybrid"
	@echo "Sweep: window=64..512, d=64..512, layers=1..3, seq=4k..16k, yarn=0/2x/4x/8x"
	@echo "Early stop: min_tok_s=50000"
	@echo "Throughput sample: every 10 steps (captures ramp-over-time trajectory)"
	@echo "Dataset: LittleCurriculum-Chat math.parquet"
	@echo "Config: bench/experiments_grid_global_new.yaml"
	@echo ""
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid --config bench/experiments_grid_global_new.yaml --total-tokens $(TOTAL_TOKENS) --throughput-sample-every 10 --mode parallel --workers $(WORKERS) --output-dir $(OUTPUT_DIR)
	@echo ""
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# 131k Context Training: global-mixing families (v2, v0-allswa, hybrid)
# Inspired by make train-all but targets production reasoning benchmark models
# at 131,072 sequence length with 512-d models and 6/8/12 layer sweeps.
#
# Usage:
#   make train-131k           # smoke: 100K tokens, 1 config per model
#   make train-131k TOKENS=1000000  # 1M tokens, 1 config per model
#   make train-131k TOKENS=5000000 WORKERS=4  # 5M tokens, parallel
# ---------------------------------------------------------------------------

.PHONY: train-131k

train-131k:
	@echo "=== M2R Train-131k: 16k train + YaRN 8x → 131k effective, global-mixing models ==="
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Models: v2, v0-allswa-4l, v0-allswa-3l, v0-allswa-2l, v0-allswa-1l, v0, v0-d192, hybrid, composition"
	@echo "Seq len: 16384 (train) → 131k effective (YaRN 8x ntk_by_parts)"
	@echo "Running via: $(UV_RUN) scripts/train_131k_all.py"
	@echo ""
	@PYTHONUNBUFFERED=1 $(UV_RUN) scripts/train_131k_all.py \
		--total-tokens $(TOTAL_TOKENS) \
		--wandb-project m2r-train-131k \
		--wandb-offline \
		--min-tok-s 30.0 \
		--yarn-factor 8.0 \
		--yarn-mode ntk_by_parts \
		--extension-mode training \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# Train v0-rlt-d128-l2-e1-dec1-tied-s512 on 3 datasets sequentially
# ---------------------------------------------------------------------------

.PHONY: train-full

train-full:
	@echo "=== M2R Training: v0-rlt-d128-l2-e1-dec1-tied-s512, 500M tokens per dataset ==="
	@echo "Datasets: littlecurriculum-chat, OpenR1-Math-220k, OpenThoughts-114k"
	@echo "Running via: $(UV_RUN) -m $(M2R_MODULE) --config tinylab/bench/experiments_train_single.yaml"
	@echo ""
	$(UV_RUN) -m $(M2R_MODULE) --config tinylab/bench/experiments_train_single.yaml --total-tokens $(TOTAL_TOKENS)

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
	@echo "=== M2R Test-All: unit tests only (no checkpoints) ==="
	@PYTHONPATH=.. uv run python -m pytest tinylab/tests/test_*.py tinylab/scripts/test_stored_params.py --tb=short -q --color=yes

# ---------------------------------------------------------------------------
# Integration: checkpoint-dependent tests (integrate_ prefix)
# ---------------------------------------------------------------------------

.PHONY: integrate-all

integrate-all:
	@echo "=== M2R Integration-All: checkpoint-dependent tests (16 files) ==="
	@PYTHONPATH=.. uv run python -m pytest tests/integrate_*.py --tb=short -q --color=yes || true
	@echo "(Exit: skipped = checkpoints not found; this is expected without trained checkpoints)"

# ---------------------------------------------------------------------------
# Parallel test targets (pytest-xdist, -n auto = one worker per core)
# ---------------------------------------------------------------------------

.PHONY: test-all-parallel

test-all-parallel:
	@echo "=== M2R Test-All Parallel: unit tests (pytest-xdist, -n auto) ==="
	@PYTHONPATH=.. uv run python -m pytest tinylab/tests/test_*.py tinylab/scripts/test_stored_params.py --tb=short -q --color=yes -n auto

.PHONY: integrate-all-parallel

integrate-all-parallel:
	@echo "=== M2R Integration-All Parallel: checkpoint tests (pytest-xdist, -n auto) ==="
	@PYTHONPATH=.. uv run python -m pytest tinylab/tests/integrate_*.py --tb=short -q --color=yes -n auto || true
	@echo "(Exit: skipped = checkpoints not found; this is expected without trained checkpoints)"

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
	@$(UV_RUN) -m tinylab.bench.suites.bench_speed --output-dir $(OUTPUT_DIR) $(COMPILE_ARG)
	@echo ""
	@echo "Step 2/5: Component latency benchmarks (all 18 catalog components)..."
	@$(UV_RUN) -m tinylab.bench.suites.bench_layers $(SEQ_LENS_ARGS) --output-dir $(OUTPUT_DIR) $(COMPILE_ARG)
	@echo ""
	@echo "Step 3/5: v1 benchmarks + equivalence tests..."
	@$(UV_RUN) -m tinylab.bench.suites.bench_v1 --output-dir $(OUTPUT_DIR) $(COMPILE_ARG)
	@echo ""
	@echo "Step 4/5: torch.compile impact (bench_compile)..."
	@if [ -z "$(COMPILE_ARG)" ]; then \
		$(UV_RUN) -m tinylab.bench.suites.bench_compile --seq-lens $(SEQ_LENS) --output-dir $(OUTPUT_DIR); \
	else \
		echo "(skipped — already running with compile)"; \
	fi
	@echo ""
	@echo "Step 5/5: All 16 model families..."
	@$(UV_RUN) -m tinylab.bench.suites.bench_all_families --seq-len $(SEQ_LENS) --output-dir $(OUTPUT_DIR) $(COMPILE_ARG)

bench-speed:
	@echo ""
	@echo "=== Speed benchmark: v0 vs v1 ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_speed

bench-layers:
	@echo ""
	@echo "=== Layer benchmarks: v0 components ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_layers

bench-v1:
	@echo ""
	@echo "=== v1 benchmarks + equivalence tests ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_v1

bench-benchlayers:
	@echo ""
	@echo "=== Suite 24: all 18 catalog components + full model tok/s ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_layers $(SEQ_LENS_ARGS)

# ---------------------------------------------------------------------------
# Grid sweep: all families x d_model x n_layers x seq_len
# ---------------------------------------------------------------------------

.PHONY: bench-grid bench-grid-smoke bench-grid-quick bench-grid-full bench-grid-production bench-grid-production-reasoning

bench-grid-smoke:
	@echo "=== Grid sweep smoke: 1 family, d=64, l=1, seq=128 ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --smoke --families v0-allswa

bench-grid-quick:
	@echo "=== Grid sweep quick: all families, d=64/128, l=1/2, seq=64..512 ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier quick

bench-grid-full:
	@echo "=== Grid sweep full: all families, d=64/128/256, l=1/2/4/6/12, seq=64..4096 ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier full

bench-grid-production:
	@echo "=== Grid sweep production: d=128/256/512/1024/2048/4096, l=1/2/4/6/12, seq=512..32768 ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier production

bench-grid-production-reasoning:
	@echo "=== Grid sweep 131k context: global mixing families (d=512/1024/2048, l=6/8/12, seq=131072) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier production_reasoning_131k
	@echo ""
	@echo "=== Grid sweep production_reasoning (d=512/1024/2048, l=6/8/12, seq=8192/16384/32768) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier production_reasoning
	@echo ""
	@echo "=== Grid sweep all families baseline (d=512, l=6, seq=8192) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier all_families

bench-grid: bench-grid-production
	@echo "=== Grid sweep: alias for bench-grid-production ==="

# Parallel grid sweep targets
.PHONY: bench-grid-smoke-parallel bench-grid-quick-parallel bench-grid-full-parallel bench-grid-parallel

bench-grid-smoke-parallel:
	@echo "=== Grid sweep smoke (parallel): 1 family, WORKERS=$(WORKERS) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --smoke --families v0-allswa --workers $(WORKERS)

bench-grid-quick-parallel:
	@echo "=== Grid sweep quick (parallel): all families, WORKERS=$(WORKERS) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier quick --workers $(WORKERS)

bench-grid-full-parallel:
	@echo "=== Grid sweep full (parallel): all families, WORKERS=$(WORKERS) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier full --workers $(WORKERS)

bench-grid-parallel:
	@echo "=== Grid sweep production (parallel): all families, WORKERS=$(WORKERS) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier production --workers $(WORKERS)

# ---------------------------------------------------------------------------
# Bench-families: unified benchmark for all 16 model families
# ---------------------------------------------------------------------------

.PHONY: bench-families bench-smoke-all

bench-smoke-all:
	@echo "=== All-family benchmark (smoke): 1 seq len, 1 layer, 3 steps ==="
	@echo "Running via: $(UV_RUN) -m tinylab.bench.suites.bench_all_families --smoke"
	@echo ""
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --smoke

bench-families:
	@echo "=== All-family benchmark: all 16 families, $(SEQ_LENS) seq lengths ==="
	@echo "Running via: $(UV_RUN) -m tinylab.bench.suites.bench_all_families --seq-len $(SEQ_LENS)"
	@echo ""
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --seq-len $(SEQ_LENS)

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
	@PYTHONPATH=.. uv run -m tinylab.bench.select_fastest \
		--input $(LATEST)/grid_metrics.jsonl \
		--top $(N) \
		--output $(OUTPUT_DIR)/fastest$(N).yaml
	@PYTHONUNBUFFERED=1 PYTHONPATH=.. uv run -m tinylab.bench.runners \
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
	@PYTHONPATH=.. uv run -m tinylab.bench.gen_train_top \
		--input $(LATEST)/fastest10.yaml \
		--output $(OUTPUT_DIR)/train_top.yaml
	@echo ""
	@PYTHONUNBUFFERED=1 $(UV_RUN) -m $(M2R_MODULE) \
		--config $(OUTPUT_DIR)/train_top.yaml \
		--output-dir $(OUTPUT_DIR)
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# Individual runner suites — each suite module is callable via make bench-<name>
# ---------------------------------------------------------------------------

# Suite 4: Model architecture (16 families x forward/backward + component metrics)
bench-model-architecture:
	@echo "=== Suite 4: Model Architecture ==="
	$(UV_RUN) -m tinylab.bench.suites.model_architecture

# Suite 5: Training methods (STaR, TPT, Quiet-STaR, GRPO, CriticFreeRL)
bench-training-methods:
	@echo "=== Suite 5: Training Methods ==="
	$(UV_RUN) -m tinylab.bench.suites.training_methods

# Suite 6: Optimization features (checkpointing, rope loop, bf16, depth sampling)
bench-optimization-features:
	@echo "=== Suite 6: Optimization Features ==="
	$(UV_RUN) -m tinylab.bench.suites.optimization_features

# Suite 7: Loss functions (cross-entropy vs adaptive softmax)
bench-loss-functions:
	@echo "=== Suite 7: Loss Functions ==="
	$(UV_RUN) -m tinylab.bench.suites.loss_functions

# Suite 8: Elicitation (trace generation, filter, retrain)
bench-elicitation:
	@echo "=== Suite 8: Elicitation ==="
	$(UV_RUN) -m tinylab.bench.suites.elicitation

# Suite 9: MoE routing
bench-moe-routing:
	@echo "=== Suite 9: MoE Routing ==="
	$(UV_RUN) -m tinylab.bench.suites.moe_routing

# Suite 10: LoopBlock
bench-loop-block:
	@echo "=== Suite 10: LoopBlock ==="
	$(UV_RUN) -m tinylab.bench.suites.loop_block

# Suite 11: V2+Hybrid models
bench-v2-model:
	@echo "=== Suite 11: V2+Hybrid Models ==="
	$(UV_RUN) -m tinylab.bench.suites.v2_hybrid

# Suite 13: Speed benchmark
bench-speed-benchmark:
	@echo "=== Suite 13: Speed Benchmark ==="
	$(UV_RUN) -m tinylab.bench.suites.speed_benchmark

# Suite 14: Component benchmarks
bench-component-benchmarks:
	@echo "=== Suite 14: Component Benchmarks (redirected to bench-layers) ==="
	$(MAKE) bench-layers

# Suite 15: Data pipeline
bench-data-pipeline:
	@echo "=== Suite 15: Data Pipeline ==="
	$(UV_RUN) -m tinylab.bench.suites.data_pipeline

# Suite 16: Component (throughput, loss, cache, TPS/LPS)
bench-component:
	@echo "=== Suite 16: Component ==="
	$(UV_RUN) -m tinylab.bench.suites.component

# Suite 17: Composed models
bench-composed-models:
	@echo "=== Suite 17: Composed Models ==="
	$(UV_RUN) -m tinylab.bench.suites.composed_models

# Suite 19: Seq len scaling
bench-seq-len-scaling:
	@echo "=== Suite 19: Seq Len Scaling ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_seq_scaling

# Suite 20: MoE routing quality
bench-moe-routing-quality:
	@echo "=== Suite 20: MoE Routing Quality ==="
	$(UV_RUN) -m tinylab.bench.suites.moe_routing_quality

# Suite 22: LoopBlock scaling
bench-loop-block-scaling:
	@echo "=== Suite 22: LoopBlock Scaling ==="
	$(UV_RUN) -m tinylab.bench.suites.loop_block_scaling

# Suite 23: Speed scaling
bench-speed-scaling:
	@echo "=== Suite 23: Speed Scaling ==="
	$(UV_RUN) -m tinylab.bench.suites.speed_scaling

# Suite 24: All components
bench-component-bench-all:
	@echo "=== Suite 24: All Components ==="
	$(UV_RUN) -m tinylab.bench.suites.component_bench_all

# Suite 25: Context window extension
bench-context-window-extension:
	@echo "=== Suite 25: Context Window Extension ==="
	$(UV_RUN) -m tinylab.bench.suites.context_window_extension

# ---------------------------------------------------------------------------
# CLI suites — standalone scripts
# ---------------------------------------------------------------------------

bench-compile:
	@echo "=== CLI torch.compile impact ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_compile --seq-lens $(SEQ_LENS)

bench-v1-model:
	@echo "=== CLI v1 model (V1Model vs v0 full forward/backward) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_v1_model

bench-v1-tokenizers:
	@echo "=== CLI v1 tokenizers (BPE vs unicode checkpoint compare) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_v1_tokenizers

bench-model:
	@echo "=== CLI model bench (composed model end-to-end) ==="
	$(UV_RUN) -m tinylab.bench.suites.model_bench

bench-variants:
	@echo "=== CLI model variants (v0 vs v1 serial CPU compare) ==="
	$(UV_RUN) -m tinylab.bench.suites.model_variants

# ---------------------------------------------------------------------------
# Script targets
# ---------------------------------------------------------------------------

scripts/train-all:
	@echo "=== Train all (scripts/train_all.py) ==="
	$(UV_RUN) scripts/train_all.py

scripts/train-verify:
	@echo "=== Train verify (scripts/train_verify.py) ==="
	$(UV_RUN) scripts/train_verify.py

scripts/download-data:
	@echo "=== Download data (scripts/download_data.py) ==="
	$(UV_RUN) scripts/download_data.py

scripts/download-tokenizer:
	@echo "=== Download tokenizer (scripts/download_tokenizer.py) ==="
	$(UV_RUN) scripts/download_tokenizer.py

scripts/sample-datasets:
	@echo "=== Sample datasets (scripts/sample_datasets.py) ==="
	$(UV_RUN) scripts/sample_datasets.py

scripts/prepare-arithmetic-data:
	@echo "=== Prepare arithmetic data (scripts/prepare_arithmetic_data.py) ==="
	$(UV_RUN) scripts/prepare_arithmetic_data.py

# ---------------------------------------------------------------------------
# Unified suite runner — run any suite by name
# Usage: make bench-suite SUITE=model_architecture
# ---------------------------------------------------------------------------

.PHONY: bench-suite
bench-suite:
	@echo "=== Running suite: $(SUITE) ==="
	@if [ -z "$(SUITE)" ]; then \
		echo "ERROR: SUITE= required. E.g. make bench-suite SUITE=model_architecture"; \
		echo "Available suites:"; \
		$(UV_RUN) -m tinylab.catalog --list 2>/dev/null || true; \
		exit 1; \
	fi
	$(UV_RUN) -m tinylab.bench.suites.$(SUITE)

# ---------------------------------------------------------------------------
# Composition Model Staged Pretrain: d128 l3 r3 w128 on Nemotron datasets
#
# 6-stage pipeline: 4 pretrain configs → 2 SFT configs
# Each stage resumes from the previous checkpoint.
# Uses HF_DATASETS_OFFLINE=1 for cached data, W&B online for tracking.
#
# Usage:
#   make train-composition-pretrain   # Full pipeline (~8.5B tokens)
# ---------------------------------------------------------------------------

.PHONY: train-composition-pretrain

train-composition-pretrain:
	@echo "=== Composition Model Pretrain: d256 l3 r3 w128 ==="
	@echo "Pipeline: 4 pretrain (100M tokens each) + 2 SFT (100M tokens each) at seq_len=8192"
	@echo "Dataset: Nemotron (HF cached), W&B online"
	@echo "Config: experiments/composition-d256-l3-r3-w128.yaml"
	@echo ""
	HF_DATASETS_OFFLINE=1 $(UV_RUN) $(INDUCTOR_FLAGS) python -m tinylab.train \
		--model composition \
		--config experiments/composition-d256-l3-r3-w128.yaml \
		--compile \
		--data-source huggingface \
		--wandb-project m2r-composition-pretrain-8192-$(shell date -u +%Y%m%dT%H%M%SZ)
	@echo ""
	@echo "=== Composition pretrain pipeline complete ==="

# ---------------------------------------------------------------------------
# Composition Model VSL Ramp: d256 l3 r3 w128, 18 stages
#
# 4-phase sequence-length ramp across 4 pretrain datasets:
#   Phase 1 (stages 1-4):   seq_len=8k   × 2.5M tokens each = 10M
#   Phase 2 (stages 5-8):   seq_len=16k  × 2.5M tokens each = 10M
#   Phase 3 (stages 9-12):  seq_len=32k  × 2.5M tokens each = 10M
#   Phase 4 (stages 13-16): seq_len=64k  × 2.5M tokens each = 10M
#   SFT Stage 17: 10M math tokens at 64k
#   SFT Stage 18: 10M code tokens at 64k
# Total: 60M tokens (smoke test)
#
# Each stage resumes from the previous checkpoint.
# Unique seed per stage for data variety (different shuffled slice per revisit).
# Uses HF_DATASETS_OFFLINE=1 for cached data, W&B online for tracking.
#
# Usage:
#   make train-composition-ramp
# ---------------------------------------------------------------------------

.PHONY: train-composition-ramp

train-composition-ramp:
	@echo "=== Composition Model Ramp: d256 l3 r3 w128 ==="
	@echo "Pipeline: 25 pretrain stages (50M tokens each, seq 8k→16k→32k→64k→128k) + 7 SFT reasoning stages (100M tokens each) = ~2.04B total"
	@echo "Dataset: Nemotron (HF cached), W&B online"
	@echo "Config: experiments/composition-d256-l3-r3-w128-ramp.yaml"
	@echo ""
	HF_DATASETS_OFFLINE=1 $(UV_RUN) $(INDUCTOR_FLAGS) python -m tinylab.train \
		--model composition \
		--config experiments/composition-d256-l3-r3-w128-ramp.yaml \
		--data-source huggingface \
		--compile \
		--wandb-project m2r-composition-ramp-$(shell date -u +%Y%m%dT%H%M%SZ)
	@echo ""
	@echo "=== Composition ramp pipeline complete ==="

# ---------------------------------------------------------------------------
# Composition Model Ramp — Smoketest
#
# Same pipeline as train-composition-ramp but 1M tokens per stage + 1 epoch
# for small datasets. Fast validation run.
#
# Usage:
#   make train-composition-ramp-smoke
# ---------------------------------------------------------------------------

.PHONY: train-composition-ramp-smoke

train-composition-ramp-smoke:
	@echo "=== Composition Model Ramp Smoketest: d256 l3 r3 w128 ==="
	@echo "Pipeline: 27 stages, 1M tokens each (smoketest)"
	@echo "Dataset: Nemotron (HF cached), W&B online"
	@echo "Config: experiments/composition-d256-l3-r3-w128-ramp-smoketest.yaml"
	@echo ""
	HF_DATASETS_OFFLINE=1 $(UV_RUN) $(INDUCTOR_FLAGS) python -m tinylab.train \
		--model composition \
		--config experiments/composition-d256-l3-r3-w128-ramp-smoketest.yaml \
		--data-source huggingface \
		--compile \
		--wandb-project m2r-composition-ramp-smoke-$(shell date -u +%Y%m%dT%H%M%SZ)
	@echo ""
	@echo "=== Composition ramp smoketest complete ==="

# ---------------------------------------------------------------------------
# Composition Model Optimized: Muon + MoL + MOR + LoGo + max-autotune
#
# Architecture: d256 l3 r3 w128 (w256 d512 l3 r3)
# Optimizer: MuonWithAuxAdam (muon for 2D params, AdamW for 1D params)
# Compile: max-autotune (peak performance, disables checkpointing)
# Structure: d512 split into 4 thin layers (MoL), 3/4 active (k_active=3, n_blocks=4)
# Components: MoL (mixture-of-layers) + MOR (router) + LoGo (local-global attention)
#
# Usage:
#   make train-composition-optimized
# ---------------------------------------------------------------------------

.PHONY: train-composition-optimized

train-composition-optimized:
	@echo "=== Composition Model Optimized: d256 l3 r3 w128, Muon + MoL + MOR + LoGo + max-autotune ==="
	@echo "Pipeline: 27 stages, 50M tokens each (pretrain) + 100M tokens each (SFT reasoning) = ~2.04B total"
	@echo "Optimizer: MuonWithAuxAdam | Compile: max-autotune | Checkpointing: disabled"
	@echo "MoL: 4 thin layers (d_thin=128), 3/4 active | LoGo: pool_ratio=4"
	@echo "Dataset: Nemotron (HF cached), W&B online"
	@echo "Config: experiments/composition-d256-l3-r3-w128-optimized.yaml"
	@echo ""
	HF_DATASETS_OFFLINE=1 $(UV_RUN) $(INDUCTOR_FLAGS) python -m tinylab.train \
		--model composition \
		--config experiments/composition-d256-l3-r3-w128-optimized.yaml \
		--data-source huggingface \
		--device mps \
		--compile \
		--compile-mode max-autotune \
		--wandb-project composition-optimized-$(shell date -u +%Y%m%dT%H%M%SZ)
	@echo ""
	@echo "=== Composition optimized pipeline complete ==="

# ---------------------------------------------------------------------------
# Composition Model Optimized — Smoketest
#
# Same pipeline as train-composition-optimized but 1M tokens per stage.
# Fast validation run.
#
# Usage:
#   make train-composition-optimized-smoke
# ---------------------------------------------------------------------------

.PHONY: train-composition-optimized-smoke train-composition-optimized-infer train-composition-optimized-smoke-light

train-composition-optimized-smoke:
	@echo "=== Composition Model Optimized Smoketest: d256 l3 r3 w128 ==="
	@echo "Pipeline: 27 stages, 1M tokens each (smoketest)"
	@echo "Optimizer: MuonWithAuxAdam | Compile: max-autotune | Checkpointing: disabled"
	@echo "MoL: 4 thin layers (d_thin=128), 3/4 active | LoGo: pool_ratio=4"
	@echo "Dataset: Nemotron (HF cached), W&B online"
	@echo "Config: experiments/composition-d256-l3-r3-w128-optimized-smoketest.yaml"
	@echo ""
	HF_DATASETS_OFFLINE=1 $(UV_RUN) $(INDUCTOR_FLAGS) python -m tinylab.train \
		--model composition \
		--config experiments/composition-d256-l3-r3-w128-optimized-smoketest.yaml \
		--data-source huggingface \
		--device mps \
		--compile \
		--compile-mode max-autotune \
		--wandb-project composition-optimized-smoke-$(shell date -u +%Y%m%dT%H%M%SZ)
	@echo ""
	@echo "=== Composition optimized smoketest complete ==="

train-composition-optimized-smoke-light:
	@echo "=== Composition Model Optimized Smoketest: d256 l3 r3 w128 ==="
	@echo "Pipeline: 27 stages, 1M tokens each (smoketest)"
	@echo "Optimizer: MuonWithAuxAdam | Compile: reduce-overhead (macOS-safe) | OMP=12 (16-core CPU) | Checkpointing: disabled"
	@echo "MoL: 4 thin layers (d_thin=128), 3/4 active | LoGo: pool_ratio=4"
	@echo "Dataset: Nemotron (HF cached), W&B online"
	@echo "Config: experiments/composition-d256-l3-r3-w128-optimized-smoketest-light.yaml"
	@echo ""
	HF_DATASETS_OFFLINE=1 OMP_NUM_THREADS=12 $(UV_RUN) $(INDUCTOR_FLAGS) python -m tinylab.train \
		--model composition \
		--config experiments/composition-d256-l3-r3-w128-optimized-smoketest-light.yaml \
		--data-source huggingface \
		--device cpu \
		--compile \
		--compile-mode reduce-overhead \
		--wandb-project m2r-composition-optimized-smoke-light$(shell date -u +%Y%m%dT%H%M%SZ)
	@echo ""
	@echo "=== Composition optimized smoketest complete ==="

# ---------------------------------------------------------------------------
# Composition Model Optimized — Inference Verification
#
# Loads the optimized model checkpoint, verifies MoL/LoGo config,
# and tests generation with greedy, sampled, DRY-C, and LZ penalty modes.
# Escapes character repetition basin via DRY-C + LZ penalties.
#
# Usage:
#   make train-composition-optimized-infer
# ---------------------------------------------------------------------------

train-composition-optimized-infer:
	@echo "=== Composition Model Optimized — Inference Verification ==="
	@echo "Loading checkpoint, testing MoL/LoGo config, DRY-C + LZ penalties"
	@echo ""
	PYTHONPATH=.. uv run python scripts/verify_optimized_inference.py
	@echo ""
	@echo "=== Inference verification complete ==="

# ---------------------------------------------------------------------------
# Production Composition Benchmark: seq_len sweep (4k → 128k)
#
# Model: composition-d256-l3-r3-w128-ramp (d_model=256, n_layers=3, n_rounds=3,
#                                         n_experts=3, window=128)
# Sweeps: seq_len [4k, 8k, 16k, 32k, 64k, 128k] × compile [false, true]
# Runs the parallel_grid runner twice: once without --compile, once with --compile.
# W&B project: m2r-composition-seq-sweep
#
# Usage:
#   make bench-composition-seq-sweep   # runs both compiled and uncompiled
# ---------------------------------------------------------------------------

.PHONY: bench-composition-seq-sweep

bench-composition-seq-sweep:
	@echo "============================================================"
	@echo "PRODUCTION COMPOSITION SEQ-LEN SWEEP (torch.compile)"
	@echo "============================================================"
	@$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_seq_sweep_compile.yaml \
		--total-tokens 5000000 \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Composition seq-len sweep complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

	@echo ""
	@echo "============================================================"
	@echo "PRODUCTION COMPOSITION SEQ-LEN SWEEP (no-compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_seq_sweep.yaml"
	@echo "Seq lengths: 4k, 8k, 16k, 32k, 64k, 128k"
	@echo "Models: 6 experiments (uncompiled)"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_seq_sweep.yaml \
		--total-tokens 5000000 \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)

# ---------------------------------------------------------------------------
# Frontier Methods Sweep — all optional/composable features
# ---------------------------------------------------------------------------

.PHONY: bench-composition-frontier-sweep bench-composition-frontier-sweep-compile

bench-composition-frontier-sweep:
	@echo "============================================================"
	@echo "COMPOSITION FRONTIER METHODS SWEEP (no-compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_frontier_sweep.yaml"
	@echo "Methods: baseline, unlikelihood, sampled_softmax, adaptive_softmax, combinations"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_frontier_sweep.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Frontier sweep complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

bench-composition-frontier-sweep-compile:
	@echo "============================================================"
	@echo "COMPOSITION FRONTIER METHODS SWEEP (torch.compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_frontier_sweep.yaml"
	@echo "Compile: max_autotune"
	@echo "Methods: baseline, unlikelihood, sampled_softmax, adaptive_softmax, combinations"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_frontier_sweep.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Frontier sweep (compiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# Full AMX Seq Length Sweep — compiled, 4k/8k/16k/32k + baseline at 16k
# ---------------------------------------------------------------------------

.PHONY: bench-composition-full-amx-seq-sweep bench-composition-full-amx-seq-sweep-compile bench-composition-full-amx-seq-sweep-uncompiled

bench-composition-full-amx-seq-sweep:
	@echo "============================================================"
	@echo "COMPOSITION FULL AMX SEQ LENGTH SWEEP (no-compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_full_amx_seq_sweep.yaml"
	@echo "Seq lengths: 4k, 8k, 16k, 32k + baseline at 16k"
	@echo "Compile: false (uncompiled)"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_full_amx_seq_sweep.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Full AMX seq sweep complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

bench-composition-full-amx-seq-sweep-compile:
	@echo "============================================================"
	@echo "COMPOSITION FULL AMX SEQ LENGTH SWEEP (torch.compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_full_amx_seq_sweep.yaml"
	@echo "Seq lengths: 4k, 8k, 16k, 32k + baseline at 16k"
	@echo "Compile: max_autotune"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_full_amx_seq_sweep.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Full AMX seq sweep (compiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"
.PHONY: bench-composition-full-amx-seq-sweep-uncompiled
bench-composition-full-amx-seq-sweep-uncompiled:
	@echo "============================================================"
	@echo "COMPOSITION FULL AMX SEQ LENGTH SWEEP (uncompiled)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_full_amx_seq_sweep_uncompiled.yaml"
	@echo "Seq lengths: 4k, 8k, 16k + baseline at 16k"
	@echo "Compile: false"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_full_amx_seq_sweep_uncompiled.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Full AMX seq sweep (uncompiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# CPU-Native Frontier Methods Sweep — Spark, Hapax, LookupFFN, Sigmoid Gating
# ---------------------------------------------------------------------------

.PHONY: bench-composition-cpu-native-sweep bench-composition-cpu-native-sweep-compile

bench-composition-cpu-native-sweep:
	@echo "============================================================"
	@echo "COMPOSITION CPU-NATIVE FRONTIER SWEEP"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_cpu_native_sweep.yaml"
	@echo "Methods: Spark(8%), Hapax, LookupFFN, Sigmoid Gating, combos, full-stack"
	@echo "Compile: false, 100k tokens each, serial mode"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_cpu_native_sweep.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== CPU-native frontier sweep complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

bench-composition-cpu-native-sweep-compile:
	@echo "============================================================"
	@echo "COMPOSITION CPU-NATIVE FRONTIER SWEEP (torch.compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_cpu_native_sweep.yaml"
	@echo "Methods: Spark(8%), Hapax, LookupFFN, Sigmoid Gating, combos, full-stack"
	@echo "Compile: max-autotune, 100k tokens each, serial mode"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_cpu_native_sweep.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--compile \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== CPU-native frontier sweep (compiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# Sampled Softmax Proposal Distribution Sweep — neg_power × neg_floor
# ---------------------------------------------------------------------------

.PHONY: bench-composition-sampled-softmax-sweep bench-composition-logo-sweep

bench-composition-sampled-softmax-sweep:
	@echo "============================================================"
	@echo "COMPOSITION SAMPLED SOFTMAX PROPOSAL DISTRIBUTION SWEEP"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_sampled_softmax_sweep.yaml"
	@echo "Sweep: neg_power [0.0, 0.5, 0.75, 1.0] × neg_floor [0, 16, 32, 64]"
	@echo "Also tests: unlikelihood + sampled, adaptive + sampled, full AMX"
	@echo "Compile: false, 100k tokens each, serial mode"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_sampled_softmax_sweep.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Sampled softmax sweep complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

bench-composition-logo-sweep:
	@echo "============================================================"
	@echo "COMPOSITION LOGO ATTENTION SWEEP"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_logo_sweep.yaml"
	@echo "Sweep: baseline SWA, LoGo pool_ratio [2, 4, 8], LoGo + sampled softmax, LoGo + MoL"
	@echo "Compile: false, 200k tokens each, serial mode"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_logo_sweep.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== LoGo attention sweep complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

bench-composition-full-frontier-sweep:
	@echo "============================================================"
	@echo "COMPOSITION FULL FRONTIER SWEEP (ALL COMPONENTS)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_full_frontier_sweep.yaml"
	@echo "Components: Spark, Hapax, LookupFFN, Sigmoid Gating, Stochastic, Venom, WASI,"
	@echo "            LoGo, MoL, Unlikelihood, Sampled Softmax, Adaptive Softmax"
	@echo "Combinations: all-cpu-native, full-amx, full-stack (all CPU-Native + AMX + LoGo)"
	@echo "Compile: false, 100k tokens each, 19 experiments, serial mode"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_full_frontier_sweep.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Full frontier sweep complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# Full Frontier Sweep at 8k seq_len
# ---------------------------------------------------------------------------

.PHONY: bench-composition-full-frontier-sweep-8k bench-composition-full-frontier-sweep-8k-compile bench-composition-full-frontier-sweep-16k bench-composition-full-frontier-sweep-16k-compile

bench-composition-full-frontier-sweep-8k:
	@echo "============================================================"
	@echo "COMPOSITION FULL FRONTIER SWEEP — 8K SEQ_LEN"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_full_frontier_sweep_8k.yaml"
	@echo "Seq len: 8192, 19 experiments, 100k tokens each, serial mode"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_full_frontier_sweep_8k.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Full frontier 8k sweep complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

bench-composition-full-frontier-sweep-8k-compile:
	@echo "============================================================"
	@echo "COMPOSITION FULL FRONTIER SWEEP — 8K SEQ_LEN (torch.compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_full_frontier_sweep_8k.yaml"
	@echo "Seq len: 8192, compile: max_autotune, 24 experiments, serial mode"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_full_frontier_sweep_8k.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Full frontier 8k sweep (compiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

bench-composition-full-frontier-sweep-16k:
	@echo "============================================================"
	@echo "COMPOSITION FULL FRONTIER SWEEP — 16K SEQ_LEN"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_full_frontier_sweep_16k.yaml"
	@echo "Seq len: 16384, 19 experiments, 100k tokens each, serial mode"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_full_frontier_sweep_16k.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Full frontier 16k sweep complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

bench-composition-full-frontier-sweep-16k-compile:
	@echo "============================================================"
	@echo "COMPOSITION FULL FRONTIER SWEEP — 16K SEQ_LEN (torch.compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_full_frontier_sweep_16k.yaml"
	@echo "Seq len: 16384, compile: max_autotune, 24 experiments, serial mode"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_full_frontier_sweep_16k.yaml \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== Full frontier 16k sweep (compiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# HybridGlobalMoL Seq Length Sweep — 1k/2k/4k/8k/16k/32k/64k/128k
#
# Model: composition-d256-l3-r3-w128 with HybridGlobalMoL
# (MoL: 4 thin layers, k_active=3, two-level LoGo coupling)
# Sweeps: seq_len [1k, 2k, 4k, 8k, 16k, 32k, 64k, 128k]
#         × compile [false, true]
#
# Usage:
#   make bench-composition-hybrid-seq-sweep      # runs both compiled and uncompiled
#   make bench-composition-hybrid-seq-sweep-compile   # compiled only
#   make bench-composition-hybrid-seq-sweep-uncompiled  # uncompiled only
# ---------------------------------------------------------------------------

.PHONY: bench-composition-hybrid-seq-sweep bench-composition-hybrid-seq-sweep-compile bench-composition-hybrid-seq-sweep-uncompiled

bench-composition-hybrid-seq-sweep:
	@echo "============================================================"
	@echo "HYBRIDGLOBALLMOL SEQ-LEN SWEEP (torch.compile)"
	@echo "============================================================"
	@$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_hybrid_global_mol_seq_sweep_compile.yaml \
		--total-tokens 500000 \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== HybridGlobalMoL seq-len sweep (compiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

	@echo ""
	@echo "============================================================"
	@echo "HYBRIDGLOBALLMOL SEQ-LEN SWEEP (no-compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_hybrid_global_mol_seq_sweep.yaml"
	@echo "Seq lengths: 1k, 2k, 4k, 8k, 16k, 32k, 64k, 128k"
	@echo "Models: 8 experiments (uncompiled)"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_hybrid_global_mol_seq_sweep.yaml \
		--total-tokens 500000 \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)

bench-composition-hybrid-seq-sweep-compile:
	@echo "============================================================"
	@echo "HYBRIDGLOBALLMOL SEQ-LEN SWEEP (torch.compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_hybrid_global_mol_seq_sweep_compile.yaml"
	@echo "Seq lengths: 1k, 2k, 4k, 8k, 16k, 32k, 64k, 128k"
	@echo "Compile: max_autotune"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_hybrid_global_mol_seq_sweep_compile.yaml \
		--total-tokens 500000 \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== HybridGlobalMoL seq-sweep (compiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

bench-composition-hybrid-seq-sweep-uncompiled:
	@echo "============================================================"
	@echo "HYBRIDGLOBALLMOL SEQ-LEN SWEEP (uncompiled)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_hybrid_global_mol_seq_sweep.yaml"
	@echo "Seq lengths: 1k, 2k, 4k, 8k, 16k, 32k, 64k, 128k"
	@echo "Compile: false"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_hybrid_global_mol_seq_sweep.yaml \
		--total-tokens 500000 \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== HybridGlobalMoL seq-sweep (uncompiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# SSD Re-Inject Benchmark: seq_len sweep (4k → 128k)
#
# Model: composition-d256-l5-r2-w128-ssd (d_model=256, n_layers=5, n_rounds=2)
# Architecture: LoGoAttention SSD local mode + SSD chunkwise cross-attention re-inject
# Key params: d_head=64, d_ff=128, mamba3_mimo_rank=2, chunk_size=128
# Sweeps: seq_len [4k, 8k, 16k, 32k, 64k, 128k] × compile [false, true]
#
# Usage:
#   make bench-composition-ssd-inject-sweep      # runs both compiled and uncompiled
#   make bench-composition-ssd-inject-sweep-compile   # compiled only
#   make bench-composition-ssd-inject-sweep-uncompiled  # uncompiled only
# ---------------------------------------------------------------------------

.PHONY: bench-composition-ssd-inject-sweep bench-composition-ssd-inject-sweep-compile bench-composition-ssd-inject-sweep-uncompiled bench-composition-ssd-inject-profile

bench-composition-ssd-inject-sweep:
	@echo "============================================================"
	@echo "SSD RE-INJECT SEQ-LEN SWEEP (torch.compile)"
	@echo "============================================================"
	@$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_ssd_inject_sweep_compile.yaml \
		--total-tokens 500000 \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== SSD re-inject seq-len sweep (compiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

	@echo ""
	@echo "============================================================"
	@echo "SSD RE-INJECT SEQ-LEN SWEEP (no-compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_ssd_inject_sweep.yaml"
	@echo "Seq lengths: 4k, 8k, 16k, 32k, 64k, 128k"
	@echo "Models: 6 experiments (uncompiled)"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_ssd_inject_sweep.yaml \
		--total-tokens 500000 \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)

bench-composition-ssd-inject-sweep-compile:
	@echo "============================================================"
	@echo "SSD RE-INJECT SEQ-LEN SWEEP (torch.compile)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_ssd_inject_sweep_compile.yaml"
	@echo "Seq lengths: 4k, 8k, 16k, 32k, 64k, 128k"
	@echo "Compile: reduce-overhead (macOS-safe)"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_ssd_inject_sweep_compile.yaml \
		--total-tokens 500000 \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== SSD re-inject seq-sweep (compiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

bench-composition-ssd-inject-sweep-uncompiled:
	@echo "============================================================"
	@echo "SSD RE-INJECT SEQ-LEN SWEEP (uncompiled)"
	@echo "============================================================"
	@mkdir -p $(OUTPUT_DIR)
	@echo "Run ID: $(RUNID)"
	@echo "Output directory: $(OUTPUT_DIR)"
	@echo "Config: bench/experiments_grid_composition_ssd_inject_sweep.yaml"
	@echo "Seq lengths: 4k, 8k, 16k, 32k, 64k, 128k"
	@echo "Compile: false"
	@echo ""
	$(UV_RUN) -m tinylab.bench.runners.parallel_grid \
		--config bench/experiments_grid_composition_ssd_inject_sweep.yaml \
		--total-tokens 500000 \
		--throughput-sample-every 10 \
		--mode serial \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== SSD re-inject seq-sweep (uncompiled) complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"

# ---------------------------------------------------------------------------
# SSD Re-Inject Profile: detailed per-step profiling at 16k
#
# Runs a single 16k experiment with torch.profiler to identify
# which operations dominate the forward/backward pass.
# Outputs a Chrome tracing JSON for visual analysis.
#
# Usage:
#   make bench-composition-ssd-inject-profile
# ---------------------------------------------------------------------------

.PHONY: bench-composition-ssd-inject-profile

bench-composition-ssd-inject-profile:
	@echo "=== SSD Re-Inject Profile: per-step breakdown at seq_len=16384 ==="
	@echo "Running profiling script..."
	@echo ""
	$(UV_RUN) python scripts/bench_ssd_inject_profile.py \
		--config experiments/composition-d256-l3-r3-w128-optimized-smoketest-light.yaml \
		--seq-len 16384 \
		--batch-size 2 \
		--steps 20 \
		--profile-steps 5 \
		--output-dir $(OUTPUT_DIR)
	@echo ""
	@echo "=== SSD re-inject profile complete ==="
	@echo "Results: $(OUTPUT_DIR)/"
	@ln -sfn $(RUNID) bench/output/latest
	@echo "Updated bench/output/latest → $(RUNID)"
