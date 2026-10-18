"""STaR (Self-Taught Reasoner) trainer.

Extracted from m2r.data.reasoning as part of the training module refactor.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any, Optional

import torch

from m2r.training.tracer import ReasoningTracer, TraceRecord
from m2r.training.trainers._helpers import _tokenize_to_tensor
from ..train_results import TraceResult


@dataclass
class StarTrainer:
    """STaR-style iterative data generation.

    STaR works by having the model generate its own training data
    (reasoning traces), then filtering and retraining on that data.

    Attributes:
        dataset: The base TokenizedDataset for streaming problems.
        model: The trained model for self-instruct (optional).
        tokenizer: The tokenizer for text processing.
        max_traces_per_problem: Maximum traces to generate per problem.
        seed: Random seed for reproducibility.
    """

    dataset: Any = None
    model: Optional[Any] = None
    tokenizer: Optional[Any] = None
    max_traces_per_problem: int = 3
    seed: int = 42

    _trace_cache: dict[str, list[TraceRecord]] = field(default_factory=dict, init=False)

    def __post_init__(self) -> None:
        """Initialize tracer and random seed."""
        self.tracer = ReasoningTracer(
            mode="heuristic",
            max_traces_per_problem=self.max_traces_per_problem,
            seed=self.seed,
        )
        random.seed(self.seed)

    def generate_traces(
        self, problems: list[str], answers: list[str]
    ) -> list[TraceRecord]:
        """Generate reasoning traces for a batch of problems.

        Args:
            problems: List of problem text strings.
            answers: List of answer strings (one per problem).

        Returns:
            List of verified TraceRecord objects.
        """
        records: list[TraceRecord] = []

        for problem, answer in zip(problems, answers):
            cache_key = f"{problem}|{answer}"

            if cache_key in self._trace_cache:
                records.extend(self._trace_cache[cache_key])
                continue

            candidate_chains = self.tracer.trace(problem, answer)
            filtered = self.tracer.filter(candidate_chains, answer)

            for chain in filtered:
                record = TraceRecord(
                    problem=problem,
                    reasoning=chain,
                    answer=answer,
                    correct=True,
                )
                records.append(record)

            self._trace_cache[cache_key] = records[-len(filtered):]

        return records

    def filter_traces(
        self,
        problems: list[str],
        answers: list[str],
        candidate_chains: list[list[str]],
    ) -> list[TraceRecord]:
        """Filter candidate chains to keep only those that produce the correct answer."""
        records: list[TraceRecord] = []

        for problem, answer, chains in zip(problems, answers, candidate_chains):
            filtered = self.tracer.filter(chains, answer)

            for chain in filtered:
                records.append(
                    TraceRecord(
                        problem=problem,
                        reasoning=chain,
                        answer=answer,
                        correct=True,
                    )
                )

        return records

    def train_iteration(
        self,
        model: torch.nn.Module,
        problems: list[str],
        answers: list[str],
        steps: int = 100,
        lr: float = 1e-4,
        device: str = "cpu",
    ) -> torch.nn.Module:
        """Train one STaR iteration.

        Args:
            model: The model to train.
            problems: List of problem texts.
            answers: List of answers.
            steps: Number of training steps.
            lr: Learning rate.
            device: PyTorch device string.

        Returns:
            The trained model (same object, updated in-place).
        """
        traces = self.generate_traces(problems, answers)

        if not traces:
            print("No valid traces generated — skip training iteration")
            return model

        print(f"Generated {len(traces)} verified traces for {len(problems)} problems")

        texts = [record.full_text for record in traces]

        if self.tokenizer is None:
            raise RuntimeError("Tokenizer not set — cannot tokenize traces")

        # Ensure pad token exists (Nemotron and other tokenizers may not have one)
        if getattr(self.tokenizer, "pad_token", None) is None:
            self.tokenizer.pad_token = getattr(self.tokenizer, "eos_token", None)

        input_ids = _tokenize_to_tensor(self.tokenizer, texts, device, max_len=2048)
        # Clamp token IDs to model vocab size (tokenizer vocab may exceed model embedding table)
        model_vocab_size = self.model.c.vocab_size if hasattr(self.model, 'c') else self.model.emb.shape[0]
        input_ids = torch.clamp(input_ids, 0, model_vocab_size - 1)
        labels = input_ids.clone()

        optimizer = torch.optim.AdamW(model.parameters(), lr=lr)
        model.train()
        model = model.to(device)

        for step in range(steps):
            optimizer.zero_grad()

            # Forward: body + tied_logits (V1Model has no __call__)
            hidden = model.body(input_ids, None)
            logits = model.tied_logits(hidden)
            loss = torch.nn.functional.cross_entropy(
                logits.view(-1, logits.shape[-1]),
                labels.view(-1),
                ignore_index=getattr(self.tokenizer, "pad_token_id", 0) or 0,
            )

            loss.backward()
            optimizer.step()

            if step % 20 == 0:
                print(f"  STaR step {step}/{steps}, loss={loss.item():.4f}")

        model.eval()
        return model

    def augment_dataset(
        self,
        base_dataset: Any,
        traces: list[TraceRecord],
    ) -> Any:
        """Augment a base dataset with reasoning traces."""
        from datasets import Dataset

        data = {
            "reasoning": [t.reasoning for t in traces],
            "problem": [t.problem for t in traces],
            "answer": [t.answer for t in traces],
        }

        return Dataset.from_dict(data)

    def evaluate_traces(
        self,
        problems: list[str],
        answers: list[str],
        traces: list[TraceRecord],
    ) -> dict[str, float]:
        """Evaluate trace generation quality."""
        if not traces:
            return TraceResult().to_dict()

        problems_with_traces = len(set(t.problem for t in traces))
        coverage = problems_with_traces / max(len(problems), 1)
        avg_traces = len(traces) / max(len(set(t.problem for t in traces)), 1)
        valid = sum(1 for t in traces if t.correct)
        valid_ratio = valid / max(len(traces), 1)

        return {
            "coverage": coverage,
            "avg_traces_per_problem": avg_traces,
            "valid_ratio": valid_ratio,
            "total_traces": len(traces),
            "problems_covered": problems_with_traces,
        }
