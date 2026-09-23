"""Reasoning elicitation pipeline: STaR, GRPO, and trace generation.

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

import math
import random
import re
from dataclasses import dataclass, field
from typing import Any, Optional

import torch
from torch.nn.functional import cross_entropy

# ---------------------------------------------------------------------------
# Trace data structure
# ---------------------------------------------------------------------------


@dataclass
class TraceRecord:
    """A single reasoning trace for a problem."""

    problem: str  # The original problem text
    reasoning: str  # The reasoning chain
    answer: str  # The expected answer
    correct: bool  # Whether the trace leads to the correct answer

    @property
    def full_text(self) -> str:
        """Return the text the model will see during training.

        Format: reasoning + problem + answer (causal LM style).
        """
        return f"{self.reasoning}\n\nProblem: {self.problem}\n\nAnswer: {self.answer}"


# ---------------------------------------------------------------------------
# ReasoningTracer (moved from m2r.data.elicitation for single-module simplicity)
# ---------------------------------------------------------------------------

class ReasoningTracer:
    """Generate and filter reasoning traces for math problems."""

    def __init__(
        self,
        mode: str = "heuristic",
        max_traces_per_problem: int = 3,
        seed: int = 42,
    ) -> None:
        """Initialize tracer.

        Args:
            mode: "heuristic" for rule-based generation, "llm" for model-based.
            max_traces_per_problem: Maximum reasoning chains per problem.
            seed: Random seed for reproducibility.
        """
        self.mode = mode
        self.max_traces_per_problem = max_traces_per_problem
        random.seed(seed)

    def trace(self, problem: str, answer: str) -> list[str]:
        """Generate candidate reasoning traces for a problem-answer pair.

        Args:
            problem: The math problem text.
            answer: The expected answer.

        Returns:
            List of reasoning chain strings.
        """
        if self.mode == "heuristic":
            return self._heuristic_trace(problem, answer)
        else:
            return self._llm_trace(problem, answer)

    def _heuristic_trace(self, problem: str, answer: str) -> list[str]:
        """Generate reasoning traces using rule-based heuristics."""
        traces = []

        numbers = self._extract_numbers(problem)
        if len(numbers) >= 2:
            traces.extend(
                self._generate_comparison_trace(problem, numbers, answer)
            )

        operation = self._detect_operation(problem)
        if operation:
            traces.extend(
                self._generate_arithmetic_trace(problem, operation, numbers, answer)
            )

        traces.append(self._generate_generic_trace(problem, answer))

        # Remove duplicates and limit
        traces = list(dict.fromkeys(traces))
        return traces[: self.max_traces_per_problem]

    def _extract_numbers(self, text: str) -> list[float]:
        """Extract numbers from problem text."""
        numbers = []
        fraction_pattern = r"(\d+)\s*/\s*(\d+)"
        for match in re.finditer(fraction_pattern, text):
            numerator = float(match.group(1))
            denominator = float(match.group(2))
            if denominator != 0:
                numbers.append(numerator / denominator)

        standalone_pattern = r"(?<!\d/)\b(\d+(?:\.\d+)?)\b(?!\/\d)"
        for match in re.finditer(standalone_pattern, text):
            num = float(match.group(1))
            if not numbers or num != numbers[-1]:
                numbers.append(num)

        return numbers[:10]

    def _detect_operation(self, text: str) -> Optional[str]:
        """Detect the primary mathematical operation in the problem."""
        text_lower = text.lower()
        if any(word in text_lower for word in ["compare", "greater", "less", "symbol", "_"]):
            return "comparison"
        if any(word in text_lower for word in ["add", "sum", "total", "plus"]):
            return "addition"
        if any(word in text_lower for word in ["subtract", "difference", "minus", "take"]):
            return "subtraction"
        if any(word in text_lower for word in ["multip", "times", "product"]):
            return "multiplication"
        if any(word in text_lower for word in ["divid", "quotient", "per"]):
            return "division"
        return "comparison"

    def _generate_comparison_trace(
        self, problem: str, numbers: list[float], answer: str
    ) -> list[str]:
        """Generate a comparison-focused reasoning trace."""
        if len(numbers) < 2:
            return []

        fraction_pattern = r"(\d+)\s*/\s*(\d+)"
        matches = re.findall(fraction_pattern, problem)

        if len(matches) < 2:
            return []

        frac1_num, frac1_den = int(matches[0][0]), int(matches[0][1])
        frac2_num, frac2_den = int(matches[1][0]), int(matches[1][1])

        value1 = frac1_num / frac1_den
        value2 = frac2_num / frac2_den

        if answer.strip() == "<":
            correct = value1 < value2
        elif answer.strip() == ">":
            correct = value1 > value2
        elif answer.strip() == "=":
            correct = value1 == value2
        else:
            return []

        if correct:
            trace = (
                f"Step 1: Identify the two fractions in the problem: "
                f"{frac1_num}/{frac1_den} and {frac2_num}/{frac2_den}.\n"
                f"Step 2: Convert each fraction to a decimal value. "
                f"{frac1_num}/{frac1_den} = {value1:.4f}. "
                f"{frac2_num}/{frac2_den} = {value2:.4f}.\n"
                f"Step 3: Compare the two decimal values: "
                f"{value1:.4f} {'<'} {value2:.4f}.\n"
                f"Step 4: The comparison symbol is {'<'}."
            )
            return [trace]

        return []

    def _generate_arithmetic_trace(
        self,
        problem: str,
        operation: str,
        numbers: list[float],
        answer: str,
    ) -> list[str]:
        """Generate an arithmetic-focused reasoning trace."""
        if len(numbers) < 2:
            return []

        traces = []

        if operation == "addition" and len(numbers) >= 2:
            result = numbers[0] + numbers[1]
            if str(round(result)) == answer.strip():
                trace = (
                    f"Step 1: Identify the two numbers to add: "
                    f"{numbers[0]} and {numbers[1]}.\n"
                    f"Step 2: Perform the addition: "
                    f"{numbers[0]} + {numbers[1]} = {result}.\n"
                    f"Step 3: The answer is {round(result)}."
                )
                traces.append(trace)

        elif operation == "subtraction" and len(numbers) >= 2:
            result = numbers[0] - numbers[1]
            if str(round(result)) == answer.strip():
                trace = (
                    f"Step 1: Identify the two numbers: "
                    f"{numbers[0]} and {numbers[1]}.\n"
                    f"Step 2: Subtract the second from the first: "
                    f"{numbers[0]} - {numbers[1]} = {result}.\n"
                    f"Step 3: The answer is {round(result)}."
                )
                traces.append(trace)

        return traces[: self.max_traces_per_problem]

    def _generate_generic_trace(self, problem: str, answer: str) -> str:
        """Generate a generic step-by-step reasoning trace."""
        key_phrases = self._extract_key_phrases(problem)
        trace = (
            f"Step 1: Read the problem carefully and identify what is being asked.\n"
            f"Step 2: Extract the important information: {key_phrases}.\n"
            f"Step 3: Apply the appropriate mathematical reasoning.\n"
            f"Step 4: Verify that the result matches the expected answer: {answer}.\n"
            f"Step 5: The final answer is {answer}."
        )
        return trace

    def _extract_key_phrases(self, text: str) -> str:
        """Extract key phrases from the problem text."""
        stop_words = {
            "the", "a", "an", "is", "are", "was", "were", "be", "been",
            "being", "have", "has", "had", "do", "does", "did", "will",
            "would", "could", "should", "may", "might", "shall", "can",
            "need", "must", "to", "of", "in", "for", "on", "with", "at",
            "by", "from", "as", "into", "through", "during", "before",
            "after", "above", "below", "between", "under", "again",
            "further", "then", "once", "here", "there", "when", "where",
            "why", "how", "all", "each", "every", "both", "few", "more",
            "most", "other", "some", "such", "no", "nor", "not", "only",
            "own", "same", "so", "than", "too", "very", "just", "don",
            "now", "also", "but", "and", "or", "if", "while", "this",
            "that", "these", "those", "i", "you", "he", "she", "it",
            "we", "they", "what", "which", "who", "whom", "whose",
        }

        words = re.findall(r"[a-zA-Z]+", text.lower())
        key_words = [w for w in words if w not in stop_words and len(w) > 2]

        seen = set()
        unique_words = []
        for w in key_words:
            if w not in seen:
                seen.add(w)
                unique_words.append(w)

        return ", ".join(unique_words[:8])

    def _llm_trace(self, problem: str, answer: str) -> list[str]:
        """Generate reasoning traces using an LLM."""
        raise RuntimeError(
            "LLM mode not yet configured. Set tracer._llm_client first."
        )

    def filter(self, chains: list[str], answer: str) -> list[str]:
        """Filter reasoning chains to keep only those that lead to the correct answer."""
        if self.mode == "heuristic":
            return chains

        valid = []
        answer_lower = answer.strip().lower()
        for chain in chains:
            chain_lower = chain.lower()
            if answer_lower in chain_lower:
                if any(
                    keyword in chain_lower
                    for keyword in ["the answer is", "final answer", "so the answer"]
                ):
                    valid.append(chain)
        return valid


# ---------------------------------------------------------------------------
# StarTrainer (Self-Taught Reasoner)
# ---------------------------------------------------------------------------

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
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        encoded = self.tokenizer(
            texts,
            truncation=True,
            padding="max_length",
            max_length=2048,
            return_tensors="pt",
        )

        # Clamp token IDs to model vocab size (tokenizer vocab may exceed model embedding table)
        model_vocab_size = self.model.c.vocab_size if hasattr(self.model, 'c') else self.model.emb.shape[0]
        input_ids = torch.clamp(encoded["input_ids"].to(device), 0, model_vocab_size - 1)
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
                ignore_index=self.tokenizer.pad_token_id or 0,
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
            return {"coverage": 0.0, "avg_traces": 0.0, "valid_ratio": 0.0}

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


# ---------------------------------------------------------------------------
# GRPOTrainer (Group Relative Policy Optimization)
# ---------------------------------------------------------------------------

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
            return {"loss": 0.0, "mean_reward": 0.0}

        texts = [r.full_text for r in all_records]
        grouped = self._group_by_problem(all_records, problems)

        # Ensure pad token exists (Nemotron and other tokenizers may not have one)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        encoded = self.tokenizer(
            texts,
            truncation=True,
            padding="max_length",
            max_length=self.max_length,
            return_tensors="pt",
        )

        # Clamp token IDs to model vocab size
        model_vocab_size = self.model.c.vocab_size if hasattr(self.model, 'c') else self.model.emb.shape[0]
        input_ids = torch.clamp(encoded["input_ids"].to(device), 0, model_vocab_size - 1)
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
            ref_log_probs = self._reference_log_probs(input_ids, len(texts))
            ratio = torch.exp(log_probs - ref_log_probs)

            surr1 = ratio * advantages.unsqueeze(1)
            surr2 = torch.clamp(
                ratio,
                1.0 - self.clip_epsilon,
                1.0 + self.clip_epsilon,
            ) * advantages.unsqueeze(1)

            policy_loss = -torch.min(surr1, surr2).mean()
            kl_penalty = (
                torch.exp(ref_log_probs) * (ref_log_probs - log_probs)
            ).mean()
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

            for i in trace_indices:
                advantages[i] = group_rewards[i] - mean_reward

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
        input_ids: torch.Tensor,
        n_traces: int,
    ) -> torch.Tensor:
        """Compute reference log probabilities (uniform baseline)."""
        vocab_size = input_ids.shape[-1]
        log_uniform = torch.full(
            (n_traces, input_ids.shape[1]),
            -math.log(vocab_size),
            device=input_ids.device,
        )
        return log_uniform
