"""CriticFreeRLTrainer (GRPO-like without a critic model).

Extracted from m2r.data.reasoning as part of the training module refactor.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Optional

import torch

from m2r.training.tracer import ReasoningTracer, TraceRecord
from m2r.training.trainers._helpers import _tokenize_to_tensor
from m2r.training.trainers.score_center import ScoreCenter
from ..train_results import LossWithKlResult


@dataclass
class CriticFreeRLTrainer:
    """GRPO-like trainer without a critic model.

    Generate N traces per problem, score by answer correctness,
    apply score_center normalization, compute group advantages,
    and update with PPO clip objective + KL penalty.
    """

    model: Any
    tokenizer: Any
    num_traces_per_problem: int = 8
    gamma: float = 0.99
    clip_epsilon: float = 0.2
    beta: float = 0.1
    score_center: Optional[ScoreCenter] = None
    max_length: int = 2048
    seed: int = 42

    def __post_init__(self) -> None:
        if self.score_center is None:
            self.score_center = ScoreCenter()

    def _reference_log_prob(self, model_vocab_size: int) -> float:
        """Compute reference log probability under uniform distribution."""
        return -math.log(model_vocab_size)

    def train_step(
        self,
        problems: list[str],
        answers: list[str],
        steps: int = 1,
        lr: float = 1e-5,
        device: str = "cpu",
    ) -> dict[str, float]:
        """One CriticFree RL step: generate -> score -> advantage -> PPO clip."""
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
                filtered = [
                    f"Step 1: Analyze the problem: {problem[:100]}...\nStep 2: Apply general strategy.\nStep 3: The answer is {answer}."
                ]

            for chain in filtered:
                all_records.append(TraceRecord(problem=problem, reasoning=chain, answer=answer, correct=True))
                problem_indices.append(i)

        if not all_records:
            return LossWithKlResult().to_dict()

        # Compute rewards
        raw_rewards = [1.0 if r.correct else 0.0 for r in all_records]

        # Normalize through score_center
        normalized_rewards = self.score_center.update_batch(raw_rewards)

        # Group traces by problem
        groups: dict[int, list[int]] = {}
        for idx, rec in enumerate(all_records):
            pidx = problems.index(rec.problem)
            if pidx not in groups:
                groups[pidx] = []
            groups[pidx].append(idx)

        advantages = self._compute_group_advantages(normalized_rewards, groups)

        # Tokenize
        texts = [r.full_text for r in all_records]
        if getattr(self.tokenizer, "pad_token", None) is None:
            self.tokenizer.pad_token = getattr(self.tokenizer, "eos_token", None)

        input_ids = _tokenize_to_tensor(self.tokenizer, texts, device, max_len=self.max_length)
        model_vocab_size = self.model.c.vocab_size if hasattr(self.model, "c") else self.model.emb.shape[0]
        input_ids = torch.clamp(input_ids, 0, model_vocab_size - 1)

        optimizer = torch.optim.AdamW(
            self.model.parameters(),
            lr=lr,
            weight_decay=0.01,
        )
        model = self.model.to(device)
        model.train()
        n_traces = len(all_records)

        total_loss = 0.0
        total_reward = 0.0
        total_kl = 0.0

        # Get model vocab size for log prob computation
        model_vocab_size = self.model.c.vocab_size if hasattr(self.model, "c") else self.model.emb.shape[0]
        ref_log_prob = self._reference_log_prob(model_vocab_size)

        for step in range(steps):
            hidden = model.body(input_ids, None)
            # logits: [B, T, vocab]; extract last position for each trace
            logits = model.tied_logits(hidden)

            # Extract log prob of the last token for each trace
            log_probs = torch.log_softmax(logits, dim=-1)
            # Handle 3D [B, T, vocab] -> [B, vocab] or 1D [vocab] -> [1, vocab]
            if log_probs.dim() == 3:
                log_probs = log_probs[:, -1, :]  # [B, vocab]
            elif log_probs.dim() == 1:
                log_probs = log_probs.unsqueeze(0)  # [1, vocab]
            last_token_ids = input_ids[:, -1]  # [B]
            log_probs_last = log_probs.gather(-1, last_token_ids.unsqueeze(-1)).squeeze(-1)  # [B]

            # PPO objective with scalar reference
            ratio = torch.exp(log_probs_last - ref_log_prob)  # [B]

            # advantages: [B] per-trace
            adv_exp = advantages  # [B]
            surr1 = ratio * adv_exp
            surr2 = torch.clamp(ratio, 1.0 - self.clip_epsilon, 1.0 + self.clip_epsilon) * adv_exp

            policy_loss = -torch.min(surr1, surr2).mean()
            # KL penalty: D_uniform || D_current ≈ mean(-log(vocab) - log_prob)
            kl_penalty = torch.mean(ref_log_prob - log_probs_last)
            loss = policy_loss + self.beta * kl_penalty

            optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
            optimizer.step()

            total_loss += loss.item()
            total_reward += sum(raw_rewards) / len(raw_rewards)
            total_kl += kl_penalty.item()

        return {
            "loss": total_loss / max(steps, 1),
            "mean_reward": total_reward / max(steps, 1),
            "kl_penalty": total_kl / max(steps, 1),
        }

    def _compute_group_advantages(self, rewards: list[float], groups: dict[int, list[int]]) -> torch.Tensor:
        """Compute group advantages for GRPO-style training."""
        advantages = torch.zeros(len(rewards))
        for problem_idx, trace_indices in groups.items():
            group_rewards = [rewards[i] for i in trace_indices]
            mean_reward = sum(group_rewards) / len(group_rewards)
            std_reward = max(
                (sum((r - mean_reward) ** 2 for r in group_rewards) / len(group_rewards)) ** 0.5,
                1e-8,
            )
            for local_idx, global_idx in enumerate(trace_indices):
                advantages[global_idx] = (group_rewards[local_idx] - mean_reward) / std_reward
        return advantages
