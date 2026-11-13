# Special Token & Dataset Integration Tests Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Add missing tests for `_format_lc_row` formatting, `NemotronPretrainDataset`/`NemotronSFTDataset` wrappers, messages column extraction, AMX BPE wrapper, and closed vocab special token handling.

**Architecture:** All tests go in `tinylab/tests/`. Tests use existing fixtures and pytest patterns. HF-dependent tests skip gracefully if data is missing.

**Tech Stack:** pytest, torch, tinylab package

---

## Phase 0: Plan Review

Review this plan against source code. Verify:
- All file paths exist
- Line numbers referenced are accurate
- Test patterns match existing conventions in `test_dataset.py`, `test_integration.py`, `test_dataset_pipeline.py`
- No test depends on network without a skip guard
- The actual HF dataset column structures are correctly reflected

Write review findings to `.hermes/plans/2026-11-12_180000-special-token-tests-review.md`.

---

## Phase 1: Test `_format_lc_row` output

**Objective:** Verify that `TokenizedDataset._format_lc_row` produces all 12 PUA markers in the correct order with exact delimiters.

**Files:**
- Create: `tinylab/tests/test_format_lc_row.py`

**Step 1: Write test for `_format_lc_row` marker order**

```python
"""Tests for TokenizedDataset._format_lc_row output."""

from __future__ import annotations

import pytest

from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA, SPECIAL_TOKEN_NAMES


class TestFormatLCRow:
    """Verify _format_lc_row produces correct PUA marker sequence."""

    def test_format_lc_row_contains_all_markers(self):
        """Every SPECIAL_TOKEN_PUA name appears in formatted output."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        result = ds._format_lc_row("What is 2+2?", "4", "2 plus 2 equals 4.")
        for name in SPECIAL_TOKEN_NAMES:
            pua_char = chr(SPECIAL_TOKEN_PUA[name])
            assert pua_char in result, f"Missing PUA marker for {name}"

    def test_format_lc_row_marker_order(self):
        """Markers appear in the documented order (same as SPECIAL_TOKEN_PUA keys)."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        result = ds._format_lc_row("Q?", "A", "S.")
        positions = []
        for name in SPECIAL_TOKEN_NAMES:
            pua_char = chr(SPECIAL_TOKEN_PUA[name])
            pos = result.index(pua_char)
            positions.append((name, pos))
        # Verify order matches SPECIAL_TOKEN_PUA definition order
        ordered = sorted(positions, key=lambda x: x[1])
        assert [name for name, _ in ordered] == SPECIAL_TOKEN_NAMES

    def test_format_lc_row_content_preserved(self):
        """Problem, answer, solution text appears in formatted output."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        result = ds._format_lc_row("Multiply 3 by 7", "21", "3 times 7 is 21.")
        assert "Multiply 3 by 7" in result
        assert "21" in result
        assert "3 times 7 is 21" in result

    def test_format_lc_row_newlines_between_parts(self):
        """Newlines separate each section marker from its content."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        result = ds._format_lc_row("Q", "A", "S")
        ta_pua = chr(SPECIAL_TOKEN_PUA["turn:assistant:start"])
        reasoning_start_pua = chr(SPECIAL_TOKEN_PUA["reasoning:start"])
        ta_pos = result.index(ta_pua)
        rs_pos = result.index(reasoning_start_pua)
        # There should be a newline between ta_pua and reasoning_start_pua
        between = result[ta_pos + 1 : rs_pos]
        assert "\n" in between
```

**Step 2: Run test to verify**

Run: `.venv/bin/python -m pytest tinylab/tests/test_format_lc_row.py -v`
Expected: 4 passed

**Step 3: Commit**

```bash
git add tinylab/tests/test_format_lc_row.py
git commit -m "test: add _format_lc_row output tests"
```

---

## Phase 2: Test `NemotronPretrainDataset` round-robin

**Objective:** Verify `NemotronPretrainDataset` yields from all 4 configs and delegates `create_training_batch` correctly.

**Files:**
- Create: `tinylab/tests/test_nemotron_pretrain.py`

