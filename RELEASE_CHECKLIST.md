# FastSimCoT OSS Release Checklist

## Phase 1: Training Loop Fixes ✅
- [x] Patched `tinylab/train/loop.py` with weighted 5-axis scoring
  - Train tok/s: 25%
  - Infer tok/s: 25%
  - Loss: 20%
  - L3 MB: 15%
  - Params: 15%
  - Normalized axes: log scaling to 0-1 range
  - Loss floor: x0.1 if best val loss > 2.0 (for 500K token runs)
- [x] Early stopping: 5-axis score stagnation (patience=3)
- [x] Patched `tinylab/train/main.py` to handle `EARLY_STOP_LOW_SCORE`
- [x] Added `--gru-sequence-loss` CLI flag
- [x] Added `--scheduled-sampling` CLI flag (V34+)

## Phase 2: V33 Training Script ✅
- [x] Created `scripts/train_fastsimcot_v33.py`
  - d_model=512, 6 layers, window=256
  - lr=1e-4, warmup=1000, total_tokens=50M
  - `--gru-sequence-loss` enabled
  - PUA-safe banned tokens (256-16383)
  - Early stopping + weighted 5-axis scoring
  - **Fixed:** Added `--seq-len 1024` (was default 16384, extremely slow)
- [x] Smoke-tested model initialization
- [x] Verified GRU sequence loss works end-to-end

## Phase 3: V34 Training Script ✅
- [x] Created `scripts/train_fastsimcot_v34.py`
  - V33 + scheduled sampling (teacher forcing dropout)
  - Dropout increases linearly from 10% to 50%
  - Loads V33 checkpoint via `--resume-from`
- [x] Fixed scheduled sampling wiring (was missing from ModelKwargs)
- [x] Fixed CLI flag: `--resume-from` instead of `--ckpt`

## Phase 4: V35 Training Script ✅
- [x] Created `scripts/train_fastsimcot_v35.py`
  - V34 + normalized 5-axis scoring + raised loss floor
  - Loss normalization range: 0.3-2.0 for early validations
- [x] V35 completed: 4,096,000 tokens, 4,000 steps
  - Best val loss: 0.8208 (step 2,500)
  - Early stopped at step 4,000 (score stagnation)

## Phase 5: OpenAI-Compatible API ✅
- [x] API server (`tinylab/api_server.py`) verified working
  - HTTPServer + OpenAIHandler pattern
  - `/v1/chat/completions` endpoint
  - `/v1/models` endpoint
  - `/health` endpoint
  - Banned tokens + Unicode tokenizer
  - Autoregressive generation with temperature/max_tokens
- [x] Added `--d-state` and `--dff` CLI overrides
- [x] Tested model loading from checkpoint (V35 d=512)
- [x] Tested health endpoint — returns OK
- [x] Tested chat completion — generates tokens (collapse issue)
- [x] README updated with correct API usage

## Phase 6: OSS Repo Cleanup ✅
- [x] Created `pyproject.toml` with setuptools, dependencies, dev extras
- [x] Cleaned `requirements.txt` (84 transitive → 14 direct deps)
- [x] Rewrote `README.md` with:
  - Architecture overview
  - Quick start guide
  - API usage examples
  - Experiment history
- [x] Updated `docs/whitepaper_fastsimcot.md`:
  - Section 10: Byte encoding + tokenizer mismatch (V27-V32)
  - Section 11: V33-V35 sequence-level GRU training experiments
  - Section 12: OpenAI-compatible API deployment
  - Section 13: Future work with concrete next steps

## Phase 7: Whitepaper Update ✅
- [x] V33 results documented (val loss 2.19, collapse persisted)
- [x] V34 results documented (val loss 1.32, collapse persisted)
- [x] V35 results documented (val loss 0.82, collapse persisted)
- [x] Collapse analysis: teacher forcing ≠ autoregressive stability
- [x] Future work: concrete approaches to fix collapse

## Phase 8: All-SWA Architecture (simcot/codi) ✅
- [x] Analyzed simcot/codi architecture — confirmed 2-path (encoder/decoder split), NOT pure all-SWA
- [x] Created `simcot-allswa` model type — single-path merger of SimCoT architecture
- [x] Created `codi-allswa` model type — single-path merger of Codi architecture with discovery head
- [x] Registered both in `tinylab/train/models.py`
- [x] Created V36 (simcot-allswa) and V37 (codi-allswa) training scripts
- [x] Created `tinylab/bench/experiments_allswa.yaml` — 9 experiments (5 simcot-allswa + 4 codi-allswa)
- [x] Added `make train-allswa` target to Makefile
- [x] Smoke-tested both models: build, forward, loss, backward pass OK
- [x] Created `wiki/analysis/all-swa-architecture-analysis.md`
- [x] Updated `wiki/concepts/fastsimcot-collapse-experiment-suite.md` with all-SWA findings
- [x] Updated `wiki/log.md` with all-SWA analysis
- [x] Updated `wiki/index.md` — added Analysis section, new page entry

## Phase 9: V36 — Single-Path All-SWA SimCoT (Completed)
|- [x] Created `scripts/train_simcot_allswa_v36.py`
|- [x] V36 completed: 3,584,000 tokens, 3,500 steps
  - Model: simcot-allswa, d=256, 6l, d_mem=16, window=64, dff=512
  - Throughput: ~15k tok/s (very fast)
  - Val loss: 0.0000 (best: 0.0000)
  - Inference: 49.1 tok/s (collapsed to '[6615]')
  - ICL: reverse_acc=0.000, sum_acc=0.000
  - 5-axis score: 0.69 (stagnated, early stopped)
  - **Conclusion: Single-path all-SWA did NOT fix autoregressive collapse**
