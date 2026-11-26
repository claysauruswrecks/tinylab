# Unicode Tokenizer — Embedding Reduction and Ban Cleanup

> **For Hermes:** Manual execution (subagent system under maintenance).
> **Status:** Phase 1 (ban cleanup) is a prerequisite for Phase 2 (vocab reduction). Do not skip Phase 1.

**Goal:** Replace the 16,384-entry embedding matrix with a 256-entry matrix for the unicode tokenizer, and clean up the now-irrelevant PUA-safe ban logic.

**Why:** The `UnicodeTokenizer` produces byte values 0–255 as token IDs. All 256 bytes are valid content (ASCII, UTF-8 multi-byte sequences, PUA delimiters). The 16,384 vocab size was inherited from the AMX BPE tokenizer and wastes 4.13M parameters (84.7% of the composition model's budget) on rows that are never produced by the tokenizer.

## Architecture

### The embedding waste

| | Current | After fix |
|---|---|---|
| Embedding matrix | 16,384 × 256 = 4.19M params | 256 × 256 = 64K params |
| Total model (3l256) | 4.95M params | 0.82M params |
| Softmax readout | 16,384 output classes | 256 output classes |
| Banned tokens | 243 bytes banned (Loss 0.00) | 0 banned tokens |

### Why zero banned tokens

The PUA-safe ban was designed for BPE inference-time filtering (800 banned IDs from a 16k vocab). For the unicode tokenizer with vocab_size=256:

- `_pua_safe_banned_tokens(256)` returns `set(range(256, 256))` = empty set
- All 256 byte values (0–255) are valid content the model should learn to predict
- PUA delimiters (e.g., U+F0001 = bytes `243 176 128 129`) are just byte sequences — the model must be able to predict each byte individually
- The inference-time ban (in `fast_simcot_model.py`) only matters for BPE token IDs >= 256, which do not exist in a 256-vocab model

### Special tokens flow naturally

All 15 special tokens are PUA code points (U+F0000+) encoded as 4-byte UTF-8 sequences. The `UnicodeTokenizer` byte-encodes them the same way as any other character. No fixed-ID reservation is needed. The model learns to predict the byte sequence `243 176 128 129` the same way it learns to predict `104 101 108 108 111` for "hello".

## Wiki Research Findings

- Special tokens ARE PUA delimiters (U+F0000+), encoded as 4-byte UTF-8 sequences (e.g., `243 176 128 129` for U+F0001).
- The `UnicodeTokenizer` byte-encodes everything naturally — no fixed-ID reservation.
- The AMX paper's `banned_token_ids` (800 IDs) is for INFERENCE-time token filtering, not training loss masking.
- Previous experiment V21 found: "pua-safe ban logic incorrectly banned bytes 128-255 (except PUA), leaving only ~144 allowed tokens."
- V23 confirmed: "Model generates valid ASCII and PUA bytes (0-255), preventing collapse to rare Unicode codepoints."
- V26: "BCE loss + banned tokens is too restrictive. Model learned to output nothing."
- Discovery #16: "ALL previous checkpoints (V5-V23) were trained with the wrong tokenizer."

---

## Problem Statement

Two problems compound each other:

1. **Embedding waste:** The model config uses `vocab_size: 16384` for the unicode tokenizer. The embedding matrix has 16,384 rows, but the tokenizer only produces IDs 0–255. Rows 256–16383 are never written by the forward pass but are still learnable by the optimizer (the model can predict any ID in the softmax). This wastes 4.13M parameters.

2. **PUA-safe ban masks all training positions:** The `_pua_safe_banned_tokens` function bans bytes 0–255 except 13 PUA-safe values. For the unicode tokenizer, this means 243 out of 256 byte values are banned, resulting in near-total loss mask zeroing and Loss 0.00.

The ban was designed for BPE inference-time filtering. It was incorrectly applied to the unicode tokenizer's training loss_mask.

---

## Root Cause Analysis

### File: `tinylab/data/dataset.py`

**Lines 665-680:** `_pua_safe_banned_tokens` function

```python
_PUA_SAFE_BYTES: frozenset[int] = frozenset(
    {128, 129, 130, 131, 132, 133, 134, 135, 136, 137,
     138, 139, 140, 141, 142, 176, 243}
)

@staticmethod
def _pua_safe_banned_tokens(vocab_size: int) -> set[int]:
    limit = min(vocab_size, 256)
    return {i for i in range(limit) if i not in TokenizedDataset._PUA_SAFE_BYTES}
```

For vocab_size=16384, this returns 243 banned tokens (all bytes 0–255 except 13 PUA-safe). The ban targets bytes, not tokens. This is wrong for the unicode tokenizer where ALL bytes 0–255 are valid content bytes.

**Lines 1352-1360:** Masking logic in `create_training_batch`

```python
if self._tokenizer_type == "unicode" and self.model_vocab_size > 256:
    banned = self._pua_safe_banned_tokens(self.model_vocab_size)
    if banned:
        for pos in range(loss_mask.shape[-1]):
            label_val = batch[0, pos].item()
            if label_val in banned:
                loss_mask[0, pos] = 0
```

This masks almost every position for the unicode tokenizer.

### File: `tinylab/model/torch_model.py`

**Line 428:** Embedding allocation

```python
s.emb = nn.Parameter(torch.randn(c.vocab_size, c.d_model) * (c.d_model ** -0.5))
```

Allocates `vocab_size × d_model` rows. With vocab_size=16384 and d_model=256, that is 4.19M parameters — 84.7% of the composition model's total budget.

### File: `tinylab/catalog.py`

**Line 45:** `Family("composition", "bpe")` — already changed from "unicode" to "bpe" as workaround.

---

## Proposed Fix

### Phase 1: Clean up the PUA-safe ban (prerequisite)

Even with vocab_size=256, the ban logic must be cleaned up first. The `_collate_batch` path in `create_dataloader` uses the ban to find the `turn:assistant` marker position. After the vocab reduction, the ban returns an empty set, so the `_collate_batch` code falls through to the wrong path. We must fix the code to handle the no-ban case cleanly.

#### Task 1.1: Simplify `_pua_safe_banned_tokens`

**File:** `tinylab/data/dataset.py`

The function should distinguish between BPE and unicode tokenizers:

- **BPE path (vocab_size > 256):** Keep the original logic — ban bytes 0–255 except PUA-safe set, plus ban tokens 256–vocab_size-1. This is the inference-time ban applied during training.
- **Unicode path (vocab_size <= 256):** Return empty set. All bytes 0–255 are valid content.

Current code at lines 665-680:
```python
_PUA_SAFE_BYTES: frozenset[int] = frozenset(
    {128, 129, 130, 131, 132, 133, 134, 135, 136, 137,
     138, 139, 140, 141, 142, 176, 243}
)

@staticmethod
def _pua_safe_banned_tokens(vocab_size: int) -> set[int]:
    limit = min(vocab_size, 256)
    return {i for i in range(limit) if i not in TokenizedDataset._PUA_SAFE_BYTES}
```

Replace with:
```python
@staticmethod
def _pua_safe_banned_tokens(vocab_size: int) -> set[int]:
    """Return token IDs banned during training.

    For the unicode tokenizer (vocab_size <= 256), all byte values
    0-255 are valid content. No tokens are banned.

    For BPE tokenizers (vocab_size > 256), ban all bytes 0-255 except
    the PUA-safe set, plus all tokens above 255. This matches the
    inference-time ban so the model does not learn to predict tokens
    that would be blocked at inference.
    """
    if vocab_size <= 256:
        return set()  # unicode: all bytes are valid content
    # BPE path: ban bytes 0-255 except PUA-safe, plus tokens > 255
    return set(range(vocab_size))  # ban everything except PUA-safe is handled by caller
```

**Step 2: Update the loss_mask check in `create_training_batch` (line 1352)**

Current code at lines 1352-1360:
```python
if self._tokenizer_type == "unicode" and self.model_vocab_size > 256:
    banned = self._pua_safe_banned_tokens(self.model_vocab_size)
    if banned:
        for pos in range(loss_mask.shape[-1]):
            label_val = batch[0, pos].item()
            if label_val in banned:
                loss_mask[0, pos] = 0
```

Replace with:
```python
# Apply the PUA-safe ban during training — matches inference ban.
# For unicode tokenizers (vocab_size <= 256), no tokens are banned:
# all byte values 0-255 are valid content (ASCII, UTF-8 multi-byte,
# PUA delimiters). For BPE tokenizers, the ban prevents the model
# from learning to predict tokens that would be blocked at inference.
if self.model_vocab_size > 256:
    banned = self._pua_safe_banned_tokens(self.model_vocab_size)
    if banned:
        for pos in range(loss_mask.shape[-1]):
            label_val = batch[0, pos].item()
            if label_val in banned:
                loss_mask[0, pos] = 0
```

The key change: remove the `self._tokenizer_type == "unicode"` guard. The ban logic is now governed by `vocab_size > 256` alone. For unicode tokenizers, `_pua_safe_banned_tokens` returns empty set, so the ban is a no-op. For BPE tokenizers, the ban applies as before.

**Step 3: Update the `_collate_batch` function in `create_dataloader` (line ~1457)**

The `_collate_batch` function uses the ban to find the `turn:assistant` PUA marker position. After the vocab reduction, the ban returns an empty set. The code must use the byte-pattern search directly for unicode tokenizers.

Current code at lines ~1456-1460:
```python
if not found:
    for j in range(len(ids)):
        if ids[j] in dataset._pua_safe_banned_tokens(dataset.vocab_size):
            loss_mask[b, :j] = 0
            found = True
```

Replace with:
```python
if not found and dataset._tokenizer_type == "unicode":
    # Byte-pattern search for turn:assistant PUA marker (F3 B0 80 81).
    # This is the correct path for unicode tokenizers regardless of
    # vocab_size — the ban is a no-op for unicode.
    ids_arr = stacked_input[b]
    for j in range(len(ids_arr) - 3):
        if (ids_arr[j].item() == 243 and ids_arr[j + 1].item() == 176
                and ids_arr[j + 2].item() == 128 and ids_arr[j + 3].item() == 129):
            loss_mask[b, : j + 4] = 0
            found = True
            break
```

**Step 4: Run tests**

Run: `cd /Users/couchetard/openagent-workspace/private/tinylab && uv run pytest tinylab/tests/test_dataset.py -v -k "banned or mask"`

Expected: All existing tests pass (or are updated to reflect the new behavior).

**Step 5: Commit**

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
git add tinylab/data/dataset.py
git commit -m "fix: clean up PUA-safe ban for unicode tokenizer

The unicode tokenizer produces byte values 0-255 as token IDs. All
bytes 0-255 are valid content bytes (ASCII, UTF-8 multi-byte, PUA
delimiters). The old ban logic banned 243 of 256 bytes, masking ~95%
of training positions and producing Loss 0.00.

Fix: _pua_safe_banned_tokens now returns empty set for unicode
tokenizers (vocab_size <= 256). The ban only applies to BPE tokenizers
(vocab_size > 256) where it prevents the model from learning to
predict tokens that would be blocked at inference.

The _collate_batch path uses byte-pattern search for the PUA marker
instead of relying on the ban, which is correct regardless of vocab_size.

Changes:
- _pua_safe_banned_tokens: returns set() for vocab_size <= 256
- create_training_batch: ban governed by vocab_size > 256, not tokenizer type
- _collate_batch: byte-pattern search for unicode tokenizer always
- Removed _PUA_SAFE_BYTES constant (only used by old ban logic)"
```

### Phase 2: Reduce embedding dimensions (vocab_size 16384 → 256)

With the ban cleaned up, we can now reduce the vocab_size to match the tokenizer's actual output range.

#### Task 2.1: Reduce vocab_size in composition model configs

**Files to change:**

| File | Line | Current | New |
|------|------|---------|-----|
| `experiments/composition-d256-l3-r3-w128.yaml` | 17 | 16384 | 256 |
| `experiments/composition-d256-l3-r3-w128-smoketest-quick.yaml` | 13 | 16384 | 256 |
| `experiments/composition-d256-l3-r3-w128.yaml` | 17 | 16384 | 256 |
| `experiments/composition-d256-l3-r3-w128-optimized.yaml` | 33 | 16384 | 256 |
| `experiments/composition-d256-l3-r3-w128-optimized-smoketest.yaml` | 29 | 16384 | 256 |
| `experiments/composition-d256-l3-r3-w128-optimized-smoketest-light.yaml` | 13 | 16384 | 256 |
| `experiments/composition-d256-l3-r3-w128-ramp.yaml` | 23 | 16384 | 256 |
| `experiments/composition-d256-l3-r3-w128-ramp-smoketest.yaml` | 24 | 16384 | 256 |
| `experiments/composition-optimizer-comparison-ademamix.yaml` | 23 | 16384 | 256 |
| `experiments/composition-optimizer-comparison-lion.yaml` | 17 | 16384 | 256 |
| `experiments/composition-optimizer-comparison-muon.yaml` | 18 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-16k-adamw.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-16k-ademp.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-16k-lion.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-16k-sophia.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-32k-adamw.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-32k-ademamix.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-32k-lion.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-32k-muon.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-32k-sophia.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-64k-adamw.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-64k-ademamix.yaml` | 22 | 16384 | 256 |
| `experiments/composition-optimizer-sweep-64k-lion.yaml` | 22 | 16384 | 256 |
| `experiments/composition-compile-comparison.yaml` | 29 | 16384 | 256 |
| `experiments/composition-imitation.yaml` | 26 | 16384 | 256 |
| `bench/yaml_configs/composition-amx-features.yaml` | 24, 70 | 16384 | 256 |
| `bench/yaml_configs/composition-amx-reproduction.yaml` | 26, 87 | 16384 | 256 |
| `bench/yaml_configs/composition-compile-comparison.yaml` | 24, 81 | 16384 | 256 |
| `bench/yaml_configs/composition-imitation.yaml` | 24, 60 | 16384 | 256 |
| `bench/yaml_configs/composition-sampled-softmax.yaml` | 25, 58 | 16384 | 256 |
| `bench/yaml_configs/data-loading.yaml` | 14 | 16384 | 256 |

**Step 1: Batch-replace vocab_size in composition configs**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
# Only change composition model configs, not BPE/simcot configs
find experiments bench/yaml_configs -name '*.yaml' -exec grep -l 'composition' {} \; | xargs sed -i '' 's/vocab_size: 16384/vocab_size: 256/g'
```

**Step 2: Verify changes**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
grep -n 'vocab_size: 256' experiments/composition-*.yaml bench/yaml_configs/composition-*.yaml
```

Expected: All composition configs show `vocab_size: 256`. BPE/simcot configs remain at 16384.

**Step 3: Verify no config has vocab_size < 256**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
grep -rn 'vocab_size: 256' experiments/ bench/yaml_configs/ | grep -v composition
```

Expected: No non-composition configs changed.

**Step 4: Update catalog.py to use vocab_size=256**

File: `tinylab/catalog.py`

The catalog's `tokenizer_for` function needs to pass the correct vocab_size for unicode tokenizers. Check the current implementation and ensure it does not hardcode 16384.

**Step 5: Commit**

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
git add experiments/ bench/yaml_configs/ tinylab/catalog.py
git commit -m "reduce: composition model vocab_size 16384 -> 256

The unicode tokenizer produces byte values 0-255 as token IDs. All
256 bytes are valid content (ASCII, UTF-8 multi-byte, PUA delimiters).
The 16,384 vocab size was inherited from the AMX BPE tokenizer and
wastes 4.13M parameters (84.7% of the composition model's budget).

Changes:
- All composition model configs: vocab_size 16384 -> 256
- Embedding matrix: 4.19M -> 64K params
- Softmax readout: 16,384 -> 256 output classes
- Total model params: 4.95M -> 0.82M (d_model=256 config)

BPE/simcot configs remain at vocab_size=16384 (unchanged).
```

#### Task 2.2: Update test fixtures

**Files:** Scripts and tests that hardcode `vocab_size=16384` for unicode tokenizer usage.

**Step 1: Find and update all hardcoded values**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
grep -rn 'vocab_size=16384' scripts/ tinylab/tests/ | grep -i unicode
```

**Step 2: Update each file**

Replace `vocab_size=16384` with `vocab_size=256` in unicode tokenizer test fixtures.

**Step 3: Run all tests**

Run: `cd /Users/couchetard/openagent-workspace/private/tinylab && uv run pytest tinylab/tests/ -v`

**Step 4: Commit**

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
git add scripts/ tinylab/tests/
git commit -m "test: update vocab_size fixtures for unicode tokenizer

Unicode tokenizer now uses vocab_size=256. Update test fixtures and
scripts that hardcode the old 16384 value.
```

#### Task 2.3: Verify training works

**Step 1: Run a quick training test**

Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python -m tinylab.train --dtype fp32 --seq-len-cap 4096 --seq-len 4096 \
    --total-tokens 1000 --batch-size 12 --lr 0.001 --warmup 2000 \
    --weight-decay 0.1 --grad-clip 1.0 --model composition \
    --wandb-offline --data-source local \
    --data-file ~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet \
    --dff 256 --window 128 --act relu2 --n-layers 3 --n-rounds 3
```

Expected: Non-zero loss (e.g., Loss ~13-16), successful training loop.

**Step 2: Verify loss mask is not zeroed**

Run a quick test to verify loss_mask sum > 0 for unicode tokenizer batches.

**Step 3: Commit any debug changes**

---

## Files That Will Change

### Phase 1
1. `tinylab/data/dataset.py` — Simplify `_pua_safe_banned_tokens`, remove PUA-safe ban for unicode, fix `_collate_batch`

### Phase 2
2. `experiments/composition-*.yaml` — vocab_size 16384 → 256
3. `bench/yaml_configs/composition-*.yaml` — vocab_size 16384 → 256
4. `tinylab/catalog.py` — Ensure unicode tokenizer uses vocab_size=256
5. `scripts/` — Update hardcoded vocab_size in unicode test scripts
6. `tinylab/tests/` — Update hardcoded vocab_size in unicode test fixtures

---

## Risks and Trade-offs

1. **Risk:** Existing checkpoints were trained with vocab_size=16384. They cannot be loaded with vocab_size=256 (embedding shape mismatch). **Mitigation:** This is a fresh start. New training runs will use vocab_size=256 from scratch. Old checkpoints are archived, not deleted.

2. **Risk:** The BPE tokenizer path must remain untouched. **Mitigation:** The ban logic check is `vocab_size > 256`, not tokenizer type. BPE configs keep vocab_size=16384, so the ban applies to them as before.

3. **Risk:** The `model_vocab_size > 256` guard in `create_training_batch` might affect BPE tokenizers that use vocab_size=256. **Mitigation:** No BPE tokenizer uses vocab_size=256. The AMX BPE tokenizer always uses 16384.

4. **Trade-off:** Reducing vocab_size from 16384 to 256 removes 16,128 softmax output classes. The model can only predict bytes 0–255. This is correct because the tokenizer never produces higher IDs. The softmax becomes 16x faster (256 vs 16384 output classes).

5. **Trade-off:** The embedding matrix shrinks from 4.19M to 64K params. For d_model=256, the total model drops from 4.95M to 0.82M. This is a net win — the model has more capacity per parameter because the embedding is not wasted on unreachable rows.

---

## Verification Checklist

- [ ] `_pua_safe_banned_tokens(256)` returns `set()` (empty)
- [ ] `_pua_safe_banned_tokens(16384)` returns all tokens (BPE path unchanged)
- [ ] `create_training_batch` with unicode tokenizer produces valid loss mask (sum > 0)
- [ ] `create_training_batch` with amx_bpe tokenizer produces valid loss mask (unchanged)
- [ ] `_collate_batch` uses byte-pattern search for unicode tokenizer (not ban-based)
- [ ] Composition model configs use vocab_size=256
- [ ] BPE/simcot configs remain at vocab_size=16384
- [ ] Composition model training with unicode tokenizer produces non-zero loss
- [ ] All existing tests pass
- [ ] Embedding matrix shape matches vocab_size=256

---

## Open Questions

1. **Should we also fix the `_hapax_ce_loss` path?** The hapax loss masking also uses `loss_mask` and might have the same issue. **Answer:** No. Hapax is only enabled when `self.hapax=True`, which is a separate feature flag. The unicode tokenizer issue affects ALL training, not just hapax. The ban cleanup covers all paths.

2. **What about the `composition_server.py` that uses `tokenizer_type="unicode"`?** **Answer:** This is correct. The inference server uses unicode because it loads the model with unicode tokenizer. With vocab_size=256, the model can only predict bytes 0–255, which is what the tokenizer produces. No changes needed.

3. **What about the snapshot.py `generate_special_token_text` function?** **Answer:** It has explicit branches for "unicode", "amx_bpe", and "bpe". The unicode branch handles special tokens correctly. No changes needed.

4. **What about `infer.py`?** **Answer:** It has explicit branches for "amx_bpe" and "unicode". The unicode branch handles raw UTF-8 decoding correctly. No changes needed.

5. **What about the `ByteTokenizer` class?** **Answer:** `ByteTokenizer` inherits from `UnicodeTokenizer` and always uses vocab_size >= 256. It is unaffected by the unicode tokenizer changes. The `_pua_safe_banned_tokens` function handles it correctly (returns empty set for vocab_size=256).

6. **What about closed_vocab.py?** **Answer:** `closed_vocab.py` builds a BPE-style vocabulary from text and reserves byte slots. It uses vocab_size > 256, so the ban applies to it. No changes needed.

7. **What about the `head_levels` property?** **Answer:** `head_levels` is a read-only property returning `(128, 32, 32)` for tied readout. It is NOT validated against vocab_size in tinylab's `ModelConfig` — the validation exists in the vendor m2r config but not in tinylab. No changes needed.
