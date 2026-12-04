"""MixedDataset: mix multiple Nemotron datasets by token budget."""

from __future__ import annotations

import random
from pathlib import Path
from collections.abc import Iterator

from tinylab.data.nemotron_datasets import NemotronPretrainDataset, NemotronSFTDataset
from tinylab.data.datasets_config import get_dataset_config
from tinylab.config import DatasetEntry


def _build_dataset(entry: DatasetEntry, **kwargs) -> NemotronPretrainDataset | NemotronSFTDataset:
    """Build a single dataset from a DatasetEntry.

    Uses get_dataset_config to resolve the dataset_config value, then
    creates the appropriate dataset class.
    """
    tokenizer_type = kwargs.pop("tokenizer_type", "unicode")
    seq_length = kwargs.pop("seq_length", kwargs.pop("seq_len", 2048))
    cache_dir = kwargs.pop("cache_dir", None)
    seed = kwargs.pop("seed", 42)
    vocab_size = kwargs.pop("vocab_size", 16384)

    resolved = get_dataset_config(entry.key)
    if resolved is None:
        raise ValueError(
            f"Unknown dataset key {entry.key!r} in DatasetEntry. "
            f"Check spelling against tinylab/data/datasets.yaml."
        )
    dataset_config = resolved.get("dataset_config", entry.key)

    if entry.key.startswith("nemotron-sft-"):
        # SFT datasets do not accept dataset_config
        return NemotronSFTDataset(
            tokenizer_type=tokenizer_type,
            seq_length=seq_length,
            cache_dir=cache_dir,
            seed=seed,
            vocab_size=vocab_size,
        )
    else:
        # Pretrain datasets require dataset_config
        return NemotronPretrainDataset(
            tokenizer_type=tokenizer_type,
            seq_length=seq_length,
            cache_dir=cache_dir,
            seed=seed,
            vocab_size=vocab_size,
            dataset_config=dataset_config,
        )


class MixedDataset:
    """Wrap multiple datasets for token-budget-based mixing.

    Each DatasetEntry specifies:
        key: Dataset identifier (matches datasets.yaml)
        tokens: Token budget (0 = use stage total_tokens / num_datasets)
        mix: Intra-epoch mixing ratio (default 1.0 = equal)

    The wrapper yields sequences from the mixed datasets, respecting
    the total token budget.

    Usage:
        datasets = [
            DatasetEntry(key="nemotron-pretrain-formal-logic", tokens=2_147_483_648),
            DatasetEntry(key="nemotron-pretrain-economics", tokens=2_147_483_648),
        ]
        mixed = MixedDataset(datasets, seed=42, seq_length=8192)
        for seq in mixed:
            # train on seq
            pass
    """

    def __init__(
        self,
        entries: list[DatasetEntry],
        seed: int = 42,
        seq_length: int = 16384,
        tokenizer_type: str = "unicode",
        vocab_size: int = 16384,
        **kwargs,
    ):
        if not entries:
            raise ValueError("MixedDataset requires at least one DatasetEntry")
        self.entries = entries
        self.seed = seed
        self.seq_length = seq_length
        self.tokenizer_type = tokenizer_type
        self.vocab_size = vocab_size
        self._datasets = []
        self._token_budgets: list[int] = []
        self._build()

    def _build(self):
        """Build datasets and compute token budgets."""
        # Build each dataset
        for entry in self.entries:
            ds = _build_dataset(
                entry,
                seq_length=self.seq_length,
                seed=self.seed,
                tokenizer_type=self.tokenizer_type,
                vocab_size=self.vocab_size,
            )
            self._datasets.append(ds)

        # Compute token budgets
        total_entries = len(self.entries)
        num_explicit = sum(1 for e in self.entries if e.tokens > 0)

        if num_explicit == total_entries:
            # All entries have explicit budgets
            self._token_budgets = [e.tokens for e in self.entries]
        elif num_explicit > 0:
            # Some explicit, some not — use explicit, fill rest with max
            max_explicit = max(e.tokens for e in self.entries if e.tokens > 0)
            self._token_budgets = [
                e.tokens if e.tokens > 0 else max_explicit
                for e in self.entries
            ]
        else:
            # No explicit budgets; equal share
            per_dataset = 1_000_000_000  # 1B default per dataset
            self._token_budgets = [per_dataset] * total_entries

    @property
    def num_samples(self):
        """Approximate total samples across all datasets."""
        total = 0
        for ds in self._datasets:
            try:
                total += ds.num_samples
            except (AttributeError, TypeError):
                pass
        return total if total > 0 else None

    @property
    def num_rows(self):
        """Total rows across all underlying datasets."""
        total = 0
        for ds in self._datasets:
            try:
                total += ds.num_rows
            except (AttributeError, TypeError):
                pass
        return total if total > 0 else 0

    @property
    def tokenizer(self):
        """Return the tokenizer from the first underlying dataset."""
        return self._datasets[0].tokenizer

    def __iter__(self) -> Iterator[tuple[list[int], list[int]]]:
        """Yield (input_ids, label_ids) tuples from mixed datasets.

        Iterates over each dataset in order, yielding sequences until
        each dataset's token budget is reached.
        """
        rng = random.Random(self.seed)
        # Create per-dataset iterators
        iters = [iter(ds) for ds in self._datasets]

        # Track tokens consumed per dataset
        tokens_consumed = [0] * len(self.entries)

        # Round-robin through datasets, stopping when all budgets are met
        while True:
            all_done = True
            for i, (entry, it) in enumerate(zip(self.entries, iters)):
                budget = self._token_budgets[i]
                if budget <= 0 or tokens_consumed[i] < budget:
                    all_done = False
                    try:
                        for seq in it:
                            tokens_consumed[i] += len(seq["input_ids"])
                            yield seq
                            if budget > 0 and tokens_consumed[i] >= budget:
                                break
                    except StopIteration:
                        # Dataset exhausted before budget met; wrap around
                        iters[i] = iter(self._datasets[i])
                        it = iters[i]
            if all_done:
                break

    def __len__(self):
        return None  # Infinite / budget-based
