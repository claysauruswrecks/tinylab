# M2R training and benchmarking Makefile
#
# Usage:
#   make train-all          # Run 20M-token training for every model type
#   make train              # Alias for train-all
#   make bench-quick        # Run the full suite of quick benchmarks
#   make bench              # Alias for bench-quick
#   make bench-speed        # v0 vs v1 forward/backward speed comparison
#   make bench-layers       # Component-level latency benchmarks (v0)
#   make bench-v1           # v1 component benchmarks + equivalence tests
#   make dry-run            # Print training commands without executing
#   make rlt-grid-smoke     # RLT grid: 1M tokens, smoke test (4 exp)
#   make rlt-grid-1m        # RLT grid: 1M tokens (6 exp)
#   make rlt-grid           # RLT grid: $(TOTAL_TOKENS) tokens (6 exp)
#   make rlt-grid-smoke-all # Full grid + all models: 1M tokens

SHELL := /bin/bash
PYTHON := .venv/bin/python3
M2R_MODULE := m2r.bench.launch
GRID_CONFIG := bench/experiments_grid_all.yaml
RLT_CONFIG := bench/experiments_rlt_grid.yaml

# Override total tokens per run (default 20M). Use short values for quick tests:
#   make train-all TOTAL_TOKENS=100000   # 100k tokens (~30s per model)
#   make train-all TOTAL_TOKENS=1000000  # 1M tokens (~5m per model)
#   make train-all TOTAL_TOKENS=20000000 # 20M tokens (default, ~1h per model)
TOTAL_TOKENS ?= 20000000

# ---------------------------------------------------------------------------
# Training: one W&B project per invocation, timestamped, all model types
# ---------------------------------------------------------------------------

.PHONY: train train-all bench bench-quick bench-speed bench-layers bench-v1 dry-run rlt-grid rlt-grid-1m rlt-grid-smoke

train train-all:
	@echo "=== M2R Training: $(TOTAL_TOKENS) tokens, all model types ==="
	@echo "Running via: $(PYTHON) -m $(M2R_MODULE) --config $(GRID_CONFIG)"
	@echo ""
	$(PYTHON) -m $(M2R_MODULE) --config $(GRID_CONFIG) --total-tokens $(TOTAL_TOKENS)

# ---------------------------------------------------------------------------
# RLT-only grid: tied vs factorized, 1e+1d / 2e+2d / 2e+1d variants
# ---------------------------------------------------------------------------

rlt-grid-smoke:
	@echo "=== M2R RLT Grid: 1M tokens, smoke test ==="
	@echo "Running via: $(PYTHON) -m $(M2R_MODULE) --config $(RLT_CONFIG)"
	@echo ""
	$(PYTHON) -m $(M2R_MODULE) --config $(RLT_CONFIG) --total-tokens 1000000

rlt-grid-1m:
	@echo "=== M2R RLT Grid: 1M tokens ==="
	@echo "Running via: $(PYTHON) -m $(M2R_MODULE) --config $(RLT_CONFIG)"
	@echo ""
	$(PYTHON) -m $(M2R_MODULE) --config $(RLT_CONFIG) --total-tokens 1000000

rlt-grid:
	@echo "=== M2R RLT Grid: $(TOTAL_TOKENS) tokens ==="
	@echo "Running via: $(PYTHON) -m $(M2R_MODULE) --config $(RLT_CONFIG)"
	@echo ""
	$(PYTHON) -m $(M2R_MODULE) --config $(RLT_CONFIG) --total-tokens $(TOTAL_TOKENS)

dry-run:
	@echo "=== M2R Training: dry-run (no execution) ==="
	$(PYTHON) -m $(M2R_MODULE) --config $(GRID_CONFIG) --dry-run

# ---------------------------------------------------------------------------
# Quick benchmarks: full suite (speed + layers + v1)
# ---------------------------------------------------------------------------

bench bench-quick: bench-speed bench-layers bench-v1
	@echo ""
	@echo "=== Quick benchmark suite complete ==="

bench-speed:
	@echo ""
	@echo "=== Speed benchmark: v0 vs v1 ==="
	$(PYTHON) -m m2r.bench.bench_speed

bench-layers:
	@echo ""
	@echo "=== Layer benchmarks: v0 components ==="
	$(PYTHON) -m m2r.bench.bench_layers

bench-v1:
	@echo ""
	@echo "=== v1 benchmarks + equivalence tests ==="
	$(PYTHON) -m m2r.bench.bench_v1
