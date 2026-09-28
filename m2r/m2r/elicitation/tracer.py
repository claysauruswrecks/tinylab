"""Tracer — generate reasoning traces from a model and dataset.

Produces candidate reasoning traces by running the model on a dataset and
scoring each generated output by quality heuristics (length, diversity,
repetition penalty).

The tracer works with both ``m2r.model.core.Model`` and
``m2r.model.rlt_model.RLTModel`` instances.
"""
from __future__ import annotations

import math
import random
from dataclasses import dataclass
from typing import Any, List, Optional, Tuple

import torch
import torch.nn.functional as F


@dataclass
class Trace:
    """A single candidate reasoning trace with a quality score.

    Attributes:
        input_text: The input problem / prompt text.
        output_text: The model-generated output text.
        score: Combined quality score (higher is better).
    """

    input_text: str
    output_text: str
    score: float

    @property
    def length_score(self) -> float:
        """Score component based on output length."""
        return len(self.output_text)

    @property
    def token_count(self) -> int:
        """Approximate token count (rough character-based estimate)."""
        return len(self.output_text.split())


def _length_reward(text: str, target_len: float = 60.0) -> float:
    """Reward for output length — penalises too-short outputs.

    Returns a value in [0, 1] peaking near ``target_len`` characters.

    Args:
        text: Output text to score.
        target_len: Ideal character length.

    Returns:
        Length reward in [0, 1].
    """
    if not text:
        return 0.0
    length = len(text)
    # Gaussian-like reward peaking at target_len
    if length < 10:
        # Very short outputs get a steep penalty
        return length / 10.0
    return max(0.0, 1.0 - ((length - target_len) / max(target_len, 1.0)) ** 2)


def _vocabulary_diversity(text: str) -> float:
    """TTR (Type-Token Ratio) as a diversity score.

    Higher is more diverse. Returns a value in [0, 1].

    Args:
        text: Text to measure diversity of.

    Returns:
        Type-token ratio in [0, 1].
    """
    if not text:
        return 0.0
    words = text.lower().split()
    if not words:
        return 0.0
    return len(set(words)) / len(words)


def _repetition_penalty(text: str) -> float:
    """Penalise excessive n-gram repetition.

    Counts repeated adjacent 4-grams and returns a score in [0, 1]
    where 1 means no repetition detected.

    Args:
        text: Text to score.

    Returns:
        Repetition score in [0, 1].
    """
    if not text:
        return 0.0
    words = text.lower().split()
    if len(words) < 5:
        return 1.0

    ngrams = [tuple(words[i : i + 4]) for i in range(len(words) - 3)]
    if not ngrams:
        return 1.0

    seen = set()
    for ng in ngrams:
        if ng in seen:
            return 0.5  # Found a repeated 4-gram
        seen.add(ng)
    return 1.0


def _coherence_score(text: str) -> float:
    """Heuristic coherence score based on step markers and structure.

    Rewards traces that contain logical step indicators (e.g. "Step 1",
    "Next", "Finally").

    Args:
        text: Text to score.

    Returns:
        Coherence score in [0, 1].
    """
    if not text:
        return 0.0

    step_markers = ["step", "first", "second", "next", "then", "finally",
                    "therefore", "thus", "so ", "hence"]
    text_lower = text.lower()

    hit_count = sum(1 for m in step_markers if m in text_lower)
    # More markers → higher score, capped at 1.0
    return min(1.0, hit_count / 3.0)


def compute_trace_score(text: str) -> float:
    """Compute the overall quality score for a trace.

    Combines length reward, vocabulary diversity, repetition penalty,
    and coherence score with equal weighting.

    Args:
        text: The generated text to score.

    Returns:
        Combined quality score (higher is better).
    """
    length_r = _length_reward(text)
    diversity = _vocabulary_diversity(text)
    repetition = _repetition_penalty(text)
    coherence = _coherence_score(text)

    # Equal weighting across four dimensions
    return 0.3 * length_r + 0.25 * diversity + 0.25 * repetition + 0.2 * coherence


