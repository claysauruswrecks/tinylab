"""Training session dataclass for M2R.

Groups the 23 arguments passed to training_loop() into a single
frozen dataclass, making the function signature clean and the
training configuration easy to pass around.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import torch

from ..config import Config


@dataclass(frozen=True)
class TrainingSession:
    """Immutable container for all training_loop() parameters.

    Fields match the original 23-argument signature of
    ``training_loop()`` (``use_amp`` is derived from
    ``amp_dtype is not None``).
    """

    # Core objects
    model: torch.nn.Module
    optimizer: torch.optim.Optimizer
    scheduler: Any
    dataset: Any  # TokenizedDataset | NemotronPretrainDataset | NemotronSFTDataset | MixedDataset
    config: Config
    args: Any
    device: torch.device
    run: Any

    # Training bookkeeping
    stored: int
    trainable: int
    total_steps: int
    effective_log_every: int

    # Reasoning-mode settings
    reasoning_mode: bool
    reasoning_log_every: int
    reinforce_baseline_value: float | None
    reinforce_ema_alpha: float | None

    # Precision / checkpointing
    amp_dtype: torch.dtype | None  # None when use_amp is False
    use_cp: bool

    # Run identifiers
    ckpt_slug: str
    run_name: str

    # Model metadata
    model_kwargs: dict[str, Any]
    model_vocab_entropy: float
    train_start: float

    # Resume state (for multi-stage pipeline)
    resume_step: int = 0
    resume_tokens_seen: int = 0

    @property
    def use_amp(self) -> bool:
        """True when mixed precision is enabled."""
        return self.amp_dtype is not None
