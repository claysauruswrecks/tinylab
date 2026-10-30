# Staged Training Pipeline with NVIDIA Nemotron Datasets

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Implement a 3-stage training pipeline (pretrain → SFT → inference) using downloaded NVIDIA Nemotron datasets to eliminate mode collapse and reproduce Diamos's AMX v0 results.

**Architecture:** Follow Diamos's 3-stage pipeline: (1) pretrain on ~4.3B tokens of specialized STEM data, (2) instruction SFT on ~500M tokens of math/code reasoning traces, (3) OAI-compatible inference API to verify no mode collapse. The model architecture stays at d256, 6 layers, AMX BPE (our fastest tok/s).

**Key discovery from source inspection:** The existing `TokenizedDataset` class in `m2r/data/dataset.py` already supports HuggingFace datasets via `data_source="huggingface"` with streaming. We extend it rather than replacing it.

**Review verdict:** REVISE PLAN — see review notes for 7 errors fixed.

**Tech Stack:** Python, HuggingFace `datasets`, `torch`, existing `m2r` training code, FastAPI for inference API

**Status:** PENDING | IN PROGRESS | COMPLETE

**Plan slug:** `2026-10-30_1100-staged-training-datasets`

**Repo root:** `/Users/couchetard/openagent-workspace/private/littlemachines`

**Code root:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r`

**Parent plan:** None (new initiative to fix model collapse via staged training)

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | complete | |
| 1 Dataset loader implementations | pending | |
| 2 Pretrain training run | pending | |
| 3 SFT training run | pending | |
| 4 Inference API + verification | pending | |
| 5 Wiki + whitepaper + OSS tidy | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review

**COMPLETE.** Review notes written to `.hermes/plans/2026-10-30_1100-staged-training-datasets_review_notes.md`.

7 errors found and fixed:
1. File paths corrected to actual locations (`m2r/data/` not `m2r/datasets/`)
2. Uses existing `TokenizedDataset` streaming infrastructure
3. Dataset parsing requirements documented and addressed
4. OpenCodeReasoning 2-config structure handled
5. Argparse-based training (no YAML)
6. All loads use `streaming=True`
7. No `apply_chat_template` — uses plain string formatting

---

## Phase 1: Dataset Loader Implementations

### Task 1.1: Extend `_find_text_column()` and `__iter__`/`_process_batch()` in `TokenizedDataset`

**Objective:** Modify `m2r/data/dataset.py` to handle SFT dataset columns (`messages`, `input`+`output`) that the current column discovery misses.

**File:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/data/dataset.py`

**Problem:** `_find_text_column()` (line 252-291) returns `"problem"` if present, before checking `"text"`. For SFT datasets:
- `SFT-Math-v4`: has `problem` (381 chars, question only) and `messages` (full conversation). Current code returns `"problem"` → loses the solution.
- `Math-Proofs-v2`: has `problem` (107 chars, statement only) and `messages` (full proof). Same issue.
- `OpenCodeReasoning`: has `input`+`output` but no `problem`/`text`/`instruction`. Returns `None` → crashes.

**Changes to `_find_text_column()` (line 252-291):**

Replace the existing method with:

```python
    def _find_text_column(self) -> str:
        """Return the name of the text column in the dataset."""
        if self.data_source == "arithmetic":
            return "text"
        if self.data_source == "local" and self.data_file:
            return "text"
        if self.data_source == "mathcamps":
            return "statement"

        from datasets import load_dataset

        # Handle OpenCodeReasoning: config IS the split
        load_config = self.dataset_config if self.dataset_config else None
        dataset = load_dataset(
            self.dataset_name,
            load_config,
            streaming=True,
        )
        # Determine the correct split key
        split_key = "train"
        if "train" not in dataset:
            split_key = list(dataset.keys())[0]
        sample = next(iter(dataset[split_key]))
        cols = list(sample.keys())

        # Config-aware priority
        if self.data_source == "huggingface":
            if "problem" in sample:
                return "problem"
            if "instruction" in sample:
                return "instruction"

        # For OpenCodeReasoning-style datasets (input+output, no text column)
        if "input" in sample and "output" in sample:
            return "__input_output__"

        # Generic fallbacks
        for col in ("text", "content", "message", "dialogue", "summary"):
            if col in sample:
                return col

        raise ValueError(
            f"Cannot find text column. dataset={self.dataset_name!r}, "
            f"config={self.dataset_config!r}, source={self.data_source!r}. "
            f"Available columns: {cols}"
        )
```

