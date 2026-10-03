# Test Suite Audit Report — Phase 0

**Date:** 2026-10-02
**Scope:** All 34 test files in `m2r/m2r/tests/`
**Overall Verdict:** ⚠️ WARN

---

## Summary

| Metric | Value |
|---|---|
| Total test files | 34 |
| Total test functions | 469 |
| Total lines of test code | ~8,500 |
| Files with proper pytest fixtures | 12 of 34 |
| Files with `if __name__ == '__main__'` blocks | 6 |
| Files with `sys.path.insert` hacks | 7 |
| Files with hardcoded user paths | 1 |
| Files importing from old `bench/` layout | 3 |
| Files with redundant/weak assertions | 2 |
| Files with no pytest imports | 11 |

---

## Per-File Breakdown

### 1. test_bpe_vulnerability.py (9 tests, 90 lines, 1 class)
- **Module:** `m2r.data.bpe_vulnerability`
- **Style:** Class-based, no pytest imports, no fixtures
- **Coverage:** Happy paths + empty corpus + determinism
- **Issues:** None critical. Tests are well-structured inline setup.

### 2. test_build_model_variants.py (4 tests, 41 lines, 1 class)
- **Module:** `m2r.train.build_model`
- **Style:** Class-based, no fixtures
- **Coverage:** Iterates all CLI model names, checks specific variants
- **Issues:** Minimal — only 4 tests for 20+ model variants. No error-case testing.

### 3. test_byte_tokenizer.py (9 tests, 69 lines, 1 class)
- **Module:** `m2r.data.byte_tokenizer`
- **Style:** Class-based, uses `pytest.raises`
- **Coverage:** Encode simple, batch, unicode multi-byte, empty string, deterministic, special_tokens ignored
- **Issues:** Good coverage. No fixture usage.

### 4. test_certification_bench.py (7 tests, 122 lines, 1 class)
- **Module:** `m2r.bench.runners.certification_bench`
- **Style:** Class-based, inline setup
- **Coverage:** load_corpus (file, missing, empty), run_benchmark, CSV output
- **Issues:** ⚠️ Imports from `m2r.bench.runners.certification_bench` (old bench/ layout). Tests are integration-heavy (actually trains models).

### 5. test_closed_vocab_export.py (5 tests, 86 lines, 1 class)
- **Module:** `m2r.data.closed_vocab`
- **Style:** Class-based, uses pytest
- **Coverage:** Import, build, encode, vocab_size, batch, save/load round-trip
- **Issues:** Good. Some imports repeated inside test methods (unnecessary).

### 6. test_coconut.py (6 tests, 79 lines, 3 classes)
- **Module:** `m2r.model.coconut_model`
- **Style:** Class-based, inline setup
- **Coverage:** Init (default/custom), forward shape, latent loop, CLI
- **Issues:** Modifies `sys.argv` in test (not isolated). No gradient flow test.

### 7. test_coconut_latent_variants.py (22 tests, 334 lines, 13 classes)
- **Module:** `m2r.model.lotus_model`, `m2r.model.codi_model`, `m2r.model.simcot_model`
- **Style:** ✅ Best-in-class. Proper pytest fixtures (config, small_batch, small_target, model fixtures)
- **Coverage:** Init, body shape, loss shape, gradient flow, interface compatibility, stored_params
- **Issues:** None. This is a model test.

### 8. test_composition_model.py (10 tests, 169 lines, 5 classes)
- **Module:** `m2r.model.composition_model`
- **Style:** Class-based, inline setup
- **Coverage:** Init, forward, loss, gradient flow, router, depth scaling, interface
- **Issues:** Good coverage. No fixture usage.

### 9. test_d_ff_override.py (6 tests, 122 lines, 0 classes)
- **Module:** `m2r.config.ModelConfig.d_ff_override`, `m2r.model.core.Model`
- **Style:** ✅ Flat test functions (no class wrapper)
- **Coverage:** Default, applied, param reduction, roundtrip, training
- **Issues:** ⚠️ Has `if __name__ == '__main__'` block (lines 103-121). Should be removed.

