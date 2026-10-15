# Top-level Makefile for the littlemachines workspace
#
# Usage:
#   make bench-smoke-all   # Smoke test all 16 model families
#   make bench-all         # Full benchmark: all families, 3 seq lengths
#   make train-all         # Train all models (via m2r)
#   make train-fast        # Retrain fastest experiments (via m2r)
#   make bench             # Quick benchmarks (via m2r)
#   make clean             # Clean training outputs (via m2r)

.PHONY: bench-smoke-all bench-all train-all train-fast bench clean help

# Project directories — add new projects here as they grow
M2R := m2r

help:
	@echo "Available targets:"
	@echo "  bench-smoke-all   Smoke test: all model families, 1 seq len"
	@echo "  bench-all         Full benchmark: all families, 3 seq lengths"
	@echo "  train-all         Train all models (m2r)"
	@echo "  train-fast        Retrain fastest experiments (m2r)"
	@echo "  bench             Quick benchmarks (m2r)"
	@echo "  clean             Clean training outputs (m2r)"

bench-smoke-all:
	@echo "=== Workspace: bench-smoke-all ==="
	@cd $(M2R) && PYTHONPATH=.. uv run -m m2r.bench.suites.bench_all_families --smoke

bench-all:
	@echo "=== Workspace: bench-all ==="
	@cd $(M2R) && PYTHONPATH=.. uv run -m m2r.bench.suites.bench_all_families --seq-len 512 1024 2048

train-all:
	@echo "=== Workspace: train-all ==="
	@cd $(M2R) && $(MAKE) -f Makefile train-all

train-fast:
	@echo "=== Workspace: train-fast ==="
	@cd $(M2R) && $(MAKE) -f Makefile train-fast

bench:
	@echo "=== Workspace: bench ==="
	@cd $(M2R) && $(MAKE) -f Makefile bench

clean:
	@echo "=== Workspace: clean ==="
	@cd $(M2R) && $(MAKE) -f Makefile clean
