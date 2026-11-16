# YAML-driven multi-dataset training pipeline

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Let the YAML experiment config declare which datasets to include, in what order, and with what mixing ratios — replacing the hardcoded `dataset_map` and single-dataset-per-stage model.

**Architecture:** Add a `datasets` section to the YAML experiment config. Each entry declares a dataset key (matching `datasets.yaml`), a `tokens` budget, and an optional `mix` ratio for intra-epoch mixing. The pipeline builder reads this section and constructs a `MixedDataset` wrapper that cycles through the listed datasets, respecting token budgets and mixing ratios. The existing single-dataset path remains unchanged as a fallback.

**Model config:** Rename `composition-d128-l3-r3-w128.yaml` → `composition-d256-l3-r3-w128.yaml`. Change `d_model: 128 → 256`, `d_head: 64 → 128`. Keep `window: 128`, `q_heads: 2`, `n_layers: 3`.

**Dataset resolution:** Multi-dataset mode uses `datasets.yaml` (`get_dataset_config`) for dataset construction. Legacy single-dataset mode keeps the hardcoded `dataset_map` in `_train_pipeline()` for backward compatibility with existing YAML configs. `NemotronPretrainDataset` requires `dataset_config` param; `NemotronSFTDataset` does not accept it.

**Known bug (multi-dataset repeat):** The current pipeline has a bug where a stage can repeat the first dataset (formal-logic) instead of advancing to the next (economics). Root cause: the top-level `data:` section in the YAML sets `data_source: local` but no `data_file`. In `_train_stage()`, the first condition checks `config.data.data_source == "local" and config.data.data_file` — this is `False` because `data_file` is empty, so it falls through to the `is_nemotron_pretrain` branch. The `dataset_map` in `_train_pipeline()` sets `data_source` to `"huggingface"` and `dataset_name`/`dataset_config` correctly. However, if `dataset_key` is missing from `dataset_map`, the default `dataset_config` (`"Nemotron-Pretraining-Formal-Logic"`) is used. Fix: replace hardcoded `dataset_map` with `datasets.yaml` via `get_dataset_config()`.

**Tech Stack:** Python, PyYAML, existing `tinylab/data/datasets.yaml` and `nemotron_datasets.py`.

**Status:** PENDING

**Plan slug:** `2026-11-16_100000-multi-dataset-yaml-pipeline`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

**Code root:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab`

**Parent plan:** none

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 0.1 Rename config d128→d256, update Makefile | done | |
| 0.2 Fix data_source: local bug in YAML config | pending | |
| 1.1 Add datasets config to DataConfig | pending | |
| 1.2 Create MixedDataset wrapper | pending | |
| 1.3 Wire pipeline builder to YAML datasets section | pending |
| 1.4 Update _train_stage to use MixedDataset | pending | |
| 2 Refactor review | pending | |
| 2.1 Refactor implementation | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/[PLAN_SLUG]_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Implementation

### Task 1.1: Add datasets config to DataConfig

**Objective:** Extend `DataConfig` in `config.py` with a `datasets` field that holds a list of dataset entries, each with a `key`, `tokens`, and optional `mix` ratio.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/config.py`

**Code (complete, copy-paste):**

```python
# Add after the DataConfig class (around line 489, before OptimConfig):

@dataclass(init=False)
class DatasetEntry(BaseModel):
    """One dataset in a multi-dataset pipeline.

    Parameters:
        key: Short name matching a key in datasets.yaml (e.g. "nemotron-sft-math-v4").
        tokens: Token budget for this dataset in the stage (overrides stage total_tokens).
        mix: Intra-epoch mixing ratio (default 1.0 = equal with other datasets).
             When multiple datasets share the stage, each dataset's share is
             mix / sum(all mix). Set mix=0 to disable.
        weight_decay: Optional per-dataset weight decay override.
        lr: Optional per-dataset learning rate override.
    """
    model_config = ConfigDict(frozen=True, from_attributes=True)
    key: str = "nemotron-pretrain-formal-logic"
    tokens: int = 0  # 0 = use stage total_tokens divided equally
    mix: float = 1.0
    weight_decay: float | None = None
    lr: float | None = None


@dataclass(init=False)
class DataConfig(BaseModel):
    """Data loading configuration."""

    model_config = ConfigDict(frozen=True, from_attributes=True)
    sequence_length: int = 16384
    seq_len_cap: int | None = None
    num_epochs: int | None = None
    tokenizer: str = "nvidia/NVIDIA-Nemotron-Nano-9B-v2"
    dataset_name: str = "nvidia/Nemotron-Pretraining-Specialized-v1.1"
    dataset_config: str = "Nemotron-Pretraining-Formal-Logic"
    data_source: str = "huggingface"
    data_file: str = ""
    # New: multi-dataset pipeline support
    datasets: list[DatasetEntry] = field(default_factory=list)
```

