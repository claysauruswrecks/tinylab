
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

#### Integration Actions Required
1. **YAML configs** — Create YAML configs in `experiments/` for fastsimcot variants
2. **Wiki pages** — Document LittleCurriculum-Chat, Nemotron datasets, SimV1, V0/V1, CODI, hybrid architectures
3. **Bench suites** — Create bench suites for:
   - `bench_131k_context.py` — 131k context training (from train_131k.py)
   - `bench_training_step.py` — 4-phase step profiler (from _profile_step.py)
   - `bench_logging_overhead.py` — Logging I/O overhead (from _profile_logstep.py, _profile_wandb.py)
   - `bench_padding_overhead.py` — Padding cost (from _profile_pad.py)
   - `bench_inference_latency.py` — Inference snapshot profiler (from _profile_snapshot.py)
   - `bench_tokenizer_throughput.py` — Tokenizer throughput (from _profile_tokenizer.py)
   - `bench_dataloader.py` — Batch creation overhead (from _profile_create_training_batch.py)
   - `bench_mask_alignment.py` — Mask/sequence alignment (from _profile_mask.py)
   - `bench_training_step.py` — Optimizer-only timing (from _profile_opt.py)

### Chunk Reference
- Chunks 1-4: Benchmark scripts (_benchmark_*.py, bench_*.py)
- Chunks 5-21: Profiling scripts (_profile_*.py)
- Chunk 22: train_131k.py, train_base.py
- Chunk 23: train_131k_all.py variants, train_codi_allswa_v37.py
- Chunk 24: 42 train_fastsimcot_*.py scripts
- Chunk 25: train_simcot_*.py, train_simv1_fast.py, train_v0/v1 scripts
- Chunk 26: train_hybrid_v41.py, train_nemotron_*.py, inspect_nemotron_*.py
- Chunk 27: composition_infer.py, profile_131k.py, shell scripts
