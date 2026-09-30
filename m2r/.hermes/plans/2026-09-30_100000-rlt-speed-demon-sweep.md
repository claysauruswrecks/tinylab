---
title: RLT Speed Demon — Variant Sweep & Architecture Study
created: 2026-09-30
updated: 2026-09-30
type: plan
tags: [rlt, speed, generalization, architecture, sweep]
---

# RLT Speed Demon — Variant Sweep & Architecture Study

**Goal:** Systematically explore the RLT (Recurrent Looped Transformer) design space to find the Pareto frontier of speed vs generalization. Build 3 RLT variants (small, base, large), train on 250M tokens, and compare against the existing grid.

**Architecture:** RLT uses 1 encoder SWA block + 1 decoder SWA block with tied embeddings. It achieved the best speed (375s, 666k tok/s) and best initial generalization (val_loss=0.0038) in the 250M grid. This plan explores scaling RLT's capacity while preserving its speed advantage.

**Why now:** The 250M grid proved RLT works. We need to understand its scaling properties — does more capacity help, or is the recurrent structure the key? We also need to test whether RLT generalizes to larger datasets (beyond memorization).

---

## Task 1.1: RLT Variant Definitions

**Why:** Define the variants we'll train, with exact parameters. RLT has 3 independent knobs: d_model (capacity), encoder_layers (context building), decoder_layers (recurrent depth), and sliding_window (KV cache size). We need to sweep all of them.

**Files:** `m2r/bench/experiments_grid_rlt.yaml` (new)

**Variant specs (Phase 1 — size sweep, fixed 1+1 architecture):**

| Variant | d_model | d_ff | encoder | decoder | KV cache | Params | Est. size |
|---------|---------|------|---------|---------|----------|--------|-----------|
| rlt-small | 128 | 128 | 1 SWA | 1 SWA | 16 | ~1.3M | ~7.8 MB |
| rlt-base | 256 | 256 | 1 SWA | 1 SWA | 32 | ~5.3M | ~30.2 MB |
| rlt-large | 512 | 512 | 1 SWA | 1 SWA | 64 | ~21M | ~126 MB |

**Variant specs (Phase 2 — architecture sweep, fixed d_model=256):**

| Variant | d_model | encoder | decoder | KV cache | Params | Est. time |
|---------|---------|---------|---------|----------|--------|-----------|
| rlt-1e1d | 256 | 1 SWA | 1 SWA | 32 | ~5.3M | ~375s |
| rlt-2e1d | 256 | 2 SWA | 1 SWA | 32 | ~5.8M | ~450s |
| rlt-1e2d | 256 | 1 SWA | 2 SWA | 32 | ~5.8M | ~500s |
| rlt-3e1d | 256 | 3 SWA | 1 SWA | 32 | ~6.4M | ~525s |
| rlt-1e3d | 256 | 1 SWA | 3 SWA | 32 | ~6.4M | ~650s |
| rlt-2e2d | 256 | 2 SWA | 2 SWA | 32 | ~6.3M | ~700s |
| rlt-3e3d | 256 | 3 SWA | 3 SWA | 32 | ~7.4M | ~900s |

**Variant specs (Phase 3 — KV cache sweep, fixed d_model=256, 1+1 architecture):**

| Variant | d_model | encoder | decoder | KV cache | Params | Est. time |
|---------|---------|---------|---------|----------|--------|-----------|
| rlt-kv8 | 256 | 1 SWA | 1 SWA | 8 | ~5.3M | ~350s |
| rlt-kv16 | 256 | 1 SWA | 1 SWA | 16 | ~5.3M | ~360s |
| rlt-kv32 | 256 | 1 SWA | 1 SWA | 32 | ~5.3M | ~375s |
| rlt-kv64 | 256 | 1 SWA | 1 SWA | 64 | ~5.3M | ~390s |
| rlt-kv128 | 256 | 1 SWA | 1 SWA | 128 | ~5.3M | ~410s |
| rlt-kv256 | 256 | 1 SWA | 1 SWA | 256 | ~5.3M | ~430s |