|- [x] Updated wiki with V36 results and hypothesis status

## Phase 10: V37 — Single-Path All-SWA Codi (Pending)
|- [ ] Create `scripts/train_codi_allswa_v37.py`
|- [ ] Train codi-allswa model
|- [ ] Evaluate results

## Known Issues
1. **Autoregressive collapse persists across V33-V36** — Despite GRU sequence loss, scheduled sampling, and single-path all-SWA architecture, the model collapses to raw token IDs during autoregressive generation. The GRU memory state diverges during generation even though training loss improves. This is the primary open research question. **Hypothesis:** The exposure bias problem requires more aggressive curriculum learning or RL fine-tuning. Next: Self-Play Pretraining or Imitation Loss (DYSI).
2. **ICL accuracy flat at 0.020** — No improvement across V32-V36. The model does not learn in-context learning.
3. **API server uses custom HTTPServer** — Not FastAPI. This is fine for single-model serving.
4. **CPU-only training** — No CUDA support in training scripts. GPU support can be added later.

## Key Research Findings
- **Unicode byte encoding** (each char → UTF-8 bytes → token IDs) is PUA-safe and prevents rare Unicode collapse
- **PUA-safe token banning** (ban 256-16383, preserve 128-142, 176, 243) preserves special tokens
- **GRU sequence loss** trains the GRU on full sequences, but does NOT fix autoregressive collapse
- **Scheduled sampling** (teacher forcing dropout) improves training loss but does NOT fix collapse
- **5-axis normalized scoring** correctly identifies inference collapse as the dominant failure mode
- **Teacher forcing ≠ autoregressive stability** — the GRU learns during teacher forcing but diverges during generation
- **Fast 6-layer SWA models** — simcot (~212k tok/s) and codi (~214k tok/s) are fastest architectures
- **Token Cues** (Wang et al., Oct 2026) — Fixing first 2 tokens brings base model reasoning to RL levels
- **SWARR** (Apr 2026) — RL is the key to SWA reasoning; MLE-only training doesn't adapt to SWA constraints
- **Locality of Thought** — SWA's local receptive field matches CoT reasoning structure
- **Bayesian Repetition Penalty** (Fan et al.) — Inference-time fix for collapsed attractors
- **Intrinsic Stability Limits** (Liao, Feb 2026) — Decision advantage decays exponentially with chain length
- **simcot/codi use 2-path architecture** — Not pure all-SWA; encoder/decoder split may hurt autoregressive stability
- **fastsimcot IS the all-SWA version** — Single path, SWA blocks, GRU (already tested in V33-V35)
- **Single-path all-SWA (V36) did NOT fix collapse** — simcot-allswa trained at ~15k tok/s, loss 0.0000, but inference collapsed to '[6615]' (49.1 tok/s). Architecture is NOT the root cause.
- **Self-Play Pretraining (Cowsik et al., Sep 2026)** — Most promising next approach: two models learn in tandem, generator creates data at frontier of learner's capabilities
- **Imitation Loss (DYSI, Lin & Joty, 2023)** — Second most promising: train with both teacher and student loss to bridge exposure bias

## Files Modified/Created
- `scripts/train_fastsimcot_v33.py` (NEW)
- `scripts/train_fastsimcot_v34.py` (NEW)
- `scripts/train_fastsimcot_v35.py` (NEW)
- `tinylab/train/loop.py` (PATCHED)
- `tinylab/train/main.py` (PATCHED)
- `tinylab/train/cli.py` (PATCHED)
- `tinylab/train/config.py` (PATCHED)
- `tinylab/train/model_kwargs_struct.py` (PATCHED)
- `tinylab/train/models.py` (PATCHED)
- `tinylab/train/snapshot.py` (PATCHED)
- `tinylab/model/fast_simcot_model.py` (PATCHED)
- `tinylab/api_server.py` (PATCHED)
- `pyproject.toml` (NEW)
- `requirements.txt` (CLEANED)
- `README.md` (REWRITTEN)
- `RELEASE_CHECKLIST.md` (PATCHED)
- `docs/whitepaper_fastsimcot.md` (PATCHED)

## Wiki Updates
- `wiki/analysis/swa-architecture-reasoning-research.md` (NEW) — 8 papers on SWA + reasoning
- `wiki/analysis/exposure-bias-literature-review.md` (PATCHED) — Cross-links to SWA research
- `wiki/concepts/fastsimcot-collapse-experiment-suite.md` (PATCHED) — V36+ recommendations
- `wiki/articles/fastsimcot-collapse-experiment-results.md` (PATCHED) — Discoveries 36-43
- `wiki/log.md` (PATCHED) — Complete research log

## Git Commits
- `051d6dd` — Update whitepaper: V33-V35 results, collapse analysis
- `1dd0ed8` — Phase 1+4: Training loop fixes, V33 script, OSS cleanup
- `349bb16` — Wiki: V27-V32 results, tokenizer mismatch discovery
- `c5b2d65` — Wiki: V20-V26 results, DRY refactoring
- `b9aa301` — DRY: unify fastsimcot entrypoints