**Verification:** `cd /Users/couchetard/openagent-workspace/private/tinylab && python -c "from tinylab.config import DataConfig, DatasetEntry; dc = DataConfig(datasets=[DatasetEntry(key='nemotron-sft-math-v4', tokens=10_000_000, mix=2.0)]); print(dc.datasets[0].key, dc.datasets[0].tokens)"` — expected output: `nemotron-sft-math-v4 10000000`

**Constraints:** Do not change any existing field defaults. The `datasets` list is empty by default so single-dataset training is unaffected.

---

### Task 1.2: Create MixedDataset wrapper

**Objective:** Build a `MixedDataset` class in `tinylab/data/mixed_dataset.py` that wraps multiple dataset instances, cycles through them in order, and respects per-dataset token budgets and mixing ratios.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/data/mixed_dataset.py`

**Code (complete, copy-paste):**

```python
"""Mixed dataset wrapper for multi-dataset training.

Cycles through multiple dataset instances, respecting per-dataset token
budgets and mixing ratios defined in the YAML pipeline config.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Any, Iterator, Optional

import torch

from .config import DatasetEntry
from .dataset import TokenizedDataset
from .nemotron_datasets import (
    NemotronPretrainDataset,
    NemotronSFTDataset,
    is_nemotron_pretrain,
    is_nemotron_sft,
)
from .datasets_config import get_dataset_config


@dataclass
class _DatasetHandle:
    """Internal handle for one dataset in the mix."""
    entry: DatasetEntry
    dataset: Any  # TokenizedDataset, NemotronPretrainDataset, or NemotronSFTDataset
    tokens_consumed: int = 0
    epoch: int = 0


class MixedDataset:
    """Yield sequences from multiple datasets with mixing control.

    Each epoch, datasets are visited in the order declared in the config.
    Within each dataset, sequences are yielded until the token budget is
    reached (tokens_per_dataset = min(tokens_budget, stage_total_tokens * share)).

    Mixing ratio (``mix``) controls the relative share of the total token
    budget. A dataset with mix=2.0 gets twice as many tokens as one with
    mix=1.0.

    Parameters:
        entries: List of DatasetEntry from the YAML config.
        tokenizer_type: Passed to underlying dataset constructors.
        seq_length: Passed to underlying dataset constructors.
        seed: Passed to underlying dataset constructors.
        vocab_size: Passed to underlying dataset constructors.
        cache_dir: Passed to underlying dataset constructors.
        stage_total_tokens: Total token budget for the stage. Used to
            cap per-dataset allocation when entry.tokens=0.

    Yields:
        torch.Tensor of shape [seq_length].
    """

    def __init__(
        self,
        entries: list[DatasetEntry],
        tokenizer_type: str = "unicode",
        seq_length: int = 16384,
        cache_dir: Optional[Any] = None,
        seed: int = 0,
        vocab_size: int = 16384,
        stage_total_tokens: int = 0,
    ) -> None:
        if not entries:
            raise ValueError("MixedDataset requires at least one DatasetEntry")

        self.entries = entries
        self.seq_length = seq_length
        self.seed = seed
        self.stage_total_tokens = stage_total_tokens
        self.tokenizer_type = tokenizer_type
        self.vocab_size = vocab_size
        self.cache_dir = cache_dir

        # Build dataset handles
        self._handles: list[_DatasetHandle] = []
        for entry in entries:
            ds = self._build_dataset(entry, tokenizer_type, seq_length, cache_dir, seed, vocab_size)
            self._handles.append(_DatasetHandle(entry=entry, dataset=ds))

        # Compute mixing weights
        total_mix = sum(h.entry.mix for h in self._handles)
        if total_mix <= 0:
            raise ValueError("All dataset mix ratios are zero or negative")
        self._weights = [h.entry.mix / total_mix for h in self._handles]

        # Compute per-dataset token budgets
        self._token_budgets: list[int] = []
        for h, w in zip(self._handles, self._weights):
            if h.entry.tokens > 0:
                self._token_budgets.append(h.entry.tokens)
            elif stage_total_tokens > 0:
                self._token_budgets.append(int(stage_total_tokens * w))
            else:
                self._token_budgets.append(0)  # unlimited

    @staticmethod
    def _build_dataset(entry: DatasetEntry, tokenizer_type, seq_length, cache_dir, seed, vocab_size):
        """Create the appropriate dataset class from a dataset key."""
        cfg = get_dataset_config(entry.key)
        if cfg is None:
            raise ValueError(f"Unknown dataset key {entry.key!r}. Not found in datasets.yaml.")

        source = cfg.get("source", "huggingface")

        if source == "local":
            return TokenizedDataset(
                seq_length=seq_length,
                vocab_size=vocab_size,
                tokenizer_type=tokenizer_type,
                data_source="local",
                data_file=entry.key,  # use key as file path for local
            )
        elif source == "arithmetic":
            return TokenizedDataset(
                seq_length=seq_length,
                vocab_size=vocab_size,
                tokenizer_type=tokenizer_type,
                data_source="arithmetic",
            )
        elif is_nemotron_pretrain(cfg.get("source", "")):
            return NemotronPretrainDataset(
                tokenizer_type=tokenizer_type,
                seq_length=seq_length,
                cache_dir=cache_dir,
                seed=seed,
                vocab_size=vocab_size,
                dataset_config=cfg.get("dataset_config"),
            )
        elif is_nemotron_sft(cfg.get("source", "")):
            return NemotronSFTDataset(
                tokenizer_type=tokenizer_type,
                seq_length=seq_length,
                cache_dir=cache_dir,
                seed=seed,
                vocab_size=vocab_size,
            )
        else:
            # Generic HF dataset via TokenizedDataset
            return TokenizedDataset(
                seq_length=seq_length,
                vocab_size=vocab_size,
                tokenizer_type=tokenizer_type,
                dataset_name=cfg.get("source", ""),
                dataset_config=cfg.get("dataset_config"),
                data_source="huggingface",
                seed=seed,
            )

    def __iter__(self) -> Iterator[torch.Tensor]:
        """Yield sequences from datasets in round-robin order.

        Each epoch, visit datasets in declaration order. For each dataset,
        yield sequences until the token budget is reached, then move to
        the next dataset. After all datasets are exhausted, start a new epoch.
        """
        rng = random.Random(self.seed)

        # Shuffle dataset order each epoch for variety (configurable)
        while True:
            order = list(range(len(self._handles)))
            rng.shuffle(order)
            for idx in order:
                handle = self._handles[idx]
                budget = self._token_budgets[idx]
                if budget > 0:
                    # Yield until token budget reached
                    tokens_yielded = 0
                    for seq in handle.dataset:
                        tokens_yielded += self.seq_length
                        yield seq
                        if tokens_yielded >= budget:
                            break
                    handle.tokens_consumed += tokens_yielded
                    handle.epoch += 1
                else:
                    # Unlimited: yield forever
                    for seq in handle.dataset:
                        yield seq
            # Log epoch progress
            total_consumed = sum(h.tokens_consumed for h in self._handles)
            print(f"  Epoch {self._handles[0].epoch} complete: {total_consumed:,} tokens consumed")

    def create_training_batch(self, seq: torch.Tensor):
        """Delegate to the first dataset's batch creator."""
        return self._handles[0].dataset.create_training_batch(seq)

    @property
    def num_samples(self) -> Optional[int]:
        """Approximate total samples across all datasets."""
        total = 0
        for h in self._handles:
            try:
                total += h.dataset.num_samples
            except (AttributeError, TypeError):
                pass
        return total if total > 0 else None

    @property
    def tokenizer(self):
        """Return the tokenizer from the first underlying dataset."""
        return self._handles[0].dataset.tokenizer