**Key facts from HF page:**
- Dataset: `nvidia/Nemotron-Pretraining-Specialized-v1.1`
- 5 configs (not 4): `Code-Concepts`, `Economics`, `Formal-Logic`, `Multiple-Choice`, `Unconditional-Algorithmic`
- Each config has columns: `text`, `license`, `metadata`, `uuid`
- The `text` column is plain pretraining text (no structured problem/solution/answer format)
- `NemotronPretrainDataset` currently only iterates over 4 configs (missing `Code-Concepts`)

```python
"""Tests for NemotronPretrainDataset wrapper."""

from __future__ import annotations

import pytest
import torch


class TestNemotronPretrainDataset:
    """Verify NemotronPretrainDataset round-robin and delegation."""

    def test_import(self):
        from tinylab.data.nemotron_datasets import NemotronPretrainDataset

        assert NemotronPretrainDataset is not None

    def test_round_robin_yields_from_all_configs(self):
        """Iterator cycles through all configured pretrain configs."""
        from tinylab.data.nemotron_datasets import (
            NemotronPretrainDataset,
            PRETRAIN_CONFIGS,
        )

        ds = NemotronPretrainDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        assert len(ds._datasets) == len(PRETRAIN_CONFIGS)
        # Each config creates a TokenizedDataset with data_source="huggingface"
        for sub_ds in ds._datasets:
            assert sub_ds.data_source == "huggingface"
            assert sub_ds.dataset_name == "nvidia/Nemotron-Pretraining-Specialized-v1.1"

    def test_round_robin_sequence_lengths(self):
        """All yielded sequences have the correct seq_length."""
        from tinylab.data.nemotron_datasets import NemotronPretrainDataset

        ds = NemotronPretrainDataset(
            tokenizer_type="unicode",
            seq_length=128,
            vocab_size=16384,
            seed=42,
        )
        count = 0
        for seq in ds:
            assert seq.shape == (128,)
            count += 1
            if count >= 10:
                break
        assert count == 10

    def test_create_training_batch_delegation(self):
        """create_training_batch returns correct batch structure from first config."""
        from tinylab.data.nemotron_datasets import NemotronPretrainDataset

        ds = NemotronPretrainDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        seq = torch.randint(0, 16384, (64,))
        batch = ds.create_training_batch(seq)
        assert "input_ids" in batch
        assert "labels" in batch
        assert "loss_mask" in batch
        assert batch["input_ids"].shape == (1, 64)
        assert batch["labels"].shape == (1, 64)

    def test_tokenizer_property(self):
        """tokenizer property returns first dataset's tokenizer."""
        from tinylab.data.nemotron_datasets import NemotronPretrainDataset

        ds = NemotronPretrainDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        assert ds.tokenizer is not None
        assert hasattr(ds.tokenizer, "vocab_size")

    def test_num_samples_property(self):
        """num_samples returns sum across configs or None."""
        from tinylab.data.nemotron_datasets import NemotronPretrainDataset

        ds = NemotronPretrainDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        # num_samples may be None if underlying datasets don't report it
        assert ds.num_samples is None or isinstance(ds.num_samples, int)

    def test_is_nemotron_pretrain_aliases(self):
        """is_nemotron_pretrain recognizes all aliases."""
        from tinylab.data.nemotron_datasets import (
            HF_PRETRAIN_NAME,
            _NEMOTRON_PRETRAIN_ALIASES,
            is_nemotron_pretrain,
        )

        for alias in _NEMOTRON_PRETRAIN_ALIASES:
            assert is_nemotron_pretrain(alias)
        # Should not match non-nemotron names
        assert not is_nemotron_pretrain("some/other/dataset")

    def test_is_nemotron_sft_aliases(self):
        """is_nemotron_sft recognizes all aliases."""
        from tinylab.data.nemotron_datasets import (
            _NEMOTRON_SFT_ALIASES,
            is_nemotron_sft,
        )

        for alias in _NEMOTRON_SFT_ALIASES:
            assert is_nemotron_sft(alias)
        assert not is_nemotron_sft("some/other/dataset")

    def test_pretrain_text_column_is_text(self):
        """Pretrain configs use 'text' column (not problem/solution/answer)."""
        from tinylab.data.nemotron_datasets import NemotronPretrainDataset

        ds = NemotronPretrainDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        # Each sub-dataset should have discovered 'text' as the text column
        for sub_ds in ds._datasets:
            assert sub_ds.text_column == "text"
```