**Implementation Steps:**
1. Create `m2r/bench/experiments_grid_rlt.yaml` with all experiments
2. Each uses `model: v0-rlt` with custom config overrides
3. Phase 1: 3 experiments, 250M tokens each
4. Phase 2: 7 experiments, 250M tokens each
5. Phase 3: 6 experiments, 250M tokens each
6. Expected total: 16 experiments, ~80 minutes on GPU, ~1.5 hours on CPU

**Constraints:**
- Do NOT modify `m2r/model/rlt_model.py` — use existing model
- Config overrides go in the YAML, not in code
- Keep seq_length=512, vocab_size=16384
- RLT constructor takes: `encoder_layers`, `decoder_layers`, `sliding_window`

---

## Task 1.2: RLT Scaling Analysis

**Why:** Determine which dimension (d_model, encoder/decoder depth, or KV cache size) drives generalization vs speed.

**Files:** `results/rlt-scaling-analysis.md` (new)

**Analysis plan:**
1. For each variant, extract: training time, tokens/s, first val_loss, final val_loss, checkpoint size
2. Plot d_model vs speed (tok/s) — Phase 1
3. Plot d_model vs initial generalization (first val_loss) — Phase 1
4. Plot encoder/decoder depth vs speed and generalization — Phase 2
5. Plot KV cache size vs speed and generalization — Phase 3
6. Identify Pareto frontier: which variant offers best speed/generalization trade-off
7. If rlt-small matches rlt-base on generalization, it's the winner (fastest, smallest)
8. If more encoder/decoder layers don't improve generalization, the recurrent structure is the bottleneck, not capacity
9. If KV cache size doesn't affect generalization, smaller caches are the winner (faster)

**Verification:** Compare against v0-v2 family from the 250M grid. RLT variants should beat or match v0 on both speed and generalization.

---

## Task 2.1: RLT + Linear Attention Hybrid

**Why:** RLT is fast because it's small. The hybrid model (3 SWA + 3 Linear) is larger but still fast (384s). Test if RLT + linear attention can scale to more capacity while keeping speed.

**Files:** `m2r/model/rlt_hybrid_model.py` (new), `m2r/bench/experiments_grid_rlt.yaml` (extend)

**Architecture:** Same as RLT but replace decoder SWA blocks with LinearAttentionBlocks. Encoder stays SWA (builds context), decoder becomes linear (faster per-token throughput).

**Variant specs:**

| Variant | d_model | encoder | decoder | Params | Est. time |
|---------|---------|---------|---------|--------|-----------|
| rlt-hybrid-1e1d | 256 | 1 SWA | 1 Linear | ~5.3M | ~300s |
| rlt-hybrid-2e1d | 256 | 2 SWA | 1 Linear | ~5.8M | ~380s |
| rlt-hybrid-1e2d | 256 | 1 SWA | 2 Linear | ~5.8M | ~350s |
| rlt-hybrid-3e3d | 256 | 3 SWA | 3 Linear | ~7.4M | ~500s |

**Implementation Steps:**
1. Create `m2r/model/rlt_hybrid_model.py` following HybridModel pattern
2. Encoder: 1-3 SWA blocks (same as RLT)
3. Decoder: 1-3 LinearAttentionBlocks (same as HybridModel)
4. Tied embedding readout (same as RLT)
5. Body returns [B, d_model] (encoder output, not decoder sequence)
6. Add 4 experiments to grid YAML

**Constraints:**
- Do NOT modify existing RLT or HybridModel
- Follow HybridModel's Block interface: (x, mask, doc=None, aux=None) → tensor
- Encoder body returns [B, d_model], decoder body returns [B, T, d_model]

---

## Task 2.2: RLT Hybrid Training & Comparison

**Why:** Test if the hybrid decoder improves throughput without sacrificing generalization.

**Files:** `results/rlt-hybrid-analysis.md` (new)

**Analysis plan:**
1. Train both variants on 250M tokens
2. Compare speed against rlt-base and hybrid from 250M grid
3. Compare initial generalization against rlt-base
4. If rlt-hybrid-base beats rlt-base on speed AND matches on generalization, it's the new winner

---

## Task 3.1: RLT on Larger Dataset

