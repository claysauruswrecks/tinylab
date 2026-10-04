"""TPT (Think-Prune-Train) trainer.

Extracted from m2r.data.reasoning as part of the training module refactor.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Any, Optional

import torch

from m2r.training.tracer import ReasoningTracer, TraceRecord
from m2r.training.trainers._helpers import _tokenize_to_tensor


@dataclass
class TPTTrainer:
    """Think-Prune-Train trainer.

    Generates traces, prunes low-quality ones, trains on remaining.

    Attributes:
        dataset: The base dataset (optional).
        model: The trained model (optional).
        tokenizer: Tokenizer for processing text.
        num_traces_per_problem: Traces to generate per problem.
        prune_threshold: Minimum quality threshold.
        seed: Random seed.
    """

    dataset: Any = None
    model: Optional[Any] = None
    tokenizer: Optional[Any] = None
    num_traces_per_problem: int = 3
    prune_threshold: float = 0.5
    seed: int = 42

    _trace_cache: dict[str, list[TraceRecord]] = field(default_factory=dict, init=False)

    def __post_init__(self) -> None:
        self.tracer = ReasoningTracer(
            mode="heuristic",
            max_traces_per_problem=self.num_traces_per_problem,
            seed=self.seed,
        )
        random.seed(self.seed)

    def generate_traces(
        self, problems: list[str], answers: list[str]
    ) -> list[TraceRecord]:
        """Generate reasoning traces for problems."""
        records: list[TraceRecord] = []

        for problem, answer in zip(problems, answers):
            cache_key = f"{problem}|{answer}"

            if cache_key in self._trace_cache:
                records.extend(self._trace_cache[cache_key])
                continue

            candidate_chains = self.tracer.trace(problem, answer)
            filtered = self.tracer.filter(candidate_chains, answer)

            for chain in filtered:
                records.append(
                    TraceRecord(problem=problem, reasoning=chain, answer=answer, correct=True)
                )

            self._trace_cache[cache_key] = records[-len(filtered):] if filtered else []

        return records

    def prune_traces(self, traces: list[TraceRecord]) -> list[TraceRecord]:
        """Keep only traces with correctness >= threshold.

        Heuristic-based: keep traces where tracer.filter found match.
        Perplexity-based: would use model.tied_logits to score.
        """
        if not traces:
            return []

        kept: list[TraceRecord] = []
        for t in traces:
            if t.correct:
                kept.append(t)
            elif self.prune_threshold < 1.0:
                # threshold < 1.0: keep a portion
                if self.prune_threshold <= 0.5 and len(kept) == 0:
                    kept.append(t)

        return kept

    def train_iteration(
        self,
        model: torch.nn.Module,
        problems: list[str],
        answers: list[str],
        steps: int = 100,
        lr: float = 1e-4,
        device: str = "cpu",
    ) -> torch.nn.Module:
        """Generate -> Prune -> Train (same pattern as StarTrainer)."""
        # Generate
        all_traces = self.generate_traces(problems, answers)

        # Prune
        good_traces = self.prune_traces(all_traces)

        if not good_traces:
            print("TPT: No valid traces after pruning — skip training")
            return model

        print(f"TPT: {len(good_traces)} traces kept after pruning ({len(all_traces)} generated)")

        # Train
        texts = [r.full_text for r in good_traces]
        if self.tokenizer is None:
            raise RuntimeError("Tokenizer not set — cannot tokenize traces")

        if getattr(self.tokenizer, "pad_token", None) is None:
            self.tokenizer.pad_token = getattr(self.tokenizer, "eos_token", None)

        input_ids = _tokenize_to_tensor(self.tokenizer, texts, device, max_len=2048)
        model_vocab_size = self.model.c.vocab_size if hasattr(self.model, 'c') else self.model.emb.shape[0]
        input_ids = torch.clamp(input_ids, 0, model_vocab_size - 1)
        labels = input_ids.clone()

        optimizer = torch.optim.AdamW(model.parameters(), lr=lr)
        model.train()
        model = model.to(device)

        for step in range(steps):
            optimizer.zero_grad()
            hidden = model.body(input_ids, None)
            logits = model.tied_logits(hidden)
            # logits: [B, T, vocab] or [B, vocab] for encoder-decoder models
            if logits.dim() == 3:
                logits_t = logits[:, -1, :]  # [B, vocab]
                labels_t = labels[:, -1]     # [B]
                # Mask out padding positions (label == 0)
                mask = labels_t != 0
                if mask.any():
                    loss = torch.nn.functional.cross_entropy(
                        logits_t[mask],
                        labels_t[mask],
                    )
                else:
                    loss = torch.tensor(0.0, device=device)
            else:
                # 2D logits [B, vocab]: extract last label position
                label = labels[:, -1] if labels.dim() == 2 else labels
                mask = label != 0
                if mask.any():
                    loss = torch.nn.functional.cross_entropy(
                        logits[mask],
                        label[mask],
                    )
                else:
                    loss = torch.tensor(0.0, device=device)
            loss.backward()
            optimizer.step()
            if step % 20 == 0:
                print(f"  TPT step {step}/{steps}, loss={loss.item():.4f}")

        model.eval()
        return model