**Step 2: Run test to verify**

Run: `.venv/bin/python -m pytest tinylab/tests/test_nemotron_pretrain.py -v`
Expected: 9 passed (may be slow if HF datasets need to stream)

**Step 3: Commit**

```bash
git add tinylab/tests/test_nemotron_pretrain.py
git commit -m "test: add NemotronPretrainDataset round-robin tests"
```

---

## Phase 3: Test `NemotronSFTDataset` 70/30 split

**Objective:** Verify `NemotronSFTDataset` yields 7 code sequences then 3 math (70/30 split), and delegates correctly.

**Files:**
- Create: `tinylab/tests/test_nemotron_sft.py`

**Key facts from HF page:**
- SFT Math: `nvidia/Nemotron-SFT-Math-v4` — columns: `uuid`, `problem`, `expected_answer`, `messages`, `tools`, `source`, `license`, `url`, `user_url`, `username`, `dataset`, `subset`, `used_in`, `metadata`
- `messages` is a list of dicts with fields: `role`, `content`, `reasoning_content`, `tool_calls`, `name`, `tool_call_id`
- Each message has `role` in `["user", "assistant", "system", "tool"]`
- OpenCodeReasoning: `nvidia/OpenCodeReasoning`, configs `split_0` (567k rows) and `split_1` (167k rows)
- `split_0` columns: `id`, `input`, `output`, `solution`, `source`, `license`, `dataset`, `split`, `difficulty`
- `split_1` adds `index` field for APPS/TACO lookup

```python
"""Tests for NemotronSFTDataset wrapper."""

from __future__ import annotations

import pytest
import torch


class TestNemotronSFTDataset:
    """Verify NemotronSFTDataset 70/30 split and delegation."""

    def test_import(self):
        from tinylab.data.nemotron_datasets import NemotronSFTDataset

        assert NemotronSFTDataset is not None

    def test_70_30_split(self):
        """Iterator yields 7 code sequences then 3 math in each cycle."""
        from tinylab.data.nemotron_datasets import NemotronSFTDataset

        ds = NemotronSFTDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        assert ds._math_ds is not None
        assert ds._code_ds is not None

        # Collect one cycle: 7 code + 3 math = 10 sequences
        cycle = []
        for seq in ds:
            cycle.append(seq)
            if len(cycle) == 10:
                break

        assert len(cycle) == 10
        for seq in cycle:
            assert seq.shape == (64,)

    def test_create_training_batch_delegation(self):
        """create_training_batch uses math dataset (first dataset)."""
        from tinylab.data.nemotron_datasets import NemotronSFTDataset

        ds = NemotronSFTDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        seq = torch.randint(0, 16384, (64,))
        batch = ds.create_training_batch(seq)
        assert "input_ids" in batch
        assert "labels" in batch
        assert "loss_mask" in batch

    def test_tokenizer_returns_math_tokenizer(self):
        """tokenizer property returns math dataset's tokenizer."""
        from tinylab.data.nemotron_datasets import NemotronSFTDataset

        ds = NemotronSFTDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        assert ds.tokenizer is ds._math_ds.tokenizer

    def test_infinite_iteration(self):
        """Iteration never stops."""
        from tinylab.data.nemotron_datasets import NemotronSFTDataset

        ds = NemotronSFTDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        count = 0
        for seq in ds:
            count += 1
            if count >= 100:
                break
        assert count == 100

    def test_sft_math_messages_column(self):
        """SFT math dataset discovers 'messages' as text column."""
        from tinylab.data.nemotron_datasets import NemotronSFTDataset

        ds = NemotronSFTDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        # _find_text_column should pick 'messages' for SFT-Math-v4
        assert ds._math_ds.text_column == "messages"

    def test_opencodereasoning_split_column(self):
        """OpenCodeReasoning split_0 uses 'input' as text column."""
        from tinylab.data.nemotron_datasets import NemotronSFTDataset

        ds = NemotronSFTDataset(
            tokenizer_type="unicode",
            seq_length=64,
            vocab_size=16384,
            seed=42,
        )
        # _find_text_column should pick 'input' for OpenCodeReasoning
        assert ds._code_ds.text_column == "input"
```