**Why:** All 26 models converged to val_loss=0.0000 on LittleCurriculum. We need to test if RLT's generalization advantage holds on larger data where memorization is harder.

**Files:** `m2r/m2r/data/dataset.py` (extend), `m2r/bench/experiments_grid_rlt.yaml` (extend)

**Dataset options:**
- Option A: Use HuggingFace `c4` or `wikitext-2` (larger, more diverse)
- Option B: Use `littlelearner/LittleCurriculum-Chat` with longer sequences (seq_length=2048)
- Option C: Use a curated subset of 100M tokens from a larger corpus

**Implementation Steps:**
1. Add `data_source="c4"` or `data_source="wikitext"` to dataset.py
2. Add 3 RLT experiments on the new dataset (small, base, large)
3. Each run: 100M tokens (shorter since data is larger)
4. Compare ICL probe performance vs v0/v1/v2 on same dataset

**Constraints:**
- Keep RLT architecture unchanged — only change data
- Use same ICL probe functions (reverse_string, sum_mod_256)
- If ICL probes still not applicable (2D-body), add a sequence-level probe

---

## Task 3.2: Cross-Dataset Generalization Analysis

**Why:** Determine if RLT's advantage is dataset-specific or architecture-wide.

**Files:** `results/rlt-cross-dataset-analysis.md` (new)

**Analysis plan:**
1. For each dataset, compare RLT vs v0/v1/v2 on: convergence speed, final val_loss, ICL probe accuracy
2. If RLT wins on ALL datasets, it's the architecture to scale
3. If RLT only wins on LittleCurriculum, the advantage is dataset-specific
4. Document findings for the next grid bench

---

## Grid Plan

Add to `m2r/bench/experiments_grid_rlt.yaml`:

**Phase 1 — Size sweep (3 experiments):**
- `rlt-small`: d_model=128, d_ff=128, kv_cache=16
- `rlt-base`: d_model=256, d_ff=256, kv_cache=32
- `rlt-large`: d_model=512, d_ff=512, kv_cache=64

**Phase 2 — Architecture sweep (7 experiments):**
- `rlt-1e1d`: 1 encoder + 1 decoder (baseline)
- `rlt-2e1d`: 2 encoder + 1 decoder
- `rlt-1e2d`: 1 encoder + 2 decoder
- `rlt-3e1d`: 3 encoder + 1 decoder
- `rlt-1e3d`: 1 encoder + 3 decoder
- `rlt-2e2d`: 2 encoder + 2 decoder
- `rlt-3e3d`: 3 encoder + 3 decoder

**Phase 3 — KV cache sweep (6 experiments):**
- `rlt-kv8` through `rlt-kv256`: kv_cache=8,16,32,64,128,256

**Phase 4 — Hybrid sweep (4 experiments):**
- `rlt-hybrid-1e1d`: 1 SWA encoder + 1 Linear decoder
- `rlt-hybrid-2e1d`: 2 SWA encoder + 1 Linear decoder
- `rlt-hybrid-1e2d`: 1 SWA encoder + 2 Linear decoder
- `rlt-hybrid-3e3d`: 3 SWA encoder + 3 Linear decoder

**Phase 5 — Cross-dataset (3 experiments):**
- `rlt-small-c4`, `rlt-base-c4`, `rlt-large-c4` (on C4 dataset)

Total: 23 experiments, ~120 minutes on GPU, ~2.5 hours on CPU

---

## Success Criteria

1. **Pareto frontier identified:** We know which RLT variant is best for our use case
2. **Scaling law established:** We understand how d_model, d_ff, and KV cache affect speed/generalization
3. **RLT hybrid validated:** If rlt-hybrid-base beats rlt-base on speed with comparable generalization, it's the new baseline
4. **Cross-dataset proof:** RLT's advantage holds (or doesn't) on larger data

## Artifacts

- `m2r/model/rlt_hybrid_model.py` — new hybrid model
- `m2r/bench/experiments_grid_rlt.yaml` — new grid config
- `results/rlt-scaling-analysis.md` — phase 1 results
- `results/rlt-hybrid-analysis.md` — phase 2 results
- `results/rlt-cross-dataset-analysis.md` — phase 3 results