### 10. test_dataset_pipeline.py (21 tests, 241 lines, 4 classes)
- **Module:** `m2r.data.dataset`
- **Style:** Class-based, inline setup
- **Coverage:** Construction, iteration, batch creation, edge cases
- **Issues:** ⚠️ 13 `pytest.skip()` calls — many tests require local parquet file. Uses `Path.home()` which is acceptable (not hardcoded).

### 11. test_dataset_tokenizer_types.py (6 tests, 42 lines, 1 class)
- **Module:** `m2r.data.dataset`, `m2r.data.tokenizer`
- **Style:** Class-based, uses pytest
- **Coverage:** Import, instantiation, vocab property, create_dataset, invalid type
- **Issues:** Thin coverage. Only tests unicode path, not byte_only or amx_bpe integration.

### 12. test_deeploop.py (8 tests, 121 lines, 3 classes)
- **Module:** `m2r.model.loop_block` (DeepLoop scaling)
- **Style:** Class-based, inline setup
- **Coverage:** alpha/beta buffers, scaling values, forward finite, reinjection, sandwich integration
- **Issues:** Uses `sys.path.insert` hack (line 21). No fixture usage.

### 13. test_depth_sampler.py (44 tests, 710 lines, 9 classes)
- **Module:** `m2r.model.depth_sampler`, `m2r.model.loop_block`, `m2r.model.sandwich_model`
- **Style:** ✅ Good fixture usage (config, mask, x, sampler fixtures)
- **Coverage:** Sampler construction, sampling (uniform, lognormal, clamping), distribution shape, LoopBlock integration, EarlyExit, SandwichModel integration, config, iterative supervision
- **Issues:** ⚠️ **Flaky statistical assertions** — `assert 8 < mean_r < 40`, `assert 25 < mean_r < 41`, `assert near_max > 10`. These can fail on bad random draws. ⚠️ **Large iteration loops** (5000 samples in `test_pure_lognormal_no_floor`). ⚠️ Uses `sys.path.insert` hack.

### 14. test_elicitation.py (32 tests, 498 lines, 8 classes)
- **Module:** `m2r.elicitation.tracer`, `m2r.elicitation.filter`, `m2r.elicitation.retrain`
- **Style:** ✅ Good fixture usage (tiny_model, tiny_tokenizer fixtures)
- **Coverage:** Trace scoring, generation, filtering, IO, retrain, full loop, checkpoint, dataclass
- **Issues:** ⚠️ Uses `sys.path.insert` hack (line 26). ⚠️ Uses `random.seed()` for reproducibility (not pytest-randomly compatible).

### 15. test_eval_agnostic.py (4 tests, 44 lines, 1 class)
- **Module:** `m2r.data.tokenizer` (indirectly)
- **Style:** Class-based, no pytest imports
- **Coverage:** Byte decode, unicode decode, vocab clamp, byte roundtrip
- **Issues:** ⚠️ **WEAK TESTS** — `test_byte_decode_single_token` just asserts `chr(104) == "h"` (tests Python stdlib, not m2r code). No actual m2r functionality tested.

### 16. test_fprm.py (16 tests, 187 lines, 5 classes)
- **Module:** `m2r.model.fprm_model`
- **Style:** Class-based, inline setup
- **Coverage:** Init, forward (shape, finite, various seq lengths), convergence, loss, FixedPointState
- **Issues:** Good coverage. No fixture usage.

### 17. test_gradient_checkpointing.py (5 tests, 280 lines, 2 classes)
- **Module:** `m2r.model.core.Model`, `m2r.model.v1.core.V1Model`
- **Style:** Class-based, inline setup with helpers
- **Coverage:** V0 default checkpointing, checkpointed vs normal loss match, backward gradients, V1 checkpointing
- **Issues:** ⚠️ Has `if __name__ == '__main__'` block (lines 259-279).

### 18. test_grid_launch.py (19 tests, 164 lines, 4 classes)
- **Module:** `m2r.bench` (YAML config files)
- **Style:** Class-based, inline setup
- **Coverage:** Grid file parsing, disabled flag, data source defaults, seq len
- **Issues:** Tests YAML config files, not code. Low risk.