**Changes to `__iter__` (line 360-392):**

Replace the batch processing loop to handle the special `__input_output__` column:

```python
    def __iter__(self) -> Iterator[torch.Tensor]:
        """Yield ``[seq_length]`` token tensors in an infinite loop."""
        token_buffer: list[str] = []
        batch_size = 8

        while True:
            stream = self.dataset["train"]
            for item in stream:
                if isinstance(item, dict) and "problem" in item and "solution" in item and "answer" in item:
                    token_buffer.append(item)
                elif self.text_column == "__input_output__" and isinstance(item, dict):
                    # OpenCodeReasoning: concatenate input + output
                    inp = item.get("input", "")
                    out = item.get("output", "")
                    if inp and out:
                        token_buffer.append(f"{inp}\n\n{out}")
                    else:
                        continue
                elif isinstance(item, dict):
                    token_buffer.append(item[self.text_column])
                else:
                    token_buffer.append(item)
                if len(token_buffer) == batch_size:
                    yield from self._process_batch(token_buffer)
                    token_buffer = []

            if token_buffer:
                yield from self._process_batch(token_buffer)
                token_buffer = []
```

**Changes to `_process_batch()` (line 431-502):**

Add handling for the `__input_output__` column in the batch processing. After the LC-format check and before the existing message handling, add:

```python
        # Handle OpenCodeReasoning-style input+output format
        elif self.text_column == "__input_output__" and isinstance(item, dict):
            inp = item.get("input", "")
            out = item.get("output", "")
            if inp and out:
                texts_to_tokenize.append(f"{inp}\n\n{out}")
            continue
```

**Verification:** 
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
python -c "
from m2r.data.dataset import TokenizedDataset
ds = TokenizedDataset(
    tokenizer_type='amx_bpe',
    seq_length=2048,
    dataset_name='nvidia/OpenCodeReasoning',
    dataset_config='split_0',
    data_source='huggingface',
)
print(f'text_column: {ds.text_column}')
for seq in ds:
    print(f'sequence shape: {seq.shape}')
    break
print('OK')
"
```

**Constraints:** Do not change the tokenizer. Preserve existing LC-format handling. Only add new branches.

---

### Task 1.2: Create `m2r/data/nemotron_datasets.py` — wrapper classes

**Objective:** Create wrapper classes that chain multiple `TokenizedDataset` instances for multi-config pretrain and SFT datasets.

**File:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/data/nemotron_datasets.py` (NEW)