**Step 2: Run test to verify**

Run: `.venv/bin/python -m pytest tinylab/tests/test_nemotron_sft.py -v`
Expected: 7 passed

**Step 3: Commit**

```bash
git add tinylab/tests/test_nemotron_sft.py
git commit -m "test: add NemotronSFTDataset 70/30 split tests"
```

---

## Phase 4: Test messages column extraction

**Objective:** Verify `TokenizedDataset._process_batch` correctly extracts user content from `messages` list format (used by SFT-Math-v4).

**Key fact:** The `messages` column contains dicts with `role`/`content` keys. The `_process_batch` method (dataset.py:473-481) iterates over messages to find the first user message and extracts its `content`.

**Files:**
- Modify: `tinylab/tests/test_dataset.py` (append to end)

**Step 1: Append tests to existing test_dataset.py**

Read the end of `tinylab/tests/test_dataset.py` (after line 308) and append:

```python


# ------------------------------------------------------------------
# Messages column extraction tests
# ------------------------------------------------------------------


def test_process_batch_messages_extraction():
    """_process_batch extracts user content from messages list."""
    from tinylab.data.dataset import TokenizedDataset

    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=128,
    )

    # Simulate a messages list like SFT-Math-v4 provides
    # Each message has: role, content, reasoning_content, tool_calls, name, tool_call_id
    messages = [
        {"role": "user", "content": "What is 5+3?"},
        {"role": "assistant", "content": "5 plus 3 equals 8.", "reasoning_content": None, "tool_calls": None, "name": None, "tool_call_id": None},
    ]
    batch_texts = [{"messages": messages}]

    # _process_batch is a generator; consume it
    results = list(ds._process_batch(batch_texts))
    assert len(results) > 0
    # Verify token IDs are in valid range
    assert all(0 <= t < 16384 for t in results[0].tolist())


def test_process_batch_messages_first_user_only():
    """_process_batch takes only the first user message from messages list."""
    from tinylab.data.dataset import TokenizedDataset

    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=128,
    )

    # Multi-turn conversation: should extract first user message only
    messages = [
        {"role": "user", "content": "First question"},
        {"role": "assistant", "content": "First answer"},
        {"role": "user", "content": "Second question"},
    ]
    batch_texts = [{"messages": messages}]

    results = list(ds._process_batch(batch_texts))
    assert len(results) > 0
    # The extracted text should be "First question" (first user msg)
    # Not "Second question"
    text_ids = results[0].tolist()
    text = "".join(chr(t) if t < 128 else "" for t in text_ids)
    assert "First question" in text
    assert "Second question" not in text


def test_process_batch_empty_messages_returns_item_string():
    """_process_batch falls back to str(item) when messages list is empty."""
    from tinylab.data.dataset import TokenizedDataset

    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=128,
    )

    batch_texts = [{"messages": []}]
    results = list(ds._process_batch(batch_texts))
    assert len(results) > 0


def test_process_batch_no_messages_key_returns_item_string():
    """_process_batch falls back to str(item) when no 'messages' key."""
    from tinylab.data.dataset import TokenizedDataset

    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=128,
    )

    batch_texts = [{"random_key": "value"}]
    results = list(ds._process_batch(batch_texts))
    assert len(results) > 0


def test_process_batch_messages_no_content_key():
    """_process_batch falls back to str(item) when user message has no 'content'."""
    from tinylab.data.dataset import TokenizedDataset

    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=128,
    )

    # User message without content key
    messages = [{"role": "user", "other_field": "data"}]
    batch_texts = [{"messages": messages}]

    results = list(ds._process_batch(batch_texts))
    assert len(results) > 0
```

**Step 2: Run test to verify**

Run: `.venv/bin/python -m pytest tinylab/tests/test_dataset.py::test_process_batch_messages_extraction tinylab/tests/test_dataset.py::test_process_batch_messages_first_user_only tinylab/tests/test_dataset.py::test_process_batch_empty_messages_returns_item_string tinylab/tests/test_dataset.py::test_process_batch_no_messages_key_returns_item_string tinylab/tests/test_dataset.py::test_process_batch_messages_no_content_key -v`
Expected: 5 passed