```

**Verification:** `cd /Users/couchetard/openagent-workspace/private/tinylab && python -c "from tinylab.data.config import DataConfig, DatasetEntry; from tinylab.data.mixed_dataset import MixedDataset; print('MixedDataset imported OK')"` — expected: `MixedDataset imported OK`

**Constraints:** Do not modify `nemotron_datasets.py` or `dataset.py` in this task. The MixedDataset is a pure wrapper.

---

### Task 1.3: Wire pipeline builder to YAML datasets section

**Objective:** Update `_train_pipeline()` in `main.py` to read the `datasets` section from the YAML config, build a `MixedDataset`, and pass it through to each stage. Also update `_apply_experiment_config()` to apply dataset-level overrides.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/main.py`

**Code (complete, copy-paste):**

Changes to imports (add after line 29):
```python
from ..data.mixed_dataset import MixedDataset
from ..data.config import DatasetEntry
```

Change to `_train_pipeline()` (replace lines 570-667 with):
```python
def _train_pipeline(args: argparse.Namespace) -> None:
    """Run a YAML experiment config's pipeline stages sequentially.

    Each pipeline stage gets its own W&B run, its own dataset (or MixedDataset),
    and resumes from the previous stage's checkpoint.

    If the YAML has a top-level 'datasets' section, builds a MixedDataset
    that cycles through all listed datasets. Otherwise falls back to the
    single-dataset path via the stage-level 'dataset' key.
    """
    import copy as copy_mod

    exp = _load_experiment_config(args.config)
    pipeline = exp.get("pipeline", [])
    if not pipeline:
        raise ValueError(f"YAML config '{args.config}' has no 'pipeline' section")

    # Check for multi-dataset config at top level
    multi_ds_entries = getattr(args, "_dataset_entries", None)
    if multi_ds_entries is None and "datasets" in exp:
        multi_ds_entries = [DatasetEntry(**d) for d in exp["datasets"]]

    config = Config()
    base_ckpt_dir = args.ckpt_dir if args.ckpt_dir else "checkpoints"
    ckpt_dir = Path(base_ckpt_dir)
    ckpt_dir.mkdir(parents=True, exist_ok=True)

    latest_ckpt = None
    overall_start = time.time()

    for stage_idx, stage in enumerate(pipeline):
        stage_name = stage.get("name", f"stage-{stage_idx}")
        dataset_key = stage.get("dataset", "")

        print("\n" + "=" * 80)
        print(f"  STAGE {stage_idx + 1}/{len(pipeline)}: {stage_name}")
        print(f"  Dataset: {dataset_key}")
        print("=" * 80)

        # Build a copy of args for this stage
        stage_args = copy_mod.copy(args)
        stage_config = Config()

        # Apply base YAML config (model/train/data sections)
        _apply_experiment_config(stage_args, stage_config, exp)

        # Apply stage-specific overrides
        if "total_tokens" in stage:
            object.__setattr__(stage_config.train, "total_tokens", stage["total_tokens"])
        if "lr" in stage:
            object.__setattr__(stage_config.optim, "lr", stage["lr"])
        if "warmup_steps" in stage:
            object.__setattr__(stage_config.optim, "warmup_steps", stage["warmup_steps"])
        if "weight_decay" in stage:
            object.__setattr__(stage_config.optim, "weight_decay", stage["weight_decay"])

        # Select datasets for this stage
        if multi_ds_entries:
            # Multi-dataset mode: use all entries (or filter by stage 'include' list)
            include = stage.get("include", None)
            if include:
                stage_entries = [e for e in multi_ds_entries if e.key in include]
            else:
                stage_entries = list(multi_ds_entries)

            if stage_entries:
                # Build MixedDataset
                stage_config.data.datasets = stage_entries
                stage_args._mixed_dataset_entries = stage_entries
                stage_args._stage_total_tokens = stage.get("total_tokens", 0)
            else:
                print(f"  WARNING: no matching datasets for include={include}, falling back to single")
                stage_args._mixed_dataset_entries = None
        elif dataset_key:
            # Legacy single-dataset mode via dataset key
            dataset_map = {
                "nemotron-pretrain-formal-logic": ("nvidia/Nemotron-Pretraining-Specialized-v1.1", "Nemotron-Pretraining-Formal-Logic"),
                "nemotron-pretrain-economics": ("nvidia/Nemotron-Pretraining-Specialized-v1.1", "Nemotron-Pretraining-Economics"),
                "nemotron-pretrain-multiple-choice": ("nvidia/Nemotron-Pretraining-Specialized-v1.1", "Nemotron-Pretraining-Multiple-Choice"),
                "nemotron-pretrain-unconditional-algorithmic": ("nvidia/Nemotron-Pretraining-Specialized-v1.1", "Nemotron-Pretraining-Unconditional-Algorithmic"),
                "nemotron-sft-math-v4": ("nvidia/Nemotron-SFT-Math-v4", None),
                "nemotron-sft-math-v4-opencode": ("nvidia/OpenCodeReasoning", None),
            }
            if dataset_key in dataset_map:
                hf_name, hf_config = dataset_map[dataset_key]
                object.__setattr__(stage_config.data, "data_source", "huggingface")
                object.__setattr__(stage_config.data, "dataset_name", hf_name)
                if hf_config:
                    object.__setattr__(stage_config.data, "dataset_config", hf_config)

        # Set W&B run name for this stage
        utc_ts = datetime.now().strftime("%Y%m%d_%H%M")
        stage_args.wandb_run_name = f"{stage_name}_{utc_ts}"
        if args.wandb_project:
            stage_args.wandb_project = args.wandb_project

        # Set resume checkpoint for stages after the first
        if latest_ckpt is not None:
            stage_args.resume_from = str(latest_ckpt)

        # Execute this stage
        _train_stage(stage_args, stage_config)

        # Find the latest checkpoint for the next stage
        ckpt_files = sorted(ckpt_dir.glob(f"ckpt_composition__*__step*.pt"), key=lambda p: p.stat().st_mtime)
        final_ckpts = sorted(ckpt_dir.glob("final_composition__*.pt"), key=lambda p: p.stat().st_mtime)
        if final_ckpts:
            latest_ckpt = final_ckpts[-1]
        elif ckpt_files:
            latest_ckpt = ckpt_files[-1]
        else:
            all_ckpts = sorted(ckpt_dir.glob("*.pt"), key=lambda p: p.stat().st_mtime)
            if all_ckpts:
                latest_ckpt = all_ckpts[-1]

        print(f"\n  Stage {stage_name} complete. Checkpoint: {latest_ckpt}")

    total_elapsed = time.time() - overall_start
    print("\n" + "=" * 80)
    print(f"  PIPELINE COMPLETE — {len(pipeline)} stages in {total_elapsed:.0f}s")
    print(f"  Final checkpoint: {latest_ckpt}")
    print("=" * 80)
```