def _generate_output(
    model: Any,
    prompt: str,
    max_new_tokens: int = 128,
    temperature: float = 0.7,
    top_p: float = 0.9,
) -> str:
    """Generate an output string from a model given a prompt.

    Works with both core.Model and RLTModel interfaces.

    Args:
        model: A model instance with body() and tied_logits().
        prompt: Input text string.
        max_new_tokens: Maximum tokens to generate.
        temperature: Sampling temperature.
        top_p: Nucleus sampling threshold.

    Returns:
        Generated text string.
    """
    from m2r.data.tokenizer import UnicodeTokenizer
    from m2r.data.dataset import ensure_tokenizer

    # Determine which tokenizer path to take
    tok = None
    for attr_name in ("tokenizer", "_tokenizer", "tokenizer_obj"):
        tok = getattr(model, attr_name, None)
        if tok is not None:
            break

    if tok is None:
        # Try to use UnicodeTokenizer for simple generation
        tok = UnicodeTokenizer()

    # Ensure pad token
    if not hasattr(tok, "pad_token"):
        tok.pad_token = getattr(tok, "eos_token", None) or "<|eot_id|>"
    if not hasattr(tok, "pad_token_id"):
        tok.pad_token_id = 0

    # Tokenize prompt
    raw = tok(prompt, truncation=True)
    input_ids = raw.get("input_ids", [])
    if isinstance(input_ids, list) and input_ids and isinstance(input_ids[0], list):
        input_ids = input_ids[0]

    # Clamp to vocab size
    vocab_size = model.c.vocab_size if hasattr(model, "c") else model.emb.shape[0]
    input_ids = [min(x, vocab_size - 1) for x in input_ids]

    if not input_ids:
        return ""

    input_tensor = torch.tensor([input_ids], dtype=torch.long)
    mask = torch.ones_like(input_tensor, dtype=torch.float32)

    model.eval()
    generated_ids = list(input_ids)

    with torch.no_grad():
        for _ in range(max_new_tokens):
            hidden = model.body(input_tensor, mask)

            # Get logits for the last position
            logits = model.tied_logits(hidden)
            # logits may be [B, seq, vocab] or [B, vocab] depending on model.
            # Always grab the last position's logits.
            if logits.dim() == 3:
                next_logits = logits[:, -1, :][0, :]  # [vocab]
            else:
                next_logits = logits[0, :]  # [vocab]

            # Apply temperature
            next_logits = next_logits / temperature

            # Top-p sampling
            sorted_logits, sorted_indices = torch.sort(next_logits, descending=True)
            cumulative_probs = torch.cumsum(F.softmax(sorted_logits, dim=-1), dim=-1)
            indices_to_remove = cumulative_probs > top_p
            sorted_logits[indices_to_remove] = -float("inf")

            # Sample
            probs = F.softmax(sorted_logits, dim=-1)
            next_token = torch.multinomial(probs, num_samples=1).item()

            # Map back from sorted indices
            actual_token = int(sorted_indices[next_token].item())
            actual_token = min(actual_token, vocab_size - 1)

            if actual_token == tok.pad_token_id:
                break

            generated_ids.append(actual_token)

            # Feed next token to model
            next_tensor = torch.tensor([[actual_token]], dtype=torch.long)
            input_tensor = torch.cat([input_tensor, next_tensor], dim=1)
            mask = torch.cat([mask, torch.ones(1, 1, dtype=torch.float32)], dim=1)

    # Decode generated tokens
    try:
        output_text = tok.decode(generated_ids)
        if isinstance(output_text, bytes):
            output_text = output_text.decode("utf-8", errors="replace")
        return output_text
    except Exception:
        # Fallback: return raw character approximation
        return " ".join(str(t) for t in generated_ids)


def generate_traces(
    model: Any,
    dataset: Any,
    sample_size: int = 32,
    max_new_tokens: int = 128,
    temperature: float = 0.7,
    seed: int = 42,
) -> List[Trace]:
    """Generate reasoning traces from a model on a dataset.

    For each sampled problem in the dataset, generates an output using
    the model's own generation, then scores the trace.

    Args:
        model: A model with body() + tied_logits() (e.g. RLTModel or Model).
        dataset: An iterable of dicts with at least "input_ids" and "labels",
                 or a list of dicts with "problem" and "answer" strings.
        sample_size: Number of samples to generate traces for.
        max_new_tokens: Max tokens the model generates per trace.
        temperature: Generation temperature.
        seed: Random seed for reproducibility.

    Returns:
        List of Trace objects, each with input_text, output_text, and score.
    """
    random.seed(seed)
    torch.manual_seed(seed)

    traces: List[Trace] = []

    # Normalize dataset format
    samples = []
    if hasattr(dataset, "__iter__"):
        if hasattr(dataset, "__len__"):
            items = list(dataset)
        else:
            items = list(dataset)

        # Determine dataset format
        if items and "problem" in items[0]:
            # Problem/answer format
            samples = items
        elif items and "input_ids" in items[0]:
            # Token ID format — convert to text via tokenizer if available
            tok = getattr(model, "tokenizer", None) or getattr(
                model, "_tokenizer", None
            )
            if tok:
                for item in items:
                    problem_text = tok.decode(item["input_ids"])
                    answer_text = tok.decode(item.get("labels", item["input_ids"]))
                    if isinstance(problem_text, bytes):
                        problem_text = problem_text.decode("utf-8", errors="replace")
                    if isinstance(answer_text, bytes):
                        answer_text = answer_text.decode("utf-8", errors="replace")
                    samples.append({"problem": problem_text, "answer": answer_text})
            else:
                # No tokenizer available, skip
                return traces
    else:
        samples = dataset

    if not samples:
        return traces

    # Sample a subset
    if len(samples) > sample_size:
        samples = random.sample(samples, sample_size)

    # Generate traces
    for sample in samples:
        problem = sample.get("problem", "")
        answer = sample.get("answer", "")
        if not problem:
            continue

        prompt = f"Problem: {problem}\n\nAnswer:"
        output = _generate_output(model, prompt, max_new_tokens, temperature)
        score = compute_trace_score(output)

        traces.append(Trace(input_text=problem, output_text=output, score=score))

    return traces
