# Fix Data Pipeline: Column Detection, LC Format, Loss Mask, Sample Script

> **For Hermes:** Implement tasks sequentially. Read source files before patching.

**Goal:** Remove dynamic column detection, fix LC formatting, apply PUA ban during training, expand sample_datasets.py.

**Architecture:** Replace `_find_text_column()` with explicit column mapping. Fix `_format_lc_row` to include `turn:user:end`. Apply PUA ban in `create_training_batch`. Expand `sample_datasets.py` to cover all datasets.

---

## Task 1: Replace dynamic column detection with explicit mapping

**Why:** Columns are static per dataset. Dynamic detection causes SFT-Math to use `problem` instead of `messages`, losing reasoning context.

**Files:** `tinylab/data/dataset.py`

**Code:**

Replace the entire `_find_text_column` method (lines 252-305) with:

```python
    # Explicit text column mapping per dataset — no dynamic detection
    _TEXT_COLUMN_MAP: dict[tuple[str, Optional[str]], str] = {
        # Pretrain configs — all use 'text' column
        ("nvidia/Nemotron-Pretraining-Specialized-v1.1", "Nemotron-Pretraining-Formal-Logic"): "text",
        ("nvidia/Nemotron-Pretraining-Specialized-v1.1", "Nemotron-Pretraining-Economics"): "text",
        ("nvidia/Nemotron-Pretraining-Specialized-v1.1", "Nemotron-Pretraining-Multiple-Choice"): "text",
        ("nvidia/Nemotron-Pretraining-Specialized-v1.1", "Nemotron-Pretraining-Unconditional-Algorithmic"): "text",
        # SFT datasets — use 'messages' for full conversation
        ("nvidia/Nemotron-SFT-Math-v4", None): "messages",
        ("nvidia/Nemotron-SFT-Math", None): "messages",
        # Code reasoning — use 'input' column
        ("nvidia/OpenCodeReasoning", "split_0"): "input",
        ("nvidia/OpenCodeReasoning-v1", "split_0"): "input",
        # Arithmetic and local sources
        ("", "arithmetic"): "text",
        ("", "local"): "text",
        ("", "mathcamps"): "statement",
    }

    def _find_text_column(self) -> str:
        """Return the text column for this dataset configuration."""
        key = (self.dataset_name, self.dataset_config)
        if key in self._TEXT_COLUMN_MAP:
            return self._TEXT_COLUMN_MAP[key]
        # Fallback: try common columns in priority order
        from datasets import load_dataset
        dataset = load_dataset(
            self.dataset_name,
            self.dataset_config if self.dataset_config else None,
            streaming=True,
        )
        splits = list(dataset.keys())
        if not splits:
            raise ValueError(f"Dataset {self.dataset_name!r} has no splits.")
        split_name = "train" if "train" in splits else splits[0]
        sample = next(iter(dataset[split_name]))
        for col in ("messages", "problem", "instruction", "input",
                     "text", "content", "message", "dialogue", "summary"):
            if col in sample:
                return col
        cols = list(sample.keys())
        raise ValueError(
            f"Cannot find text column. dataset={self.dataset_name!r}, "
            f"config={self.dataset_config!r}, source={self.data_source!r}. "
            f"Available columns: {cols}"
        )
```

**Verification:** Run `python -c "from tinylab.data.dataset import TokenizedDataset; print('OK')" 2>&1` — must not error.

**Constraints:** Do not change any other method. Keep the fallback for unknown datasets.

---

## Task 2: Fix LC format — add turn:user:end marker

**Why:** Missing `turn:user:end` means the model cannot reliably detect where user content ends.

**Files:** `tinylab/data/dataset.py`

**Code:**

Patch `_format_lc_row` (lines 430-447). Replace the return statement with:

```python
        return (
            name_to_str("turn:user:start")
            + "\n"
            + f"{problem}\n"
            + name_to_str("turn:user:end")
            + "\n"
            + name_to_str("turn:assistant:start")
            + "\n"
            + name_to_str("reasoning:start")
            + "\n"
            + f"{solution}\n"
            + name_to_str("reasoning:end")
            + "\n"
            + name_to_str("answer:start")
            + "\n"
            + f"{answer}\n"
            + name_to_str("answer:end")
            + "\n"
            + name_to_str("turn:assistant:end")
        )
```

