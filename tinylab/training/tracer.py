"""Reasoning trace generation: TraceRecord and ReasoningTracer.

Extracted from tinylab.data.reasoning as part of the training module refactor.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass
from typing import Optional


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
            traces.extend(self._generate_comparison_trace(problem, numbers, answer))

        operation = self._detect_operation(problem)
        if operation:
            traces.extend(self._generate_arithmetic_trace(problem, operation, numbers, answer))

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

    def _generate_comparison_trace(self, problem: str, numbers: list[float], answer: str) -> list[str]:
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
                f"Step 4: The comparison symbol is {'<'}. "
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
            "the",
            "a",
            "an",
            "is",
            "are",
            "was",
            "were",
            "be",
            "been",
            "being",
            "have",
            "has",
            "had",
            "do",
            "does",
            "did",
            "will",
            "would",
            "could",
            "should",
            "may",
            "might",
            "shall",
            "can",
            "need",
            "must",
            "to",
            "of",
            "in",
            "for",
            "on",
            "with",
            "at",
            "by",
            "from",
            "as",
            "into",
            "through",
            "during",
            "before",
            "after",
            "above",
            "below",
            "between",
            "under",
            "again",
            "further",
            "then",
            "once",
            "here",
            "there",
            "when",
            "where",
            "why",
            "how",
            "all",
            "each",
            "every",
            "both",
            "few",
            "more",
            "most",
            "other",
            "some",
            "such",
            "no",
            "nor",
            "not",
            "only",
            "own",
            "same",
            "so",
            "than",
            "too",
            "very",
            "just",
            "don",
            "now",
            "also",
            "but",
            "and",
            "or",
            "if",
            "while",
            "this",
            "that",
            "these",
            "those",
            "i",
            "you",
            "he",
            "she",
            "it",
            "we",
            "they",
            "what",
            "which",
            "who",
            "whom",
            "whose",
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
        raise RuntimeError("LLM mode not yet configured. Set tracer._llm_client first.")

    def filter(self, chains: list[str], answer: str) -> list[str]:
        """Filter reasoning chains to keep only those that lead to the correct answer."""
        if self.mode == "heuristic":
            return chains

        valid = []
        answer_lower = answer.strip().lower()
        for chain in chains:
            chain_lower = chain.lower()
            if answer_lower in chain_lower:
                if any(keyword in chain_lower for keyword in ["the answer is", "final answer", "so the answer"]):
                    valid.append(chain)
        return valid
