# SimCoT Nemotron Full Pipeline — Plan Review Notes

**Reviewed:** 2026-10-31
**Plan:** `2026-10-31_simcot-nemotron-full-pipeline.md`
**Reviewer:** Subagent code review
**Scope:** Cross-referenced plan against 7 source files + supporting modules

---

## 1. File Path Verification

| File | Exists | Notes |
|------|--------|-------|
| `tinylab/train/loop.py` | ✅ | 42,485 chars, 875 lines |
| `tinylab/train/main.py` | ✅ | 16,556 chars, 347 lines |
| `tinylab/data/dataset.py` | ✅ | 29,912 chars, 679 lines |
| `tinylab/train/config.py` | ✅ | 8,174 chars, 150 lines |
| `tinylab/train/cli.py` | ✅ | 15,594 chars, 423 lines |
| `m2r/api_server.py` | ✅ | 14,761 chars, 366 lines |
| `tinylab/model/simcot_model.py` | ✅ | Referenced indirectly, 277 lines |
| `tinylab/bench/runners/launch.py` | ✅ | Referenced by runner command |
| `tinylab/bench/runners/experiment_def.py` | ✅ | ExperimentDef struct |
| `tinylab/data/nemotron_datasets.py` | ✅ | Already exists in codebase |
| `tinylab/data/special_tokens.py` | ✅ | PUA registry (62 lines) |

**Verdict:** All referenced file paths exist.

---

## 2. Line Number Accuracy

### SimCoT Model (`tinylab/model/simcot_model.py`)
- **Line 205:** `F.cross_entropy(logits, t)` — ✅ Confirmed. This is the exact loss function used.
- **Line 211:** `loss = full_loss` — ✅ Confirmed alias.
- **Line 76:** `self.readout = nn.Linear(readout_in, c.d_model, bias=False)` — ✅ Confirmed. Readout projects to `d_model`, NOT to vocab_size.
- **Line 56:** `self._emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * ...)` — ✅ Confirmed.

### Tied Readout (`tinylab/model/core.py`)
- **Line 256:** `def tied_logits(self, hidden, chunk=512)` — ✅ Confirmed.
- **Line 265:** `z = hidden[i : i + chunk] @ self.emb.t()` — ✅ Confirmed. This is the core issue: the output is `hidden @ emb.T` producing `[B, vocab_size]` logits, not binary targets.

### Training Loop (`tinylab/train/loop.py`)
- Loss calls `model.loss(idx, tgt, mask, loss_mask)` — ✅ Confirmed at lines 644-693.
- Reasoning mode adds REINFORCE bonus to cross-entropy loss — ✅ Confirmed.

### CLI (`tinylab/train/cli.py`)
- **Line 55:** `choices=["amx_bpe", "bpe", "unicode"]` — ✅ Confirmed tokenizer choices.
- **Line 62:** `choices=["huggingface", "mathcamps", "local", "arithmetic"]` — ✅ Confirmed data source choices.
- **NO `--loss` flag exists** — ❌ Critical gap. Plan proposes BCE loss but no CLI flag supports it.

### Config (`tinylab/train/config.py`)
- No `loss_type` field in `ModelKwargs` or `assemble_model_kwargs()` — ❌ Gap.

### ExperimentDef (`tinylab/bench/runners/experiment_def.py`)
- **No `loss_type` or `loss` field** — ❌ Gap. YAML experiments cannot specify loss type.

### Catalog (`m2r/catalog.py`)
- **Line 44:** `Family("simcot", "unicode")` — ✅ Confirmed. SimCoT requires `unicode` tokenizer.
- **Line 97:** `FAMILY_AXES["simcot"] = ("n_layers", "window")` — ✅ Confirmed sweep axes.

---

## 3. BCE Loss Feasibility — **CRITICAL BLOCKER**

### Current Architecture
The SimCoT model uses a **tied embedding readout**:
```python
# simcot_model.py line 205
return F.cross_entropy(logits, t)  # t = tgt[:, -1] (token indices)
```

The `tied_logits()` method computes:
```python
# core.py line 265
z = hidden @ self.emb.t()  # [B, d_model] @ [vocab_size, d_model].T = [B, vocab_size]
```

This produces **logits over the full vocabulary**, not binary targets.

### Why BCE Is Not Feasible Without Major Changes

1. **Output layer mismatch:** BCE requires binary target vectors of shape `[B, vocab_size]` with one-hot or soft labels. The current architecture produces scalar token indices `t` and uses `F.cross_entropy(logits, t)`.

