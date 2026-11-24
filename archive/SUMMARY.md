
# ============================================================================
# ARCHIVAL REVIEW — SUMMARY
# Date: 2026-11-23 (updated 2026-11-23)
# ============================================================================

## Complete Archival Review — 112 Files Reviewed

### Overview
All 112 files marked for archival have been reviewed in 27 chunks (2 files each).
The review process grounded each file against the codebase (source of truth)
and wiki (source of inspiration) to determine integration needs before archiving.

### File Moves Completed (2026-11-23)
- **108 files** moved from `scripts/` and `tinylab/scripts/` to `archive/files/scripts/`
- Chunk review notes (27 `chunk-*.md` files) remain in `archive/` as reference
- All chunk integration actions were verified before archiving

### Key Findings

#### ✅ Already integrated before archival
All bench suites, YAML configs, and tests referenced in the chunks were
already present in the repo. The archival review confirmed that:

1. **Bench suites**: 12 bench suites created from profiling scripts
   - `bench_data_loading.py` — data loading throughput
   - `bench_latency_profile.py` — inference latency
   - `bench_amx_features.py` — AMX-specific features (imitation, adaptive softmax)
   - `bench_compile.py` — torch.compile performance
   - `bench_training_step.py` — full training step timing
   - `bench_logging_overhead.py` — logging overhead
   - `bench_mask_alignment.py` — attention mask correctness
   - `bench_padding_overhead.py` — padding overhead
   - `bench_tokenizer_throughput.py` — tokenization speed
   - `bench_inference_latency.py` — inference latency
   - `bench_dataloader.py` — dataloader throughput
   - `bench_131k_context.py` — context extension benchmarks

2. **Reproduction configs**: 7 YAML configs for fastsimcot variants
   - `fastsimcot-v20-banned-256.yaml`
   - `fastsimcot-v21-banned-pua-safe.yaml`
   - `fastsimcot-v23-banned-pua-safe-unicode.yaml`
   - `fastsimcot-v24-bpe.yaml`
   - `fastsimcot-v27-unicode-no-bans.yaml`
   - `fastsimcot-v27b-unicode-pua-safe.yaml`
   - `fastsimcot-v32-unicode-pua-safe-d512.yaml`
   - `fastsimcot-reproduction-configs.md` (master reference)

3. **Code fixes**: name_to_str import fixed in dataset.py (line 41)

4. **Tests**: test_trainers.py created

5. **Server**: composition_server.py in tinylab/inference/

6. **Wiki**: littlecurriculum-chat.md, nemotron-datasets.md, fastsimcot-reproduction-configs.md

#### ⚠️ Not implemented (gaps)
The following requested items were NOT found in the repo:

1. **bench_imitation.py** — dedicated bench suite for imitation loss variants
2. **bench_sampled_softmax.py** — dedicated bench suite for sampled softmax variants
   (bench_amx_features.py covers adaptive_softmax but NOT sampled_softmax)
3. **YAML configs** — 4 YAML configs for composition experiments (imitation,
   sampled softmax, AMX features, compile comparison, simcot)
4. **Wiki pages** — 6 wiki pages (codi-architecture, simv1-architecture,
   v0-v1-architecture-comparison, hybrid-architecture, http-inference-server,
   nemotron-pretrain-dataset)

### What was archived
- All profiling scripts (bench_*, _profile_*, train_*) moved to `archive/files/scripts/`
- Chunk review notes (27 files) remain in `archive/` as reference
- Source code in `tinylab/` and `experiments/` left intact

### What was kept
- `train_base.py` — base training script (still actively used)
- `consolidated_experiments.py` — experiment summary
- `fastsimcot-banned255.json` — banned tokens reference
- All utility scripts in `scripts/` (download_data.py, prepare_*.py, test_*.py, etc.)
- All `tinylab/` source code (models, data, bench, tests, infer)

### Reproduction coverage
Anyone can reproduce the fastsimcot experiments:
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
uv run -m tinylab.bench.suites.bench_compile --steps 30
```