### 19. test_integration.py (6 tests, 166 lines, 1 class)
- **Module:** Full pipeline (dataset → model → training)
- **Style:** Class-based, uses `@pytest.fixture(autouse=True)` for skip-if-no-data
- **Coverage:** Dataset→model forward, training step, special tokens, greedy decode, multi-step training
- **Issues:** ⚠️ **HARDCODED USER PATH** — `PARQUET = Path("/Users/couchard/.hermes/cache/huggingface/hub/...")` (line 15-19). Should use `Path.home()` or env var like `test_dataset_pipeline.py`. ⚠️ 1 `pytest.skip()` call.

### 20. test_loop_block.py (27 tests, 285 lines, 7 classes)
- **Module:** `m2r.model.loop_block`
- **Style:** ✅ Good fixture usage (config, mask, x, loop_block fixtures)
- **Coverage:** Basic, depth (R=1..64), DeepLoop scaling, boundary operator, reinjection, gradient flow, vs single block
- **Issues:** ⚠️ Uses `sys.path.insert` hack (line 21). ⚠️ Uses `assert not torch.allclose()` (negated assertions are fragile).

### 21. test_looping_benchmark.py (11 tests, 128 lines, 4 classes)
- **Module:** `m2r.train.build_model`, `m2r.bench.launch`
- **Style:** Class-based, inline setup
- **Coverage:** CLI parsing, model building, param budgets, experiments YAML, launcher
- **Issues:** ⚠️ Imports from `m2r.bench.launch` (old bench/ layout). ⚠️ Tests YAML file content directly.

### 22. test_model_variants.py (34 tests, 293 lines, 6 classes)
- **Module:** `m2r.model.core.Model`, `m2r.model.composition_model`, `m2r.bench.runners.model_variants`
- **Style:** Class-based, inline setup
- **Coverage:** Construction, forward, variants, composition, dimension alignment, SWA window
- **Issues:** ⚠️ Imports from `m2r.bench.runners.model_variants` (old bench/ layout).

### 23. test_mor.py (6 tests, 90 lines, 3 classes)
- **Module:** `m2r.model.mor_router`, `m2r.model.loop_block`, CLI
- **Style:** Class-based, inline setup
- **Coverage:** Router assign, inactive token freezing, uniform routing, sandwich router, CLI flags
- **Issues:** Good for what it tests. Small file.

### 24. test_pua_decoding.py (11 tests, 240 lines, 3 classes)
- **Module:** PUA decoding logic (copied from train.py)
- **Style:** Class-based, no class fixtures, inline helpers
- **Coverage:** PUA decoding, truncate, snapshot output
- **Issues:** ⚠️ **Copies code from train.py** instead of testing it directly. This is a "golden master" test pattern — if train.py changes, tests won't catch it. ⚠️ Has `if __name__ == '__main__'` block (line 238). ⚠️ Uses `sys.path.insert` hack (line 13).

### 25. test_rlt_model.py (12 tests, 182 lines, 1 class)
- **Module:** `m2r.model.rlt_model`
- **Style:** Class-based, inline setup with module-level CFG
- **Coverage:** Init, encode, body, loss, sliding window cache, tied logits, stored params, autoregressive, gradient flow
- **Issues:** ⚠️ Uses `assert not torch.allclose()` (negated assertion).

### 26. test_rope_looping.py (7 tests, 209 lines, 2 classes)
- **Module:** `m2r.model.rope`
- **Style:** Class-based, inline setup
- **Coverage:** rope without/with window, position wrapping, model integration (V0 + V1)
- **Issues:** ⚠️ Has `if __name__ == '__main__'` block (line 184). ⚠️ Uses `assert not torch.allclose()` (negated assertion).

### 27. test_sandwich_model.py (34 tests, 414 lines, 9 classes)
- **Module:** `m2r.model.sandwich_model`
- **Style:** ✅ Good fixture usage (config, mask, x, sandwich_model fixtures)
- **Coverage:** Basic, parameter isolation, R loop scaling, gradient flow, aux collection, block interface, param count, config, doc isolation
- **Issues:** ⚠️ Uses `sys.path.insert` hack (line 22). ⚠️ Uses `assert not torch.allclose()` (negated assertion). Very large file.

