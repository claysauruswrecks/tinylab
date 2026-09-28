"""Training methods for reasoning elicitation.

Re-exports from m2r.data.reasoning for cleaner imports.
"""
from __future__ import annotations

from m2r.data.reasoning import (
    CriticFreeRLTrainer as CriticFreeRLTrainer,
    GRPOTrainer as GRPOTrainer,
    QuietStarTrainer as QuietStarTrainer,
    ScoreCenter as ScoreCenter,
    StarTrainer as StarTrainer,
    TPTTrainer as TPTTrainer,
    TraceRecord as TraceRecord,
)

__all__ = [
    "CriticFreeRLTrainer",
    "GRPOTrainer",
    "QuietStarTrainer",
    "ScoreCenter",
    "StarTrainer",
    "TPTTrainer",
    "TraceRecord",
]
