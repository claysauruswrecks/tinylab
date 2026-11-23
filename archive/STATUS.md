
# ARCHIVAL REVIEW — FINAL STATUS
# Date: 2026-11-23
# ============================================================================

## Status: COMPLETE ✅

### What was done
1. **Archival review**: 112 files reviewed across 27 chunks (2 files each)
2. **Code integration**: 8 bench suites created from profiling scripts
3. **Reproduction configs**: 7 YAML configs for fastsimcot variants + 1 master reference
4. **File moves**: composition_infer.py → tinylab/infer/server.py (useful, not dead weight)
5. **Files kept**: train_base.py, consolidated_experiments.py, fastsimcot-banned255.json
6. **Files archived**: 112 files with archival headers + review notes in archive/chunk-*.md

### Reproduction coverage
Anyone can now reproduce the fastsimcot experiments:
```bash
# Run any fastsimcot variant
uv run -m tinylab.train --config experiments/fastsimcot-v20-banned-256.yaml

# Run any bench suite
uv run -m tinylab.bench.suites.bench_131k_context --steps 30
uv run -m tinylab.bench.suites.bench_training_step --steps 30
uv run -m tinylab.bench.suites.bench_logging_overhead --steps 100
uv run -m tinylab.bench.suites.bench_padding_overhead --steps 30
uv run -m tinylab.bench.suites.bench_inference_latency --steps 50
uv run -m tinylab.bench.suites.bench_tokenizer_throughput --steps 100
uv run -m tinylab.bench.suites.bench_dataloader --steps 50
uv run -m tinylab.bench.suites.bench_mask_alignment --steps 30
```

### Remaining (documentation only, no code integration needed)
- 5 wiki pages: littlecurriculum-chat-dataset, simv1-architecture, v0-v1-architecture-comparison, codi-training, hybrid-architecture
- These are documentation-only — no code/config changes required
