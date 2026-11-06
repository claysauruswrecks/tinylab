# Plan Review: Staged Training Pipeline with NVIDIA Nemotron Datasets

**Review date:** 2026-10-30  
**Reviewer:** Parent agent (direct source inspection, not subagent)  
**Plan:** `.hermes/plans/2026-10-30_1100-staged-training-datasets.md`

---

## Verdict: REVISE PLAN

The plan has the right high-level structure but contains critical errors in file paths, code assumptions, and dataset parsing that will cause failures.

---

## Errors Found

### 1. File paths are wrong (CRITICAL)

The plan references files that don't exist:
- `m2r/datasets/nemotron_pretrain.py` — no `m2r/datasets/` directory exists. The data module is at `tinylab/data/`.
- `m2r/datasets/__init__.py` — doesn't exist. The module is `tinylab/data/__init__.py`.
- `m2r/train.py` — doesn't exist. Training entry point is `tinylab/train/main.py`.
- `m2r/model.py` — doesn't exist. Model code is in `tinylab/model/core.py`.
- `m2r/tokenizer.py` — doesn't exist. Tokenizer code is in `tinylab/data/tokenizer.py`.
- `tinylab/data/vocab.bpe` — doesn't exist. BPE tokenizer is at `tinylab/data/tokenizer/amx-v1-16k-bpe.json`.
- `configs/pretrain_nemotron.yaml` — no `configs/` directory exists.

### 2. Dataset loading approach is wrong (CRITICAL)

The plan proposes creating new `Dataset` classes that **load all data into RAM** (`all_text_ids`, `self.all_rows`). This is incompatible with our streaming architecture. The existing `TokenizedDataset` class in `tinylab/data/dataset.py` uses streaming (HuggingFace `streaming=True`) and yields sequences one at a time. We should **use** this existing infrastructure, not replace it.

### 3. Dataset parsing/cleanup requirements not addressed (HIGH)

Inspection of actual dataset records reveals:

| Dataset | `_find_text_column()` returns | Problem |
|---------|-------------------------------|---------|
| Pretraining-Specialized-v1.1 | `"text"` | ✅ Works out of the box |
| SFT-Math-v4 | `"problem"` | ❌ Only gets the question (381 chars), NOT the full solution from `messages` |
| Math-Proofs-v2 | `"problem"` | ❌ Only gets the problem statement (107 chars), NOT the proof from `messages` |
| OpenCodeReasoning | `None` | ❌ **Crashes** — no matching column in its schema (`input`+`output`) |

The `TokenizedDataset._find_text_column()` method (line 252-291) returns `"problem"` if present, before checking `"text"`. For SFT datasets, the `problem` column is just the question — the reasoning trace lives in `messages` (assistant response) or `output`. We need to:
1. Add `"messages"` to the column discovery priority for SFT datasets
2. Add `"input"` to the fallback chain for OpenCodeReasoning-style datasets
3. Or build a preprocessing wrapper that concatenates `problem` + assistant response

### 4. OpenCodeReasoning has 2 configs, not 1 (MEDIUM)

The dataset has configs `split_0` and `split_1`, where the config IS the split. The plan doesn't account for this.

### 5. Training config uses YAML but the codebase doesn't (MEDIUM)

The plan references `configs/pretrain_nemotron.yaml` but the existing training code uses argparse (see `tinylab/train/main.py`). No YAML config system exists.

### 6. Pretrain dataset uses non-streaming load (MEDIUM)

Task 1.1 loads data with `split='train'` (non-streaming), which would materialize 33GB+ of data in RAM. The existing `TokenizedDataset` uses `streaming=True`.

### 7. SFT dataset uses `apply_chat_template` which may not exist (LOW)

The AMX BPE tokenizer wrapper in `tinylab/data/dataset.py` (line 212-248) does NOT have an `apply_chat_template` method. It only has `__call__(texts)` which expects plain strings.

---

## Required Revisions

1. **Use existing `TokenizedDataset` infrastructure** — create wrapper classes in `tinylab/data/nemotron_datasets.py` that instantiate `TokenizedDataset` with the right parameters, rather than building new Dataset classes.

2. **Fix `_find_text_column()`** — modify `tinylab/data/dataset.py` to handle SFT datasets:
   - For SFT datasets: prefer `"messages"` over `"problem"` and extract the full conversation
   - For OpenCodeReasoning: add `"input"` to the fallback chain, and concatenate `input` + `output`

3. **Fix file paths** — all paths must use `tinylab/data/`, `tinylab/train/main.py`, etc.

4. **Use argparse, not YAML** — follow the existing training entry point pattern.

5. **Use streaming** — all dataset loads must use `streaming=True`.

6. **Handle OpenCodeReasoning configs** — both `split_0` and `split_1`.

---

## Files That Need Modification

| File | Change |
|------|--------|
| `tinylab/data/dataset.py` | Extend `_find_text_column()` and `__iter__`/`_process_batch()` to handle `messages` and `input`+`output` columns |
| `tinylab/data/__init__.py` | Add factory functions for Nemotron datasets |
| `tinylab/data/nemotron_datasets.py` | NEW — wrapper classes for multi-config pretrain and SFT datasets |
| `scripts/train_nemotron_pretrain.py` | NEW — pretrain entry point (argparse-based) |
| `scripts/train_nemotron_sft.py` | NEW — SFT entry point (argparse-based) |
| `m2r/inference/api.py` | NEW — OAI-compatible API |
| `m2r/inference/server.py` | NEW — FastAPI server |

---

## Summary

The plan's structure (pretrain → SFT → inference → wiki/OSS) is correct. The specific implementation details need to match the actual codebase. The most critical fix is using the existing streaming `TokenizedDataset` infrastructure and fixing the column discovery for SFT datasets.

**Next step:** Revise the plan to match actual source code, then proceed to Phase 1 implementation.