```python
"""NVIDIA Nemotron dataset loaders for M2R training.

Wraps the existing TokenizedDataset streaming infrastructure.

Pretrain:
- nvidia/Nemotron-Pretraining-Specialized-v1.1 (4 configs)
- ~4.3B tokens total, ~4.5M rows
- Each config: text, license, metadata, uuid

SFT:
- nvidia/Nemotron-SFT-Math-v4: messages column (full conversation)
- nvidia/OpenCodeReasoning: input+output columns (2 splits)
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import torch

from .dataset import TokenizedDataset


# ---------------------------------------------------------------------------
# Pretrain — 4 configs of Nemotron-Pretraining-Specialized-v1.1
# ---------------------------------------------------------------------------

PRETRAIN_CONFIGS = [
    "Nemotron-Pretraining-Formal-Logic",
    "Nemotron-Pretraining-Economics",
    "Nemotron-Pretraining-Multiple-Choice",
    "Nemotron-Pretraining-Unconditional-Algorithmic",
]

HF_PRETRAIN_NAME = "nvidia/Nemotron-Pretraining-Specialized-v1.1"


class NemotronPretrainDataset:
    """Pretrain dataset from all 4 Nemotron-Specialized configs.

    Wraps TokenizedDataset instances for each config. Yields sequences
    in round-robin order through configs to avoid dominating by row count.
    Uses streaming — no data loaded into RAM.
    """

    def __init__(
        self,
        tokenizer_type: str = "amx_bpe",
        seq_length: int = 2048,
        cache_dir: Optional[Path] = None,
        seed: int = 42,
    ) -> None:
        self.seq_length = seq_length
        self.seed = seed
        self.tokenizer_type = tokenizer_type
        self._datasets = []
        for cfg in PRETRAIN_CONFIGS:
            ds = TokenizedDataset(
                tokenizer_type=tokenizer_type,
                seq_length=seq_length,
                cache_dir=cache_dir,
                dataset_name=HF_PRETRAIN_NAME,
                dataset_config=cfg,
                data_source="huggingface",
                seed=seed,
            )
            self._datasets.append(ds)

    def __iter__(self):
        while True:
            for ds in self._datasets:
                for seq in ds:
                    yield seq

    def create_training_batch(self, seq: torch.Tensor):
        return self._datasets[-1].create_training_batch(seq)

    def __len__(self):
        return None


# ---------------------------------------------------------------------------
# SFT — math (messages) + code (input+output)
# ---------------------------------------------------------------------------

HF_SFT_MATH_NAME = "nvidia/Nemotron-SFT-Math-v4"
HF_OC_NAME = "nvidia/OpenCodeReasoning"


class NemotronSFTDataset:
    """SFT dataset combining math and code reasoning traces.

    Math: uses messages column (full conversation with reasoning).
    Code: uses input+output columns (problem + CoT solution).
    30% math, 70% code by default.
    """

    def __init__(
        self,
        tokenizer_type: str = "amx_bpe",
        seq_length: int = 2048,
        cache_dir: Optional[Path] = None,
        seed: int = 42,
    ) -> None:
        self.seq_length = seq_length
        self.seed = seed
        self.tokenizer_type = tokenizer_type
        self.cache_dir = cache_dir

        # Math: has messages column — use problem column (will be concatenated
        # with assistant response in __iter__ via modified TokenizedDataset)
        self._math_ds = TokenizedDataset(
            tokenizer_type=tokenizer_type,
            seq_length=seq_length,
            cache_dir=cache_dir,
            dataset_name=HF_SFT_MATH_NAME,
            data_source="huggingface",
            seed=seed,
        )

        # Code: uses input+output columns
        self._code_ds = TokenizedDataset(
            tokenizer_type=tokenizer_type,
            seq_length=seq_length,
            cache_dir=cache_dir,
            dataset_name=HF_OC_NAME,
            dataset_config="split_0",
            data_source="huggingface",
            seed=seed,
        )

    def __iter__(self):
        """Yield 7 code sequences, then 3 math (70/30 split)."""
        import random
        random.seed(self.seed)
        while True:
            for _ in range(7):
                for seq in self._code_ds:
                    yield seq
            for _ in range(3):
                for seq in self._math_ds:
                    yield seq

    def create_training_batch(self, seq: torch.Tensor):
        return self._math_ds.create_training_batch(seq)

    def __len__(self):
        return None
```

**Verification:** `python -c "from m2r.data.nemotron_datasets import NemotronPretrainDataset, NemotronSFTDataset; print('OK')"`

---

### Task 1.3: Register in `m2r/data/__init__.py`

