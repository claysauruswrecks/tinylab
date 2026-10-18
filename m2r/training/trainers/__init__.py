"""Trainer classes for reasoning elicitation.

Re-exports all trainer classes from their dedicated modules.
"""

from __future__ import annotations

from m2r.training.trainers.star_trainer import StarTrainer as StarTrainer
from m2r.training.trainers.grpo_trainer import GRPOTrainer as GRPOTrainer
from m2r.training.trainers.tpt_trainer import TPTTrainer as TPTTrainer
from m2r.training.trainers.quiet_star_trainer import (
    QuietStarTrainer as QuietStarTrainer,
)
from m2r.training.trainers.critic_free_rl_trainer import (
    CriticFreeRLTrainer as CriticFreeRLTrainer,
)
from m2r.training.trainers.score_center import ScoreCenter as ScoreCenter

__all__ = [
    "StarTrainer",
    "GRPOTrainer",
    "TPTTrainer",
    "QuietStarTrainer",
    "CriticFreeRLTrainer",
    "ScoreCenter",
]