### 28. test_seq_len_cap.py (9 tests, 192 lines, 3 classes)
- **Module:** `m2r.config.DataConfig`, training loop
- **Style:** Class-based, inline setup
- **Coverage:** Config defaults, set, roundtrip, from_dict, truncation logic, model integration
- **Issues:** ⚠️ Has `if __name__ == '__main__'` block (line 164). ⚠️ Tests simulate truncation logic in-code rather than testing actual training loop.

### 29. test_snapshot_decoding.py (8 tests, 262 lines, 2 classes)
- **Module:** `m2r.train.full_io_snapshot`
- **Style:** Class-based, uses `@pytest.fixture(autouse=True)`
- **Coverage:** Unicode snapshot, AMX BPE snapshot, null bytes, PUA markers, cache reuse
- **Issues:** Good. Uses arithmetic data source (no external data needed).

### 30. test_tokenizer.py (31 tests, 223 lines, 6 classes)
- **Module:** `m2r.data.tokenizer` (UnicodeTokenizer)
- **Style:** Class-based, uses pytest
- **Coverage:** Construction, encode, __call__, NFKC sanitization, vocab boundaries, unknown tokens
- **Issues:** Good coverage. No fixture usage.

### 31. test_training_loop.py (13 tests, 297 lines, 4 classes)
- **Module:** `m2r.train` (loss, snapshot, greedy decode)
- **Style:** Class-based, inline setup with helpers
- **Coverage:** Cross-entropy loss, gradient step, ignore_index, snapshot text, greedy decode, training loop
- **Issues:** Good coverage. No fixture usage.

### 32. test_training_methods.py (31 tests, 417 lines, 5 classes)
- **Module:** `m2r.training.trainers` (ScoreCenter, TPT, QuietStar, CriticFreeRL)
- **Style:** Class-based, uses `sys.path.insert`
- **Coverage:** ScoreCenter, TPTTrainer, QuietStarTrainer, CriticFreeRLTrainer, RLTModel compatibility
- **Issues:** ⚠️ Uses `sys.path.insert` hack (line 21).

### 33. test_unicode_tokenizer.py (7 tests, 63 lines, 1 class)
- **Module:** `m2r.data.tokenizer` (UnicodeTokenizer)
- **Style:** Class-based, no pytest imports
- **Coverage:** vocab_size, encode simple, encode batch, vocab clamp, special chars, deterministic, empty string
- **Issues:** ⚠️ **REDUNDANT** with `test_tokenizer.py` — tests the same `UnicodeTokenizer` class with nearly identical tests (vocab_size, encode, batch, clamp, deterministic, empty). Only difference: `test_tokenizer.py` has sanitization tests, `test_unicode_tokenizer.py` has emoji/UTF-8 tests.

### 34. test_v1_model.py (26 tests, 399 lines, 8 classes)
- **Module:** `m2r.model.v1.core.V1Model`, `m2r.model.v1.config.V1Config`, `m2r.model.v1.block.V1Block`
- **Style:** ✅ Good fixture usage, `@pytest.mark.parametrize` for seq_len and kind
- **Coverage:** Config validation, construction, forward pass, loss, doc isolation, training, components, edge cases
- **Issues:** Good coverage. Module-level `torch.manual_seed(42)`.

---

## Issues Found

### 🔴 Critical

1. **Hardcoded user path in `test_integration.py`** (line 15-19)
   - `PARQUET = Path("/Users/couchard/.hermes/cache/...")`
   - Will fail for any other user. Should use `Path.home()` or env var.

2. **`test_eval_agnostic.py` tests nothing from m2r** (line 14)
   - `test_byte_decode_single_token` asserts `chr(104) == "h"` — tests Python stdlib, not m2r code.
   - This file should be deleted or rewritten with real m2r assertions.

### 🟡 Medium