**Verification:** After patch, run:
```
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.data.dataset import TokenizedDataset
ds = TokenizedDataset(tokenizer_type='unicode', data_source='arithmetic')
row = ds._format_lc_row('2+2', '4', '2+2=4')
assert 'turn:user:end' in row, 'Missing turn:user:end'
print('turn:user:end present in LC format')
"
```

**Constraints:** Do not change any other formatting logic.

---

## Task 3: Fix LC-format detection — make answer optional

**Why:** Requiring `answer` key is too strict. Some datasets have `problem` + `solution` without `answer`.

**Files:** `tinylab/data/dataset.py`

**Code:**

Patch line 396 — change:
```python
if isinstance(item, dict) and "problem" in item and "solution" in item and "answer" in item:
```
to:
```python
if isinstance(item, dict) and "problem" in item and "solution" in item:
```

Patch lines 463-468 — change:
```python
has_lc_format = (
    isinstance(batch_texts[0], dict)
    and "problem" in batch_texts[0]
    and "solution" in batch_texts[0]
    and "answer" in batch_texts[0]
)
```
to:
```python
has_lc_format = (
    isinstance(batch_texts[0], dict)
    and "problem" in batch_texts[0]
    and "solution" in batch_texts[0]
)
```

**Verification:** After patch, run:
```
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.data.dataset import TokenizedDataset
ds = TokenizedDataset(tokenizer_type='unicode', data_source='arithmetic')
batch = [{'problem': 'Q', 'solution': 'S'}]  # no answer key
result = list(ds._process_batch(batch))
print(f'Processed without answer key: {len(result)} sequences')
"
```

**Constraints:** Do not change any other batch processing logic.

---

## Task 4: Apply PUA ban during training

**Why:** Training-inference mismatch — ban is applied during generation but not training.

**Files:** `tinylab/data/dataset.py`

**Code:**

Add after line 596 (after `create_training_batch` return statement), add a method to compute training loss mask with PUA ban:

Actually, the ban needs to be applied in `create_training_batch`. After building the loss_mask (which masks before turn:assistant), also mask positions where the target token is in the banned set.

Add this helper after `_format_lc_row` (around line 448):

```python
    # PUA-safe ban set — tokens that must never be predicted during training
    _PUA_SAFE_BYTES = frozenset({128, 129, 130, 131, 132, 133, 134, 135, 136, 137,
                                  138, 139, 140, 141, 142, 176, 243})

    @staticmethod
    def _pua_safe_banned_tokens(vocab_size: int) -> set[int]:
        """Return token IDs that should never be predicted.

        Bans all token IDs whose UTF-8 encoding bytes contain non-PUA-safe
        bytes (matching the inference ban in fast_simcot_model.py).
        For unicode tokenizer, every byte 0-255 is a token ID.
        """
        banned = set()
        for i in range(min(vocab_size, 256)):
            if i not in TokenizedDataset._PUA_SAFE_BYTES:
                banned.add(i)
        return banned
```

Then in `create_training_batch`, after building `loss_mask` (after line 596), add:

```python
        # Apply PUA-safe ban during training — match inference ban
        if self._tokenizer_type == "unicode" and self.model_vocab_size > 256:
            banned = self._pua_safe_banned_tokens(self.model_vocab_size)
            if banned:
                ban_mask = torch.ones_like(loss_mask, dtype=loss_mask.dtype)
                ban_mask[0, list(banned)] = 0
                loss_mask = loss_mask * ban_mask
```

Insert this right before the `return` statement (after line 596, before line 598).

**Verification:** After patch, run:
```
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -c "
from tinylab.data.dataset import TokenizedDataset
ds = TokenizedDataset(tokenizer_type='unicode', data_source='arithmetic')
banned = ds._pua_safe_banned_tokens(16384)
print(f'Banned token count: {len(banned)}')
print(f'PUA-safe bytes preserved: {ds._PUA_SAFE_BYTES}')
# Verify ban is applied in create_training_batch
import torch
seq = torch.zeros(100, dtype=torch.long)
batch = ds.create_training_batch(seq)
# Check that banned bytes (0-127, 143-175, 177-242, 244-255) are masked
for bid in [1, 2, 100, 200]:
    if batch['loss_mask'][0, bid] == 0:
        print(f'Ban applied at position {bid} (token {bid} is banned)')
print('OK')
"
```

