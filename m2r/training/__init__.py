"""Training methods for reasoning elicitation.

Re-exports from m2r.training.trainers and m2r.training.tracer.
"""

from __future__ import annotations

from m2r.training.tracer import ReasoningTracer as ReasoningTracer
from m2r.training.tracer import TraceRecord as TraceRecord
from m2r.training.trainers import (
    CriticFreeRLTrainer as CriticFreeRLTrainer,
    GRPOTrainer as GRPOTrainer,
    QuietStarTrainer as QuietStarTrainer,
    ScoreCenter as ScoreCenter,
    StarTrainer as StarTrainer,
    TPTTrainer as TPTTrainer,
)

__all__ = [
    "CriticFreeRLTrainer",
    "GRPOTrainer",
    "QuietStarTrainer",
    "ScoreCenter",
    "StarTrainer",
    "TPTTrainer",
    "TraceRecord",
    "ReasoningTracer",
]
