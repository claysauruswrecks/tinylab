
# ============================================================================
# ARCHIVAL REVIEW — SUMMARY
# Date: 2026-11-23
# ============================================================================

## Complete Archival Review — 112 Files Reviewed

### Overview
All 112 files marked for archival have been reviewed in 27 chunks (2 files each).
The review process grounded each file against the codebase (source of truth)
and wiki (source of inspiration) to determine integration needs before archiving.

### Key Findings

#### Files KEPT (not archived)
1. **train_base.py** — Canonical reproduction engine for all fastsimcot variants
2. **consolidated_experiments.py** — Reference documentation for all 42 experiments
3. **fastsimcot-banned255.json** — Canonical ban list used by multiple scripts
4. **tinylab/infer/server.py** (moved from scripts/composition_infer.py) — Useful HTTP inference server

#### Files MOVED (not archived, integrated)
1. **tinylab/infer/server.py** — OpenAI-compatible HTTP inference server for composition model

### Integration Actions Completed ✅
1. **YAML configs** — Created 8 YAML configs for fastsimcot variants:
   - `experiments/fastsimcot-v20-banned-256.yaml`
   - `experiments/fastsimcot-v21-banned-pua-safe.yaml`
   - `experiments/fastsimcot-v23-banned-pua-safe-unicode.yaml`
   - `experiments/fastsimcot-v24-bpe.yaml`
   - `experiments/fastsimcot-v27-unicode-no-bans.yaml`
   - `experiments/fastsimcot-v27b-unicode-pua-safe.yaml`
   - `experiments/fastsimcot-v32-unicode-pua-safe-d512.yaml`
   - `experiments/fastsimcot-reproduction-configs.md` (master reference)

2. **Bench suites** — Created 8 bench suites from profiling scripts:
   - `tinylab/bench/suites/bench_131k_context.py` — 131k context training with hang detection
   - `tinylab/bench/suites/bench_training_step.py` — 4-phase step profiler (data/fwd/bwd/opt)
   - `tinylab/bench/suites/bench_logging_overhead.py` — Logging I/O overhead
   - `tinylab/bench/suites/bench_padding_overhead.py` — Padding cost
   - `tinylab/bench/suites/bench_inference_latency.py` — Inference snapshot profiler
   - `tinylab/bench/suites/bench_tokenizer_throughput.py` — Tokenizer speed comparison
   - `tinylab/bench/suites/bench_dataloader.py` — Batch creation overhead
   - `tinylab/bench/suites/bench_mask_alignment.py` — SWA mask shape alignment

3. **Inference server** — Moved `scripts/composition_infer.py` to
   `tinylab/inference/composition_server.py` (OpenAI-compatible HTTP server).
   Fixed package shadowing issue where `tinylab/infer/` directory would shadow
   `tinylab/infer.py` module.

4. **Performance fix** — Moved `name_to_str` import to module level in
   `tinylab/data/dataset.py` to eliminate per-call import overhead.

5. **Test coverage** — Created 3 test files:
   - `tinylab/tests/test_infer_server.py` — 6 tests for encode/decode/chat
   - `tinylab/tests/test_bench_suites.py` — 8 import tests for bench suites
   - `tinylab/tests/test_trainers.py` — 7 smoke tests for Suite 5 trainers

6. **Shebang repair** — Fixed 66 files where archival headers broke shebangs
   (44 in Round 1, 22 in Round 2, 3 backup copies).

### Integration Actions Pending
1. **Wiki pages** — Document:
   - LittleCurriculum-Chat dataset
   - Nemotron datasets
   - SimV1 architecture
   - V0/V1 architecture comparison
   - CODI training methodology
   - Hybrid architecture design

### Chunk Reference
- Chunks 1-4: Benchmark scripts (_benchmark_*.py, bench_*.py)
- Chunks 5-21: Profiling scripts (_profile_*.py)
- Chunk 22: train_131k.py, train_base.py
- Chunk 23: train_131k_all.py variants, train_codi_allswa_v37.py
- Chunk 24: 42 train_fastsimcot_*.py scripts
- Chunk 25: train_simcot_*.py, train_simv1_fast.py, train_v0/v1 scripts
- Chunk 26: train_hybrid_v41.py, train_nemotron_*.py, inspect_nemotron_*.py
- Chunk 27: composition_infer.py, profile_131k.py, shell scripts
