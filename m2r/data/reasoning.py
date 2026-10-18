"""Reasoning elicitation pipeline: STaR, GRPO, and trace generation.

DEPRECATED: This module re-exports from m2r.training.trainers for backward
compatibility. New code should import directly from m2r.training.trainers
and m2r.training.tracer.

This module provides the complete reasoning elicitation pipeline:
- ReasoningTracer: Heuristic-based reasoning trace generation
- TraceRecord: Data structure for problem/reasoning/answer triples
- StarTrainer: STaR (Self-Taught Reasoner) iterative training loop
- GRPOTrainer: Group Relative Policy Optimization for reasoning

Usage::

    from m2r.data.reasoning import ReasoningTracer, StarTrainer, GRPOTrainer

    # Generate traces
    tracer = ReasoningTracer(mode="heuristic")
    chains = tracer.trace("What is 2+2?", "4")

    # STaR training
    star = StarTrainer(tokenizer=tok, model=model)
    traces = star.generate_traces(problems, answers)

    # GRPO training
    grpo = GRPOTrainer(model=model, tokenizer=tok, num_traces_per_problem=8)
    results = grpo.train_step(problems, answers)
"""

from __future__ import annotations

# Backward-compat re-exports — all classes moved to training/trainers/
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
    "ReasoningTracer",
    "TraceRecord",
    "StarTrainer",
    "GRPOTrainer",
    "TPTTrainer",
    "QuietStarTrainer",
    "CriticFreeRLTrainer",
    "ScoreCenter",
]