2. **Tied embeddings are incompatible with BCE:** The tied readout `h @ emb.T` is a linear projection designed for categorical classification over vocabulary. BCE would require either:
   - A completely separate linear head projecting `h` to `[B, vocab_size]` with sigmoid activation, OR
   - Replacing the tied readout entirely with a binary classification head

3. **Target generation strategy missing:** BCE training for language modeling requires a strategy for generating binary targets per position. Cross-entropy uses ground-truth token indices. BCE would need a different target format (e.g., one-hot per position, or token-wise binary indicators).

4. **No CLI support:** `cli.py` has no `--loss` flag. `ExperimentDef` has no `loss_type` field. `assemble_model_kwargs()` does not handle loss type.

5. **No existing BCE implementation:** The codebase has `CrossEntropyLoss` in 4 locations and `BCELoss` in 0 locations.

**Recommendation:** If BCE is required, the plan needs a dedicated Phase 0 to:
- Add a `--loss` CLI flag
- Add `loss_type` to `ExperimentDef`
- Implement a BCE-compatible loss method on SimCoTModel
- Add a binary target generation pipeline in the dataset

---

## 4. Nemotron Dataset Loading — **BLOCKER FOR SFT DATASETS**

### Pretrain Dataset (`nvidia/Nemotron-Pretraining-Specialized-v1.1`)
- Columns: `text`, `license`, `metadata`, `uuid`
- `_find_text_column()` (dataset.py line 252-291) checks: `problem` → `instruction` → `text` → `content` → `message` → `dialogue` → `summary`
- Will find `text` column ✅
- **Verdict:** Will load correctly.

### SFT Math Dataset (`nvidia/Nemotron-SFT-Math-v4`)
- Columns: `messages` (full conversation with reasoning)
- `_find_text_column()` does NOT check for `messages` — it only checks `message` (singular).
- Will raise `ValueError: Cannot find text column` ❌
- **Verdict:** **Will NOT load.** Needs `messages` added to `_find_text_column()` priority list.

### OpenCodeReasoning (`nvidia/OpenCodeReasoning`)
- Columns: `input`, `output` (per plan)
- `_find_text_column()` does NOT check for `input` or `output`.
- Will raise `ValueError: Cannot find text column` ❌
- **Verdict:** **Will NOT load.** Needs `input` added to `_find_text_column()` priority list.

### Existing `nemotron_datasets.py`
- File exists at `tinylab/data/nemotron_datasets.py` (172 lines)
- Wraps `TokenizedDataset` for each config
- **Pretrain class** uses `dataset_name="nvidia/Nemotron-Pretraining-Specialized-v1.1"` with 4 configs ✅
- **SFT class** references `nvidia/Nemotron-SFT-Math-v4` and `nvidia/OpenCodeReasoning` ✅
- However, the underlying `TokenizedDataset._find_text_column()` will fail for SFT datasets as noted above.

---

## 5. Tokenizer / PUA Special Tokens — **PARTIALLY FEASIBLE**

### Unicode Tokenizer
- `simcot` family uses `unicode` tokenizer per catalog ✅
- Default vocab_size=16384 matches plan ✅
- The `UnicodeTokenizer` handles arbitrary byte inputs ✅

### PUA Special Tokens
- `special_tokens.py` defines 18 PUA code points (U+F0000–U+F000E) ✅
- These are 4-byte UTF-8 sequences, handled naturally by byte-level tokenizer ✅
- Used for turn boundaries, reasoning blocks, tool calls, answer blocks ✅
- **However:** The `ByteTokenizer` (in `byte_tokenizer.py`) ignores `special_tokens` parameter and sets it to empty list internally (line 33-35). If plan uses `byte_only` tokenizer, PUA tokens won't be registered.

### `tokenizer_type` Choice
- Plan mentions `unicode` tokenizer (vocab=16384) — this is correct for simcot ✅
- CLI choices at line 55: `["amx_bpe", "bpe", "unicode"]` — `unicode` is supported ✅
- But `byte_only` and `closed_vocab` are also supported in dataset.py but NOT in CLI choices — minor inconsistency.

---

## 6. Task Overlap / Merge Conflicts

No two tasks in the plan modify the same file. The plan touches:
- `simcot_model.py` — loss function changes
- `dataset.py` — Nemotron dataset handling
- `cli.py` — new CLI flags
- `config.py` — new config fields
- `experiment_def.py` — new fields
- `nemotron_datasets.py` — already exists, plan extends it
- `launch.py` — runner command

**Verdict:** No merge conflicts expected ✅

---

## 7. Verification Commands — **PARTIALLY WORKS**

### Commands that would work:
- `python -c "from tinylab.catalog import trainable_names; print('simcot' in trainable_names())"` ✅
- `python -c "from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA; print(len(SPECIAL_TOKEN_PUA))"` ✅ (returns 18)
- `python -c "from tinylab.data.nemotron_datasets import PRETRAIN_CONFIGS; print(PRETRAIN_CONFIGS)"` ✅

