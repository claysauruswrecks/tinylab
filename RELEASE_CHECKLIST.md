# FastSimCoT OSS Release Checklist

## Phase 1: Training Loop Fixes ✅
- [x] Patched `m2r/train/loop.py` with weighted 5-axis scoring
  - Train tok/s: 25%
  - Infer tok/s: 25%
  - Loss: 20%
  - L3 MB: 15%
  - Params: 15%
  - Loss floor: score × 0.1 if best val loss > 0.1
- [x] Added early stopping (train < 10k tok/s → abort)
- [x] Patched `m2r/train/main.py` to handle `EARLY_STOP_LOW_THROUGHPUT`
- [x] Added `--gru-sequence-loss` CLI flag
- [x] Added `--loss-floor` CLI flag
- [x] Verified model.loss() dispatches to `_gru_sequence_loss()` correctly

## Phase 2: V33 Training Script ✅
- [x] Created `scripts/train_fastsimcot_v33.py`
  - d_model=512, 6 layers, window=256
  - lr=1e-4, warmup=1000, total_tokens=50M
  - `--gru-sequence-loss` enabled
  - PUA-safe banned tokens (256-16383)
  - Early stopping + weighted 5-axis scoring
- [x] Smoke-tested model initialization
- [x] Verified GRU sequence loss works end-to-end

## Phase 3: OpenAI-Compatible API ✅
- [x] API server (`m2r/api_server.py`) verified working
  - HTTPServer + OpenAIHandler pattern
  - `/v1/chat/completions` endpoint
  - `/v1/models` endpoint
  - `/health` endpoint
  - Banned tokens + Unicode tokenizer
  - Autoregressive generation with temperature/max_tokens
- [x] Tested model loading from checkpoint (V32 d=512)
- [x] Tested health endpoint — returns OK
- [x] Tested chat completion — generates tokens (collapse issue)
- [x] README updated with correct API usage

## Phase 4: OSS Repo Cleanup ✅
- [x] Created `pyproject.toml` with setuptools, dependencies, dev extras
- [x] Cleaned `requirements.txt` (84 transitive → 14 direct deps)
- [x] Rewrote `README.md` with:
  - Architecture overview
  - Quick start guide
  - API usage examples
  - Experiment history
- [x] Updated `docs/whitepaper_fastsimcot.md`:
  - Section 10: Byte encoding + tokenizer mismatch (V27-V32)
  - Section 11: V33 sequence-level GRU training
  - Section 12: OpenAI-compatible API deployment
  - Section 13: Future work

## Phase 5: V33 Training Experiment ⏳
- [ ] Run V33 training on compute
- [ ] Verify GRU sequence loss reduces collapse
- [ ] Compare V33 vs V32 on 5-axis scoring
- [ ] Save best checkpoint

## Phase 6: Final Verification ⏳
- [ ] Load V33 checkpoint via API server
- [ ] Test chat completions with math/reasoning prompts
- [ ] Verify banned tokens work (no PUA bytes in output)
- [ ] Performance benchmark (tok/s on CPU)
- [ ] Write V33 results to wiki

## Known Issues
1. **Token collapse persists in V32** — The V32 model (d=512) still collapses to byte-value tokens during autoregressive generation. This is expected because it was trained with `_last_position_loss`, not `_gru_sequence_loss`. The V33 training experiment should fix this.
2. **API server uses custom HTTPServer** — Not FastAPI. This is fine for a single-model serving setup.
3. **No CUDA support in V33 script** — Training runs on CPU. GPU support can be added later.

## Files Modified/Created
- `scripts/train_fastsimcot_v33.py` (NEW)
- `m2r/train/loop.py` (PATCHED)
- `m2r/train/main.py` (PATCHED)
- `pyproject.toml` (NEW)
- `requirements.txt` (CLEANED)
- `README.md` (REWRITTEN)
- `docs/whitepaper_fastsimcot.md` (PATCHED)

## Git Commits
- `04041dc` — Fix API server usage in README and whitepaper
- `1dd0ed8` — Phase 1+4: Training loop fixes, V33 script, OSS cleanup
- `349bb16` — Wiki: V27-V32 results, tokenizer mismatch discovery
- `c5b2d65` — Wiki: V20-V26 results, DRY refactoring
- `b9aa301` — DRY: unify fastsimcot entrypoints