**Constraints:** Do not change the loss_mask logic for non-unicode tokenizers. The ban only applies to `tokenizer_type="unicode"`.

---

## Task 5: Expand sample_datasets.py to cover all datasets

**Why:** The current script only samples LC math parquet. We need it to cover SFT-Math, OpenCodeReasoning, and all pretrain configs.

**Files:** `tinylab/scripts/sample_datasets.py`

**Code:**

Replace the `main()` function (lines 284-367) with:

```python
def main():
    print("Building tokenizer...")
    tokenizer = build_tokenizer()
    print(f"  vocab_size: {tokenizer.vocab_size}")
    print(f"  byte_max: {tokenizer.byte_max}")
    print(f"  PUA special tokens ({len(SPECIAL_TOKEN_NAMES)}):")
    for name, pua in SPECIAL_TOKEN_PUA.items():
        utf8_bytes = chr(pua).encode("utf-8")
        hex_str = " ".join(f"{b:02X}" for b in utf8_bytes)
        readable_marker = f"<|atom:tinylab:v0:{name}|>"
        print(f"    {name:20s} -> U+{pua:05X} ({hex_str}) -> {readable_marker}")

    # Load local parquet if available (legacy LC)
    hf_cache = os.path.expanduser("~/.cache/huggingface/hub")
    lc_snapshot = os.path.join(
        hf_cache,
        "datasets--littlelearner--LittleCurriculum-Chat",
        "snapshots",
        "16eaf620a5aa6da48ec766a37f3538df4e884293",
    )
    lc_parquet = os.path.join(lc_snapshot, "math.parquet")

    datasets = []

    # SFT datasets via HuggingFace (requires cached or online)
    datasets.extend([
        ("Nemotron-SFT-Math-v4 (messages)", {
            "dataset_name": "nvidia/Nemotron-SFT-Math-v4",
            "dataset_config": None,
            "data_source": "huggingface",
        }),
        ("OpenCodeReasoning split_0 (input+output)", {
            "dataset_name": "nvidia/OpenCodeReasoning",
            "dataset_config": "split_0",
            "data_source": "huggingface",
        }),
    ])

    # Pretrain configs
    pretrain_configs = [
        "Nemotron-Pretraining-Formal-Logic",
        "Nemotron-Pretraining-Economics",
        "Nemotron-Pretraining-Multiple-Choice",
        "Nemotron-Pretraining-Unconditional-Algorithmic",
    ]
    for cfg in pretrain_configs:
        datasets.append((
            f"Nemotron-Pretraining ({cfg})", {
                "dataset_name": "nvidia/Nemotron-Pretraining-Specialized-v1.1",
                "dataset_config": cfg,
                "data_source": "huggingface",
            }
        ))

    # Local parquet (legacy)
    if os.path.exists(lc_parquet):
        datasets.append(("LittleCurriculum-Chat math (local parquet)", {
            "data_source": "local",
            "data_file": lc_parquet,
        }))

    for ds_info in datasets:
        name = ds_info[0]
        info = ds_info[1]

        print(f"\n{'='*70}")
        print(f"DATASET: {name}")
        print(f"{'='*70}")

        try:
            ds = TokenizedDataset(
                tokenizer_type="unicode",
                vocab_size=16384,
                seq_length=16384,
                **info,
            )
        except Exception as e:
            print(f"  ERROR loading dataset: {e}")
            continue

        print(f"  Detected text column: {ds.text_column}")

        # Get the split
        splits = list(ds.dataset.keys())
        split_name = "train" if "train" in splits else splits[0]
        stream = ds.dataset[split_name]
        print(f"  Split: {split_name}, samples to show: 3")

        for i in range(min(3, len(stream))):
            row = stream[i]
            print(f"\n--- Sample {i+1} ---")
            print(f"  Keys: {list(row.keys())}")

            # Show raw columns
            for k in ("problem", "answer", "solution", "text", "input", "output"):
                if k in row:
                    v = row[k]
                    if isinstance(v, str):
                        print(f"  {k} ({len(v)} chars):")
                        # Truncate long content for readability
                        display = v[:500] + ("..." if len(v) > 500 else "")
                        print(f"    {repr(display)}")
                    elif isinstance(v, list):
                        print(f"  {k}: list of {len(v)} items")
                    else:
                        print(f"  {k}: {v}")

            # Show messages column
            if "messages" in row:
                messages = row["messages"]
                print(f"  messages: list of {len(messages)} items")
                for msg in messages[:5]:
                    role = msg.get("role", "?")
                    content = msg.get("content", "")
                    if isinstance(content, str):
                        display = content[:300] + ("..." if len(content) > 300 else "")
                        print(f"    [{role}] ({len(content)} chars):")
                        print(f"      {repr(display)}")

            # Show how it gets tokenized
            if "problem" in row and "solution" in row:
                # LC format
                formatted = ds._format_lc_row(
                    row["problem"],
                    row.get("answer", ""),
                    row.get("solution", ""),
                )
                ids = tokenizer.encode(formatted)
                readable = ids_to_text_unicode(torch.tensor(ids, dtype=torch.long))
                print(f"\n  -> LC-formatted ({len(formatted)} chars, {len(ids)} tokens):")
                print(f"     Human-readable:")
                print(f"       {readable}")

                # Show training batch
                batch = ds.create_training_batch(torch.tensor(ids[:16384] if len(ids) >= 16384 else ids + [0]*(16384 - len(ids))))
                masked = (batch["loss_mask"][0] == 0).sum().item()
                graded = (batch["loss_mask"][0] == 1).sum().item()
                print(f"\n     Training batch: {masked} masked, {graded} graded")

            elif "messages" in row:
                # Chat format — extract first user message
                messages = row["messages"]
                user_msg = next((m for m in messages if m.get("role") == "user"), None)
                if user_msg and "content" in user_msg:
                    text = user_msg["content"]
                else:
                    text = str(row)
                ids = tokenizer.encode(text)
                readable = ids_to_text_unicode(torch.tensor(ids, dtype=torch.long))
                print(f"\n  -> User message ({len(text)} chars, {len(ids)} tokens):")
                print(f"     Human-readable:")
                print(f"       {readable}")

            elif "input" in row:
                text = row["input"]
                ids = tokenizer.encode(text)
                readable = ids_to_text_unicode(torch.tensor(ids, dtype=torch.long))
                print(f"\n  -> Input ({len(text)} chars, {len(ids)} tokens):")
                print(f"     Human-readable:")
                print(f"       {readable}")

            elif "text" in row:
                text = row["text"]
                ids = tokenizer.encode(text)
                readable = ids_to_text_unicode(torch.tensor(ids, dtype=torch.long))
                print(f"\n  -> Text ({len(text)} chars, {len(ids)} tokens):")
                print(f"     Human-readable:")
                print(f"       {readable}")

    print(f"\n{'='*70}")
    print("DONE")
    print(f"{'='*70}")
```

Also update the imports at the top — add `TokenizedDataset`:

Patch the imports section (after line 32) to add:
```python
from m2r.data.dataset import TokenizedDataset  # noqa: E402
```

**Verification:** Run the script:
```
cd /Users/couchetard/openagent-workspace/private/tinylab
HF_DATASETS_OFFLINE=1 .venv/bin/python scripts/sample_datasets.py 2>&1 | head -100
```
It should print dataset info for all datasets. Datasets not in cache will show an error but the script continues.

**Constraints:** Do not change the `sample_dataset` function or other helpers. Only modify `main()` and imports.

---

## Task 6: Run tests to verify all changes

**Verification:** After all patches:
```
cd /Users/couchetard/openagent-workspace/private/tinylab
HF_DATASETS_OFFLINE=1 .venv/bin/python -m pytest tinylab/tests/ -x -v --timeout=60 2>&1 | tail -30
```
All existing tests must still pass.

---

## Handoff

1. Patch `_find_text_column` → explicit mapping
2. Patch `_format_lc_row` → add `turn:user:end`
3. Patch `_process_batch` → make answer optional
4. Patch `create_training_batch` → apply PUA ban
5. Patch `sample_datasets.py` → expand to all datasets
6. Run tests → verify all pass
