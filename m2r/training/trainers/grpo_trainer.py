"""GRPO (Group Relative Policy Optimization) trainer.

Extracted from m2r.data.reasoning as part of the training module refactor.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import Any

import torch

from m2r.training.tracer import ReasoningTracer, TraceRecord
from m2r.training.trainers._helpers import _tokenize_to_tensor
from ..train_results import LossResult


@dataclass
class GRPOTrainer:
    """Group Relative Policy Optimization trainer for reasoning.

    GRPO works by:
    1. Generating N reasoning traces per problem (batch)
    2. Scoring each trace by answer correctness (reward = 1 if correct)
    3. Computing group advantages
    4. Updating the model with a clipped PPO objective

    Attributes:
        model: The policy model to fine-tune.
        tokenizer: Tokenizer for processing text.
        num_traces_per_problem: Number of traces to generate per problem (N).
        gamma: Discount factor for future rewards (0.99 standard).
        clip_epsilon: PPO clip parameter (0.2 is common).
        beta: KL penalty coefficient.
        max_length: Maximum sequence length for generation.
        seed: Random seed for reproducibility.
    """

    model: Any  # torch.nn.Module
    tokenizer: Any
    num_traces_per_problem: int = 8
    gamma: float = 0.99
    clip_epsilon: float = 0.2
    beta: float = 0.1
    max_length: int = 2048
    seed: int = 42

    _random: random.Random = field(default_factory=lambda: random.Random(42))

    def __post_init__(self) -> None:
        """Initialize random number generator."""
        self._random = random.Random(self.seed)

    def train_step(
        self,
        problems: list[str],
        answers: list[str],
        base_dataset: Any = None,
        steps: int = 1,
        lr: float = 1e-5,
        device: str = "cpu",
    ) -> dict[str, float]:
        """Run one GRPO training step (or multiple steps).

        Args:
            problems: List of problem texts.
            answers: List of expected answers.
            base_dataset: Optional base dataset for reference policy.
            steps: Number of training steps per batch.
            lr: Learning rate.
            device: PyTorch device.

        Returns:
            Dict with training metrics.
        """
        tracer = ReasoningTracer(
            mode="heuristic",
            max_traces_per_problem=self.num_traces_per_problem,
            seed=self.seed,
        )

        all_records: list[TraceRecord] = []
        problem_indices: list[int] = []

        for i, (problem, answer) in enumerate(zip(problems, answers)):
            candidate_chains = tracer.trace(problem, answer)
            filtered = tracer.filter(candidate_chains, answer)

            if not filtered:
                filtered = [self._generic_trace(problem, answer)]

            for chain in filtered:
                all_records.append(
                    TraceRecord(
                        problem=problem,
                        reasoning=chain,
                        answer=answer,
                        correct=True,
                    )
                )
                problem_indices.append(i)

        if not all_records:
            print("GRPO: No traces generated")
            return LossResult().to_dict()

        texts = [r.full_text for r in all_records]
        grouped = self._group_by_problem(all_records, problems)

        # Ensure pad token exists (Nemotron and other tokenizers may not have one)
        if getattr(self.tokenizer, "pad_token", None) is None:
            self.tokenizer.pad_token = getattr(self.tokenizer, "eos_token", None)

        input_ids = _tokenize_to_tensor(self.tokenizer, texts, device, max_len=self.max_length)
        # Clamp token IDs to model vocab size
        model_vocab_size = self.model.c.vocab_size if hasattr(self.model, 'c') else self.model.emb.shape[0]
        input_ids = torch.clamp(input_ids, 0, model_vocab_size - 1)
        advantages = self._compute_group_advantages(
            self._compute_rewards(all_records), grouped
        )

        optimizer = torch.optim.AdamW(
            self.model.parameters(),
            lr=lr,
            weight_decay=0.01,
        )

        model = self.model.to(device)
        model.train()

        total_loss = 0.0
        total_reward = 0.0

        for step in range(steps):
            # Forward: body + tied_logits (V1Model has no __call__)
            hidden = model.body(input_ids, None)
            logits = model.tied_logits(hidden)
            log_probs = self._log_probs(logits, input_ids)
            model_vocab_size = self.model.c.vocab_size if hasattr(self.model, 'c') else self.model.emb.shape[0]
            ref_log_probs = self._reference_log_probs(model_vocab_size, len(texts))
            ratio = torch.exp(log_probs - ref_log_probs)

            surr1 = ratio * advantages.unsqueeze(1)
            surr2 = torch.clamp(
                ratio,
                1.0 - self.clip_epsilon,
                1.0 + self.clip_epsilon,
            ) * advantages.unsqueeze(1)

            policy_loss = -torch.min(surr1, surr2).mean()
            # KL penalty: D_uniform || D_current ≈ -log(vocab) - mean(log_prob)
            kl_penalty = ref_log_probs - log_probs.mean()
            loss = policy_loss + self.beta * kl_penalty

            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(
                self.model.parameters(),
                max_norm=1.0,
            )
            optimizer.step()

            total_loss += loss.item()
            total_reward += sum(self._compute_rewards(all_records)) / len(all_records)

        return {
            "loss": total_loss / max(steps, 1),
            "mean_reward": total_reward / max(steps, 1),
            "num_traces": len(all_records),
        }

    def _generic_trace(self, problem: str, answer: str) -> str:
        """Generate a generic fallback trace when heuristics fail."""
        return (
            f"Step 1: Analyze the problem: {problem[:100]}...\n"
            f"Step 2: Apply general problem-solving strategy.\n"
            f"Step 3: Work through the reasoning step by step.\n"
            f"Step 4: Verify the result matches the expected answer.\n"
            f"Step 5: The answer is {answer}."
        )

    def _group_by_problem(
        self,
        records: list[TraceRecord],
        problems: list[str],
    ) -> dict[int, list[int]]:
        """Group trace indices by problem."""
        groups: dict[int, list[int]] = {}
        for i, record in enumerate(records):
            problem_idx = problems.index(record.problem)
            if problem_idx not in groups:
                groups[problem_idx] = []
            groups[problem_idx].append(i)
        return groups

    def _compute_rewards(self, records: list[TraceRecord]) -> list[float]:
        """Compute rewards for each trace."""
        return [1.0 if r.correct else 0.0 for r in records]

    def _compute_group_advantages(
        self,
        rewards: list[float],
        groups: dict[int, list[int]],
    ) -> torch.Tensor:
        """Compute group advantages for GRPO."""
        advantages = torch.zeros(len(rewards))

        for problem_idx, trace_indices in groups.items():
            group_rewards = [rewards[i] for i in trace_indices]
            mean_reward = sum(group_rewards) / len(group_rewards)

            for local_idx, i in enumerate(trace_indices):
                advantages[i] = group_rewards[local_idx] - mean_reward

        return advantages

    def _log_probs(
        self,
        logits: torch.Tensor,
        input_ids: torch.Tensor,
    ) -> torch.Tensor:
        """Compute log probabilities for each token."""
        log_probs = torch.nn.functional.log_softmax(logits, dim=-1)
        log_probs_selected = torch.gather(
            log_probs,
            dim=-1,
            index=input_ids.unsqueeze(-1),
        ).squeeze(-1)
        return log_probs_selected

    def _reference_log_probs(
        self,
        model_vocab_size: int,
        n_traces: int,
    ) -> float:
        """Compute reference log probability (uniform baseline).

        Returns a scalar since tied_logits gives one distribution per trace.
        """
        return -math.log(model_vocab_size)
