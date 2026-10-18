"""Training method factory for M2R.

Creates trainer instances for non-standard training methods
(TPT, Quiet-STaR, GRPO, Critic-Free RL).
"""

from __future__ import annotations

from typing import Any

import torch

from m2r.training.trainers import (
    GRPOTrainer,
    TPTTrainer,
    QuietStarTrainer,
    CriticFreeRLTrainer,
)


def _make_trainer(
    training_method: str,
    model: torch.nn.Module,
    tokenizer: Any,
    num_traces_per_problem: int = 8,
    device: str = "cpu",
) -> Any:
    """Create the appropriate trainer based on training_method."""
    if training_method == "standard":
        return None  # Standard supervised training, no special trainer

    if training_method == "tpt":
        trainer = TPTTrainer(
            model=model,
            tokenizer=tokenizer,
            num_traces_per_problem=num_traces_per_problem,
        )
        trainer.dataset = None
        return trainer

    if training_method == "quiet-star":
        trainer = QuietStarTrainer(model=model, tokenizer=tokenizer, seed=42)
        trainer.dataset = None
        return trainer

    if training_method == "grpo":
        trainer = GRPOTrainer(
            model=model,
            tokenizer=tokenizer,
            num_traces_per_problem=num_traces_per_problem,
            gamma=0.99,
            clip_epsilon=0.2,
            beta=0.1,
        )
        return trainer

    if training_method == "critic-free":
        trainer = CriticFreeRLTrainer(
            model=model,
            tokenizer=tokenizer,
            num_traces_per_problem=num_traces_per_problem,
            gamma=0.99,
            clip_epsilon=0.2,
            beta=0.1,
        )
        return trainer

    raise ValueError(f"Unknown training method: {training_method}")