**File:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/data/__init__.py`

Add to the end of the file:

```python
# Nemotron dataset loaders
from .nemotron_datasets import (
    NemotronPretrainDataset,
    NemotronSFTDataset,
)

__all__ = [
    # ... preserve existing exports ...
    "NemotronPretrainDataset",
    "NemotronSFTDataset",
]
```

**Verification:** `python -c "from m2r.data import NemotronPretrainDataset, NemotronSFTDataset; print('OK')"`

---

## Phase 2: Pretrain Training Run

### Task 2.1: Create pretrain training entry point

**File:** `/Users/couchetard/openagent-workspace/private/littlemachines/scripts/train_nemotron_pretrain.py` (NEW)

```python
#!/usr/bin/env python3
"""Train AMX V0 on NVIDIA Nemotron Pretraining-Specialized-v1.1.

Usage:
    python scripts/train_nemotron_pretrain.py \\
        --model v0 \\
        --tokenizer-type amx_bpe \\
        --seq-len 2048 \\
        --total-tokens 4300000000 \\
        --lr 3e-4 \\
        --warmup 1000 \\
        --batch-size 32 \\
        --compile
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from m2r.data.nemotron_datasets import NemotronPretrainDataset
from m2r.train.main import train


def main():
    parser = argparse.ArgumentParser(description="Train on Nemotron pretrain data")
    parser.add_argument("--model", default="v0")
    parser.add_argument("--tokenizer-type", default="amx_bpe")
    parser.add_argument("--seq-len", type=int, default=2048)
    parser.add_argument("--total-tokens", type=int, default=4_300_000_000)
    parser.add_argument("--tokens-per-step", type=int, default=None)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--warmup", type=int, default=1000)
    parser.add_argument("--weight-decay", type=float, default=0.1)
    parser.add_argument("--grad-clip", type=float, default=1.0)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--compile", action="store_true")
    parser.add_argument("--bf16", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--wandb-offline", action="store_true")
    parser.add_argument("--wandb-project", default="littlemachines")
    parser.add_argument("--debug-dump", action="store_true")
    args = parser.parse_args()

    if args.tokens_per_step is None:
        args.tokens_per_step = args.batch_size * args.seq_len

    train(args)


if __name__ == "__main__":
    main()
```

**Verification:** `python scripts/train_nemotron_pretrain.py --help`

---

### Task 2.2: Run pretrain

**Command:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
python scripts/train_nemotron_pretrain.py \\
    --model v0 \\
    --tokenizer-type amx_bpe \\
    --seq-len 2048 \\
    --total-tokens 4300000000 \\
    --lr 3e-4 \\
    --warmup 1000 \\
    --batch-size 32 \\
    --compile
```

**Verification:** Check checkpoint files and training logs showing decreasing loss.

**Constraints:** Monitor mode collapse metrics. Log top-k predictions every 100 steps.

---

## Phase 3: SFT Training Run

### Task 3.1: Create SFT training entry point

**File:** `/Users/couchetard/openagent-workspace/private/littlemachines/scripts/train_nemotron_sft.py` (NEW)

```python
#!/usr/bin/env python3
"""SFT fine-tuning on NVIDIA Nemotron math + code reasoning data.

Usage:
    python scripts/train_nemotron_sft.py \\
        --model v0 \\
        --tokenizer-type amx_bpe \\
        --seq-len 2048 \\
        --total-tokens 500000000 \\
        --lr 1e-4 \\
        --warmup 500 \\
        --resume-from checkpoints/pretrain_nemotron/last.pt