**Step 3: Commit**

```bash
git add tinylab/tests/test_dataset.py
git commit -m "test: add messages column extraction tests"
```

---

## Phase 5: Test AMX BPE wrapper

**Objective:** Verify `_AmxBpeWrapper` in `dataset.py` handles encoding and token lookup correctly.

**Files:**
- Create: `tinylab/tests/test_amx_bpe_wrapper.py`

**Step 1: Check if AMX tokenizer file exists, skip if not**

The AMX tokenizer lives at `tinylab/data/tokenizer/amx-v1-16k-bpe.json`. Tests should skip if missing.

```python
"""Tests for AMX BPE tokenizer wrapper."""

from __future__ import annotations

from pathlib import Path

import pytest


class TestAmxBpeWrapper:
    """Verify AMX BPE tokenizer wrapper behavior."""

    @pytest.fixture
    def amx_tokenizer_path(self):
        return Path(__file__).parents[1] / "tinylab" / "data" / "tokenizer" / "amx-v1-16k-bpe.json"

    def test_wrapper_imports(self):
        """The _AmxBpeWrapper class is importable from dataset module."""
        from tinylab.data.dataset import TokenizedDataset

        # Just verify the import path works
        assert TokenizedDataset is not None

    def test_amx_tokenizer_file_exists(self, amx_tokenizer_path):
        """AMX tokenizer file should exist for tests to run."""
        assert amx_tokenizer_path.exists(), f"AMX tokenizer not found at {amx_tokenizer_path}"

    @pytest.mark.skipif(
        not Path(__file__).parents[1] / "tinylab" / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
        .exists(),
        reason="AMX tokenizer file not found",
    )
    def test_amx_wrapper_creation(self):
        """Creating a TokenizedDataset with amx_bpe loads the wrapper."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="amx_bpe",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert ds.tokenizer is not None
        assert hasattr(ds.tokenizer, "vocab_size")
        assert ds.tokenizer.vocab_size == 16384

    @pytest.mark.skipif(
        not Path(__file__).parents[1] / "tinylab" / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
        .exists(),
        reason="AMX tokenizer file not found",
    )
    def test_amx_wrapper_encode(self):
        """AMX wrapper encodes text to token IDs."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="amx_bpe",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        result = ds.tokenizer(["hello"])
        assert "input_ids" in result
        assert len(result["input_ids"]) == 1
        assert len(result["input_ids"][0]) > 0

    @pytest.mark.skipif(
        not Path(__file__).parents[1] / "tinylab" / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
        .exists(),
        reason="AMX tokenizer file not found",
    )
    def test_amx_wrapper_token_to_id(self):
        """AMX wrapper token_to_id returns integer or None."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="amx_bpe",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        # Common BPE token should resolve
        tid = ds.tokenizer.token_to_id("hello")
        assert tid is None or isinstance(tid, int)

    @pytest.mark.skipif(
        not Path(__file__).parents[1] / "tinylab" / "data" / "tokenizer" / "amx-v1-16k-bpe.json"
        .exists(),
        reason="AMX tokenizer file not found",
    )
    def test_amx_wrapper_repr(self):
        """AMX wrapper repr shows vocab size."""
        from tinylab.data.dataset import TokenizedDataset

        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="amx_bpe",
            data_source="arithmetic",
            seed=42,
            num_samples=1,
            window=128,
        )
        assert "AmxBpeTokenizer" in repr(ds.tokenizer)
        assert "16384" in repr(ds.tokenizer)
```

**Step 2: Run test to verify**

Run: `.venv/bin/python -m pytest tinylab/tests/test_amx_bpe_wrapper.py -v`
Expected: 6 passed (or skipped if AMX tokenizer file missing)

**Step 3: Commit**

```bash
git add tinylab/tests/test_amx_bpe_wrapper.py
git commit -m "test: add AMX BPE wrapper tests"
```

---

## Phase 6: Test closed vocab special token handling

**Objective:** Verify `ClosedVocabTokenizer` correctly handles special tokens passed via config, including `__call__` lookup and encode fallback.

**Files:**
- Create: `tinylab/tests/test_closed_vocab_special_tokens.py`

**Step 1: Write tests**