3. **6 files have `if __name__ == '__main__'` blocks** (should be test functions or removed):
   - `test_d_ff_override.py` (lines 103-121)
   - `test_gradient_checkpointing.py` (lines 259-279)
   - `test_pua_decoding.py` (line 238)
   - `test_rope_looping.py` (lines 184-208)
   - `test_seq_len_cap.py` (lines 164-191)
   - These blocks duplicate test function calls and suggest the author intended to run tests manually.

4. **7 files use `sys.path.insert` hacks** (fragile, breaks pytest discovery):
   - `test_depth_sampler.py` (line 21)
   - `test_elicitation.py` (line 26)
   - `test_loop_block.py` (line 21)
   - `test_pua_decoding.py` (line 13)
   - `test_sandwich_model.py` (line 22)
   - `test_training_methods.py` (line 21)
   - These suggest the project's `PYTHONPATH` is not set up correctly for test discovery.

5. **3 files import from old `bench/` layout**:
   - `test_certification_bench.py` → `m2r.bench.runners.certification_bench`
   - `test_looping_benchmark.py` → `m2r.bench.launch`
   - `test_model_variants.py` → `m2r.bench.runners.model_variants`
   - These will break when Phase 2.3 refactors the bench/ directory.

6. **`test_pua_decoding.py` copies code from train.py** instead of testing it directly
   - `_ids_to_text_unicode` and `_truncate_to_first_sample` are verbatim copies from train.py.
   - If train.py changes, these tests won't catch regressions.

7. **`test_unicode_tokenizer.py` is redundant with `test_tokenizer.py`**
   - Both test `UnicodeTokenizer` with nearly identical tests (vocab_size, encode, batch, clamp, deterministic, empty).
   - Consider merging.

### 🟢 Low

8. **12 of 34 files lack pytest fixtures** — most use inline setup, making tests harder to maintain.

9. **4 files use negated `assert not torch.allclose()`** — fragile assertions that fail on numerical noise:
   - `test_loop_block.py`, `test_rlt_model.py`, `test_rope_looping.py`, `test_sandwich_model.py`
   - Should use `assert torch.allclose(...)` with explicit tolerance, or test the positive case.

10. **`test_depth_sampler.py` has flaky statistical assertions**:
    - `assert 8 < mean_r < 40`, `assert 25 < mean_r < 41`, `assert near_max > 10`
    - These use probabilistic thresholds that can fail on bad random draws.

11. **`test_dataset_pipeline.py` has 13 `pytest.skip()` calls** — many tests are effectively disabled without data.

12. **No `conftest.py`** — shared fixtures and configuration are scattered across test files.

---

## Missing Coverage

### Modules with no test files at all:
- `m2r.model.adaptive_softmax`
- `m2r.model.best_block_model`
- `m2r.model.chain_pool_model`
- `m2r.model.iterative_supervision`
- `m2r.model.lin_attn` / `m2r.model.linear_attention`
- `m2r.model.mlp`
- `m2r.model.moe`
- `m2r.model.spec_router_model`
- `m2r.model.ultra_model`
- `m2r.model.v1.banded_swa`
- `m2r.model.v1.bottleneck_ffn`
- `m2r.model.v1.qk_norm`
- `m2r.model.v1.spectral_norm`
- `m2r.model.v1.vectorized_lin`
- `m2r.scripts.elicitation_playbook`
- `m2r.tokenizer`
- `m2r.train_verify`

### Partially tested modules:
- `m2r.bench.runners` — only `certification_bench` has tests; `grid`, `grid_bench`, `launch` are tested via YAML/config tests only
- `m2r.bench.suites` — no direct tests
- `m2r.data.reasoning` — no tests
- `m2r.data.data` / `m2r.data.local` — no direct tests
- `m2r.elicitation.filter` / `m2r.elicitation.retrain` — tested indirectly via `test_elicitation.py`
- `m2r.training.trainers` — tested via `test_training_methods.py` but only 5 of ~7 trainer classes

### Edge cases not tested:
- Model failure modes (NaN propagation, gradient explosion)
- Multi-GPU / distributed training scenarios
- Checkpoint save/load round-trips (beyond elicitation)
- Concurrent dataset iteration
- Memory leak detection for LoopBlock aux collection
- Long-sequence OOM behavior