**Verification:** The file must parse cleanly. `cd /Users/couchetard/openagent-workspace/private/tinylab && python -c "from tinylab.train.main import _train_pipeline; print('OK')"` — expected: `OK`

**Constraints:** Do not change the single-dataset path — it must still work when no `datasets` section exists in the YAML. The `include` filter is optional; if omitted, all multi-dataset entries are used.

---

### Task 1.4: Update _train_stage to use MixedDataset

**Objective:** In `_train_stage()`, when `args._mixed_dataset_entries` is set, construct a `MixedDataset` instead of the single-dataset path.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/main.py`

**Code (complete, copy-paste):**

Replace the entire "Phase 3: Dataset" block in `_train_stage()` (lines 714-753) with:

```python
    # Dataset
    print("Phase 3: Dataset")
    # Check for multi-dataset mode
    mixed_entries = getattr(args, "_mixed_dataset_entries", None)
    if mixed_entries:
        print(f"  Building MixedDataset ({len(mixed_entries)} datasets)...")
        dataset = MixedDataset(
            entries=mixed_entries,
            tokenizer_type=args.tokenizer_type,
            seq_length=config.data.sequence_length,
            cache_dir=None,
            seed=config.train.seed,
            vocab_size=config.model.vocab_size,
            stage_total_tokens=getattr(args, "_stage_total_tokens", 0),
        )
        print(f"  Data source:  MixedDataset ({', '.join(e.key for e in mixed_entries)})")
    elif config.data.data_source == "local" and config.data.data_file:
        dataset = TokenizedDataset(
            seq_length=config.data.sequence_length,
            vocab_size=config.model.vocab_size,
            tokenizer_type=args.tokenizer_type,
            dataset_name=config.data.dataset_name,
            dataset_config=config.data.dataset_config,
            data_source=config.data.data_source,
            data_file=config.data.data_file,
        )
    elif is_nemotron_pretrain(config.data.dataset_name):
        dataset = NemotronPretrainDataset(
            tokenizer_type=args.tokenizer_type,
            seq_length=config.data.sequence_length,
            cache_dir=None,
            seed=config.train.seed,
            vocab_size=config.model.vocab_size,
            dataset_config=config.data.dataset_config,
        )
        print(f"  Data source:  Nemotron Pretrain (config={config.data.dataset_config})")
    elif is_nemotron_sft(config.data.dataset_name):
        dataset = NemotronSFTDataset(
            tokenizer_type=args.tokenizer_type,
            seq_length=config.data.sequence_length,
            cache_dir=None,
            seed=config.train.seed,
            vocab_size=config.model.vocab_size,
        )
    else:
        dataset = TokenizedDataset(
            seq_length=config.data.sequence_length,
            vocab_size=config.model.vocab_size,
            tokenizer_type=args.tokenizer_type,
            dataset_name=config.data.dataset_name,
            dataset_config=config.data.dataset_config,
            data_source=config.data.data_source,
            data_file=config.data.data_file,
        )