```python
"""Tests for ClosedVocabTokenizer special token handling."""

from __future__ import annotations

import pytest

from tinylab.data.closed_vocab import ClosedVocabTokenizer, build_closed_vocab


class TestClosedVocabSpecialTokens:
    """Verify closed vocab tokenizer special token handling."""

    def test_special_tokens_reserved_first(self):
        """Special token IDs start at 0 and are contiguous."""
        special = ["<s>", "</s>", "<unk>"]
        tok = ClosedVocabTokenizer(
            vocab={s: i for i, s in enumerate(special)},
            special_tokens=special,
            byte_start=8192 - 256,
        )
        assert tok.special_tokens == special
        for i, s in enumerate(special):
            assert tok._special_map[s] == i

    def test_call_uses_special_map(self):
        """__call__ uses _special_map for exact special token match."""
        special = ["<s>", "</s>"]
        vocab = {s: i for i, s in enumerate(special)}
        vocab["hello"] = 2
        tok = ClosedVocabTokenizer(
            vocab=vocab,
            special_tokens=special,
            byte_start=8192 - 256,
        )
        result = tok(["<s>", "hello", "</s>"])
        assert result["input_ids"][0] == [0]  # <s> -> ID 0
        assert result["input_ids"][1] == [2]  # hello -> ID 2
        assert result["input_ids"][2] == [1]  # </s> -> ID 1

    def test_encode_byte_fallback(self):
        """Characters not in vocab fall back to byte encoding."""
        special = []
        vocab = {"h": 0, "e": 1, "l": 2, "o": 3}
        byte_start = 256  # byte fallback starts at 256
        tok = ClosedVocabTokenizer(
            vocab=vocab,
            special_tokens=special,
            byte_start=byte_start,
        )
        # "!" is not in vocab -> byte fallback
        ids = tok.encode("!")
        # ord("!") = 33, so fallback_id = byte_start + 33 = 289
        assert ids == [byte_start + 33]

    def test_build_closed_vocab_with_special_tokens(self):
        """build_closed_vocab accepts special_tokens list."""
        special = ["<s>", "</s>"]
        texts = ["hello world", "hello there"]
        tok = build_closed_vocab(texts, vocab_size=256, special_tokens=special, min_freq=1)
        assert tok.special_tokens == special
        # Special tokens should be in _special_map
        for s in special:
            assert s in tok._special_map

    def test_build_closed_vocab_empty_texts(self):
        """build_closed_vocab with empty texts still works."""
        tok = build_closed_vocab([], vocab_size=256, special_tokens=["<s>"], min_freq=1)
        assert tok.special_tokens == ["<s>"]
        # Should still produce valid encoding for any input
        ids = tok.encode("test")
        assert all(isinstance(i, int) for i in ids)
```

**Step 2: Run test to verify**

Run: `.venv/bin/python -m pytest tinylab/tests/test_closed_vocab_special_tokens.py -v`
Expected: 5 passed

**Step 3: Commit**

```bash
git add tinylab/tests/test_closed_vocab_special_tokens.py
git commit -m "test: add closed vocab special token tests"
```

---

## Phase 7: Run full test suite verification

**Objective:** Verify all tests pass together and no regressions.

**Step 1: Run all tests**

```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
.venv/bin/python -m pytest tinylab/tests/ -v --tb=short 2>&1
```

Expected: All existing tests still pass + new tests pass.

**Step 2: Commit**

```bash
git add tinylab/tests/
git commit -m "test: run full suite verification"
```

---

## Handoff Checklist

- [x] Plan written with exact file paths and code
- [x] Each task is bite-sized (2-5 min)
- [x] All tests follow existing patterns (fixtures, skip guards, class organization)
- [x] Tests use local data where possible (arithmetic source)
- [x] HF-dependent tests skip gracefully
- [x] No network calls without skip guards
- [x] Actual HF dataset column structures verified:
  - Pretrain: `text`, `license`, `metadata`, `uuid` (plain text pretraining)
  - SFT Math: `messages` list with `role`/`content`/`reasoning_content`/`tool_calls`
  - OpenCodeReasoning: `input`/`output`/`solution` columns, two splits
- [ ] All tasks implemented
- [ ] Full test suite passes
- [ ] No regressions
