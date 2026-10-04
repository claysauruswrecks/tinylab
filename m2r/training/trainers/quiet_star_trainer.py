"""QuietSTaR trainer (generate only for uncertain predictions).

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
class QuietStarTrainer:
    """Only generate traces for uncertain predictions.

    If model confidence >= threshold, skip generation (model already knows).
    If confidence < threshold, generate traces via ReasoningTracer.
    """

    dataset: Any = None
    model: Optional[Any] = None
    tokenizer: Optional[Any] = None
    uncertainty_threshold: float = 0.7
    seed: int = 42

    _trace_cache: dict[str, list[TraceRecord]] = field(default_factory=dict, init=False)

    def __post_init__(self) -> None:
        self.tracer = ReasoningTracer(
            mode="heuristic",
            max_traces_per_problem=3,
            seed=self.seed,
        )
        random.seed(self.seed)

    def _compute_confidence(
        self, problem: str, answer: str, device: str = "cpu"
    ) -> float:
        """Compute model confidence on answer token."""
        if self.model is None or self.tokenizer is None:
            return 1.0

        if getattr(self.tokenizer, "pad_token", None) is None:
            self.tokenizer.pad_token = getattr(self.tokenizer, "eos_token", None)

        input_ids = _tokenize_to_tensor(self.tokenizer, f"Problem: {problem}\n\nAnswer:", device)
        model_vocab_size = self.model.c.vocab_size if hasattr(self.model, 'c') else self.model.emb.shape[0]
        input_ids = torch.clamp(input_ids, 0, model_vocab_size - 1)

        answer_ids = _tokenize_to_tensor(self.tokenizer, answer, device)
        answer_ids = torch.clamp(answer_ids, 0, model_vocab_size - 1)

        with torch.no_grad():
            hidden = self.model.body(input_ids, None)
            logits = self.model.tied_logits(hidden)

        # tied_logits returns [B, T, vocab]; reshape to [B, vocab]
        # Compute avg log-prob across answer tokens
        logprobs = torch.log_softmax(logits, dim=-1)
        if logprobs.dim() == 3:
            logprobs = logprobs[:, -1, :]  # [B, vocab]
        avg_logprob = 0.0
        count = 0
        for token_id in answer_ids[0]:
            tid = int(token_id)
            if tid < logprobs.shape[-1]:
                avg_logprob += logprobs[0, tid].item()
                count += 1

        if count == 0:
            return 0.5

        return torch.sigmoid(torch.tensor(avg_logprob / count)).item()

    def generate_traces_uncertain(
        self, problems: list[str], answers: list[str], device: str = "cpu"
    ) -> list[TraceRecord]:
        """Generate traces only for uncertain predictions."""
        records: list[TraceRecord] = []
        skipped = 0

        for problem, answer in zip(problems, answers):
            cache_key = f"{problem}|{answer}"

            if cache_key in self._trace_cache:
                records.extend(self._trace_cache[cache_key])
                continue

            confidence = self._compute_confidence(problem, answer, device)

            if confidence >= self.uncertainty_threshold:
                skipped += 1
                self._trace_cache[cache_key] = []
                continue

            candidate_chains = self.tracer.trace(problem, answer)
            filtered = self.tracer.filter(candidate_chains, answer)

            for chain in filtered:
                records.append(
                    TraceRecord(problem=problem, reasoning=chain, answer=answer, correct=True)
                )

            self._trace_cache[cache_key] = records[-len(filtered):] if filtered else []

        print(f"QuietSTaR: generated {len(records)} traces, skipped {skipped} confident predictions")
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
        """Generate uncertain -> Filter -> Train."""
        traces = self.generate_traces_uncertain(problems, answers, device)

        if not traces:
            print("QuietSTaR: no uncertain problems — skip training")
            return model

        filtered_traces = [t for t in traces if t.correct]
        if not filtered_traces:
            print("QuietSTaR: no correct traces — skip training")
            return model

        print(f"QuietSTaR: training on {len(filtered_traces)} traces")

        texts = [r.full_text for r in filtered_traces]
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
                loss = torch.nn.functional.cross_entropy(
                    logits, label,
                    ignore_index=getattr(self.tokenizer, "pad_token_id", 0) or 0,
                )
            loss.backward()
            optimizer.step()
            if step % 20 == 0:
                print(f"  QuietSTaR step {step}/{steps}, loss={loss.item():.4f}")

        model.eval()
        return model
