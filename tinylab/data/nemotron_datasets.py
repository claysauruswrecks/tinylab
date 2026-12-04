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

import random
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
    "Nemotron-Pretraining-Code-Concepts",
]

HF_PRETRAIN_NAME = "nvidia/Nemotron-Pretraining-Specialized-v1.1"

# Aliases recognized by auto-detection in main.py
_NEMOTRON_PRETRAIN_ALIASES = {
    "nvidia/Nemotron-Pretraining-Specialized-v1.1",
    "nvidia/Nemotron-Pretraining-Specialized",
}

_NEMOTRON_SFT_ALIASES = {
    "nvidia/Nemotron-SFT-Math-v4",
    "nvidia/Nemotron-SFT-Math",
    "nvidia/OpenCodeReasoning",
    "nvidia/OpenCodeReasoning-v1",
    "nvidia/Nemotron-Math-Proofs-v2",
    "nvidia/Nemotron-Math-Proofs-v3-RL",
    "nvidia/Nemotron-RL-math-OpenMathReasoning",
    "nvidia/Nemotron-RL-math-stack_overflow",
    "nvidia/Nemotron-RL-math-advanced_calculations",
    "nvidia/Nemotron-Math-HumanReasoning",
}


def is_nemotron_pretrain(dataset_name: str) -> bool:
    """Check if dataset_name matches a Nemotron pretrain dataset."""
    return dataset_name in _NEMOTRON_PRETRAIN_ALIASES


def is_nemotron_sft(dataset_name: str) -> bool:
    """Check if dataset_name matches a Nemotron SFT dataset."""
    return dataset_name in _NEMOTRON_SFT_ALIASES


class NemotronPretrainDataset:
    """Pretrain dataset from Nemotron-Specialized configs.

    When ``dataset_config`` is given, loads only that config (stage-isolated
    training).  When ``dataset_config`` is ``None``, loads all 4 configs and
    yields in round-robin order to mix data sources.

    Uses streaming — no data loaded into RAM.
    """

    def __init__(
        self,
        tokenizer_type: str = "unicode",
        seq_length: int = 2048,
        cache_dir: Optional[Path] = None,
        seed: int = 42,
        vocab_size: int = 16384,
        dataset_config: Optional[str] = None,
    ) -> None:
        self.seq_length = seq_length
        self.seed = seed
        self.tokenizer_type = tokenizer_type
        self.vocab_size = vocab_size
        self.dataset_config = dataset_config

        # Select which configs to load
        if dataset_config is not None:
            configs = [c for c in PRETRAIN_CONFIGS if c == dataset_config]
            if not configs:
                raise ValueError(
                    f"Unknown dataset_config {dataset_config!r}. "
                    f"Valid options: {PRETRAIN_CONFIGS}"
                )
        else:
            configs = PRETRAIN_CONFIGS

        self._datasets = []
        for cfg in configs:
            ds = TokenizedDataset(
                tokenizer_type=tokenizer_type,
                seq_length=seq_length,
                cache_dir=cache_dir,
                dataset_name=HF_PRETRAIN_NAME,
                dataset_config=cfg,
                data_source="huggingface",
                seed=seed,
                vocab_size=vocab_size,
            )
            self._datasets.append(ds)

    def __iter__(self):
        rng = random.Random(self.seed)
        while True:
            if len(self._datasets) == 1:
                # Single config: iterate through it repeatedly
                for seq in self._datasets[0]:
                    yield seq
            else:
                # Multiple configs: round-robin pick one dataset per batch
                for ds in self._datasets:
                    for seq in ds:
                        yield seq

    def create_training_batch(self, seq: torch.Tensor):
        return self._datasets[0].create_training_batch(seq)

    def __len__(self):
        return None

    @property
    def num_samples(self):
        """Approximate total samples across all configs (for num_epochs calc)."""
        total = 0
        for ds in self._datasets:
            try:
                total += ds.num_samples
            except (AttributeError, TypeError):
                pass
        return total if total > 0 else None

    @property
    def num_rows(self):
        """Total rows across all configs (for num_epochs calc)."""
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

    @property
    def _tokenizer_type(self):
        """Delegate tokenizer type to the underlying dataset."""
        return self._datasets[0]._tokenizer_type

    def _pua_safe_banned_tokens(self, vocab_size: int) -> set[int]:
        """Delegate PUA banned token lookup to the underlying dataset."""
        return self._datasets[0]._pua_safe_banned_tokens(vocab_size)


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
        tokenizer_type: str = "unicode",
        seq_length: int = 2048,
        cache_dir: Optional[Path] = None,
        seed: int = 42,
        vocab_size: int = 16384,
    ) -> None:
        self.seq_length = seq_length
        self.seed = seed
        self.tokenizer_type = tokenizer_type
        self.vocab_size = vocab_size
        self.cache_dir = cache_dir

        # Math: has messages column — use messages (full conversation with reasoning)
        self._math_ds = TokenizedDataset(
            tokenizer_type=tokenizer_type,
            seq_length=seq_length,
            cache_dir=cache_dir,
            dataset_name=HF_SFT_MATH_NAME,
            dataset_config=None,  # SFT-Math-v4 has no named configs, uses 'default'
            data_source="huggingface",
            seed=seed,
            vocab_size=vocab_size,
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
            vocab_size=vocab_size,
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

    @property
    def num_samples(self):
        """Approximate total samples across math + code (for num_epochs calc)."""
        try:
            return (self._math_ds.num_samples or 0) + (self._code_ds.num_samples or 0)
        except (AttributeError, TypeError):
            return None

    @property
    def num_rows(self):
        """Total rows across math + code (for num_epochs calc)."""
        try:
            return (self._math_ds.num_rows or 0) + (self._code_ds.num_rows or 0)
        except (AttributeError, TypeError):
            return 0

    @property
    def tokenizer(self):
        """Return the tokenizer from the math underlying dataset."""
        return self._math_ds.tokenizer

    @property
    def _tokenizer_type(self):
        """Delegate tokenizer type to the underlying dataset."""
        return self._math_ds._tokenizer_type

    def _pua_safe_banned_tokens(self, vocab_size: int) -> set[int]:
        """Delegate PUA banned token lookup to the underlying dataset."""
        return self._math_ds._pua_safe_banned_tokens(vocab_size)

    def create_neg_prob(
        self,
        vocab_size: int,
        sample_steps: int = 10000,
        power: float = 0.75,
        smoothing: float = 1.0,
        floor: int = 0,
    ) -> torch.Tensor:
        """Compute unigram proposal distribution from the underlying datasets.

        Delegates to the math dataset's create_neg_prob method since both
        underlying datasets are TokenizedDataset instances.
        """
        return self._math_ds.create_neg_prob(
            vocab_size=vocab_size,
            sample_steps=sample_steps,
            power=power,
            smoothing=smoothing,
            floor=floor,
        )