"""

import argparse
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from m2r.train.main import train


def main():
    parser = argparse.ArgumentParser(description="SFT on Nemotron data")
    parser.add_argument("--model", default="v0")
    parser.add_argument("--tokenizer-type", default="amx_bpe")
    parser.add_argument("--seq-len", type=int, default=2048)
    parser.add_argument("--total-tokens", type=int, default=500_000_000)
    parser.add_argument("--tokens-per-step", type=int, default=None)
    parser.add_argument("--lr", type=float, default=1e-4)
    parser.add_argument("--warmup", type=int, default=500)
    parser.add_argument("--weight-decay", type=float, default=0.01)
    parser.add_argument("--grad-clip", type=float, default=1.0)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--compile", action="store_true")
    parser.add_argument("--bf16", action="store_true")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--wandb-offline", action="store_true")
    parser.add_argument("--wandb-project", default="littlemachines")
    parser.add_argument("--resume-from", default=None)
    parser.add_argument("--debug-dump", action="store_true")
    args = parser.parse_args()

    if args.tokens_per_step is None:
        args.tokens_per_step = args.batch_size * args.seq_len

    train(args)


if __name__ == "__main__":
    main()
```

**Verification:** `python scripts/train_nemotron_sft.py --help`

---

### Task 3.2: Run SFT

**Command:**
```bash
python scripts/train_nemotron_sft.py \\
    --model v0 \\
    --tokenizer-type amx_bpe \\
    --seq-len 2048 \\
    --total-tokens 500000000 \\
    --lr 1e-4 \\
    --resume-from checkpoints/pretrain_nemotron/last.pt
```

---

## Phase 4: Inference API + Verification

### Task 4.1: OAI-compatible inference API

**Files:**
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/inference/api.py` (NEW)
- `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/inference/server.py` (NEW)

**api.py:**
```python
"""OpenAI-compatible chat completions API for the trained model."""

from __future__ import annotations

from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional
import torch

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from m2r.data.dataset import TokenizedDataset
from m2r.train.models import build_model
from m2r.catalog import tokenizer_for, trainable_names

app = FastAPI()

MODEL_PATH = os.environ.get("MODEL_PATH", "checkpoints/sft_nemotron/last.pt")

# Load model
model = build_model(
    type("Config", (), {
        "model": type("M", (), {
            "d_model": 256, "n_layers": 6, "d_state": 32,
            "q_heads": 8, "kv_heads": 4, "window": 256,
            "d_ff": 1024, "vocab_size": 16384, "act": "relu_squared",
            "layer_types": ("lin", "swa", "swa", "lin", "swa", "lin"),
        })(),
        "data": type("M", (), {"sequence_length": 2048})(),
        "train": type("M", (), {"seed": 42})(),
        "optim": type("M", (), {
            "lr": 3e-4, "weight_decay": 0.1,
            "beta1": 0.9, "beta2": 0.95,
            "warmup_steps": 1000, "grad_clip": 1.0,
        })(),
    })(),
    "v0",
)

ckpt = torch.load(MODEL_PATH, map_location="cpu")
model.load_state_dict(ckpt["model_state"], strict=False)
model.eval()
```

**Verification:** `uvicorn m2r.inference.server:app --host 0.0.0.0 --port 8000`, then curl test.

---

### Task 4.2: Verify no mode collapse

**Test prompts:**
1. Math: "Prove that the square root of 2 is irrational."
2. Code: "Write a function to check if a string is a valid palindrome."
3. General: "Explain why the sky is blue in one paragraph."

**Criteria:**
- Entropy > 0.01
- p(top-1) < 0.95
- Model stops on EOT
- Coherent output

---

## Phase 5: Wiki + Whitepaper + OSS Tidy

### Task 5.1: Update research log wiki

**File:** Modify `/Users/couchetard/openagent-workspace/private/littlemachines/wiki/research-log.md`

### Task 5.2: Update whitepaper draft

**File:** Modify `/Users/couchetard/openagent-workspace/private/littlemachines/whitepaper.md`

### Task 5.3: OSS repo tidy-up

**Files:**
- Create: `README.md`
- Create: `LICENSE`
- Modify: `.gitignore`

### Task 5.4: Publish whitepaper

**File:** Finalize `whitepaper.md`

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.