```

**Verification:** `cd /Users/couchetard/openagent-workspace/private/tinylab && python -c "from tinylab.train.main import _train_stage; print('OK')"` — expected: `OK`

**Constraints:** The mixed dataset check must come FIRST (before single-dataset checks) so it takes priority when enabled.

---

## Phase 2: Refactor Review

Dispatch a refactor review subagent. Re-read every modified file. Check for:
- Consistent naming (DatasetEntry, MixedDataset, _DatasetHandle)
- Edge cases handled (zero mix ratios, empty entries, missing dataset keys)
- Logging clarity in MixedDataset epoch output
- No unused imports
- Write `.hermes/plans/[PLAN_SLUG]_refactor_plan.md`

---

## Phase 2.1: Refactor Implementation

REQUIRED always. Re-read every modified file, apply residual nits, re-verify, write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.

**Example YAML config using the new feature:**

```yaml
model:
  type: composition
  d_model: 256
  n_layers: 6

train:
  total_tokens: 50_000_000
  lr: 3e-3
  warmup_steps: 200
  seed: 42

data:
  sequence_length: 16384
  tokenizer: nvidia/NVIDIA-Nemotron-Nano-9B-v2

datasets:
  - key: nemotron-sft-math-v4
    tokens: 15_000_000
    mix: 3
  - key: nemotron-pretrain-formal-logic
    tokens: 20_000_000
    mix: 5
  - key: nemotron-sft-math-v4-opencode
    tokens: 15_000_000
    mix: 2

pipeline:
  - name: stage-1-pretrain
    dataset: ""  # ignored when datasets: is present
    total_tokens: 50_000_000
    lr: 3e-3
    warmup_steps: 200
    weight_decay: 0.1
```

This config trains on 3 datasets in a single stage. Formal-Logic gets 50% of tokens, SFT-Math gets 30%, OpenCode gets 20%. The MixedDataset cycles through them in shuffled order each epoch, stopping each dataset when its token budget is reached.