### Commands that would fail:
- `python -m m2r.train --model simcot --loss bce` ❌ (no `--loss` flag)
- `python -m m2r.bench.runners.launch --config experiments_simcot_nemotron_pretrain.yaml` ⚠️ (YAML file not yet created, but runner infrastructure exists)

### Environment check:
- Apple M4 Max: CPU-only training confirmed ✅ (main.py line 63: `device = torch.device("cpu")`)
- bf16 dtype: Available on Apple Silicon with PyTorch ✅
- Memory: 6-layer SimCoT with d_model=256 should fit in M4 Max memory ✅

---

## 8. Code Snippet Parsing

All code snippets in the plan reference real methods:
- `SimCoTModel.full_loss()` — exists at line 192-208 ✅
- `SimCoTModel.body()` — exists at line 172-190 ✅
- `SimCoTModel.encode()` — exists at line 86-100 ✅
- `SimCoTModel.generate_latents()` — exists at line 102-157 ✅
- `tied_logits()` — exists at core.py line 256-267 ✅
- `TokenizedDataset.__iter__()` — exists at dataset.py line 360-388 ✅
- `NemotronPretrainDataset` — exists at nemotron_datasets.py line 39-99 ✅
- `NemotronSFTDataset` — exists at nemotron_datasets.py line 110-172 ✅

---

## 9. Other Issues

### A. `--tokenizer-type` CLI Choice Mismatch
- CLI (cli.py line 55): `choices=["amx_bpe", "bpe", "unicode"]`
- Dataset.py (line 160-182) also supports: `byte_only`, `closed_vocab`
- If plan needs `byte_only` tokenizer, CLI will reject it. Need to add `byte_only` to CLI choices.

### B. `num_epochs` Support
- `train/cli.py` line 29-33: `--num-epochs` flag exists ✅
- `main.py` line 88-95: Handles `num_epochs` to compute `total_tokens` ✅
- `ExperimentDef` line 109: Has `num_epochs` field ✅
- **Verdict:** Multi-epoch training is already supported ✅

### C. Data Source Choice Mismatch
- CLI (cli.py line 62): `choices=["huggingface", "mathcamps", "local", "arithmetic"]`
- Plan uses `data_source="huggingface"` which is valid ✅

### D. No `reasoning_mode` Loss Integration for BCE
- The plan proposes BCE loss but reasoning mode (Quiet-STaR-Lite) uses REINFORCE on top of cross-entropy loss (loop.py lines 644-710).
- If switching to BCE, the REINFORCE bonus calculation needs to be re-examined since it currently uses `answer_loss` from cross-entropy.

---

## 10. Summary of Issues by Severity

### 🔴 BLOCKER (Cannot proceed without fix)
1. **BCE loss not feasible** with current tied-embedding architecture. Requires major model changes.
2. **SFT dataset column names not supported** — `messages` and `input` columns will fail `_find_text_column()`.

### 🟡 MAJOR (Needs planning before implementation)
3. **No `--loss` CLI flag** — needs to be added to cli.py and propagated through config.
4. **No `loss_type` in ExperimentDef** — YAML experiments cannot specify loss type.
5. **`byte_only` tokenizer not in CLI choices** — if plan requires it, CLI will reject.

### 🟢 MINOR (Can be addressed during implementation)
6. PUA tokens work with `unicode` tokenizer but not with `byte_only` (if that's chosen).
7. REINFORCE bonus calculation needs review if switching from CE to BCE.

---

## Verdict

### **REVISE PLAN**

The plan has two critical blockers that prevent execution:

1. **BCE Loss Architecture Mismatch:** The SimCoT model uses tied embedding readout with cross-entropy loss over token indices. BCE requires a fundamentally different output layer and target generation strategy. This is not a simple config change — it requires architectural modifications to the model class and potentially the entire training pipeline.

2. **SFT Dataset Column Names:** The `TokenizedDataset._find_text_column()` method does not recognize `messages` (Nemotron-SFT-Math-v4) or `input` (OpenCodeReasoning) columns. These need to be added to the column detection priority list.

**Recommendation:** Revise the plan to:
- Phase 0: Add BCE-compatible loss path to SimCoTModel (or reconsider BCE necessity — cross-entropy is the standard for language modeling and works well with the current architecture)
- Phase 1: Fix `_find_text_column()` to handle `messages` and `input` columns
- Phase 2: Add `--loss` CLI flag and `loss_type` to ExperimentDef
- Phase 3: Implement the remaining training pipeline tasks as originally planned
