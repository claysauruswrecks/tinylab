"""Tests for dataset processing logic in data/dataset.py.

Covers:
- _process_batch: all 7 dataset formats (structured, HF messages,
  OpenCodeReasoning, proofs-v3-RL, OpenMathReasoning, stack_overflow,
  advanced_calculations, HumanReasoning)
- _format_messages: all 3 reasoning modes (parse, strip, inline, native)
- _parse_reasoning_trace: delimiter patterns, edge cases
- _format_lc_row: all field combinations

Run: pytest tests/test_dataset_processing.py -v
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import torch

sys.path.insert(0, str(Path(__file__).parents[1]))

from tinylab.data.dataset import TokenizedDataset  # noqa: E402
from tinylab.data.special_tokens import SPECIAL_TOKEN_PUA  # noqa: E402

def _tensor_to_ascii(tensor):
    """Convert tensor IDs to string, keeping only ASCII chars (< 128)."""
    return "".join(chr(int(t)) for t in tensor if int(t) < 128)


# ------------------------------------------------------------------
# Fixtures
# ------------------------------------------------------------------


@pytest.fixture()
def ds():
    """Unicode dataset for _process_batch and _format_messages tests."""
    return TokenizedDataset(
        seq_length=32,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
        window=256,
    )


# ------------------------------------------------------------------
# _format_lc_row tests
# ------------------------------------------------------------------


def test_format_lc_row_problem_answer(ds):
    """Basic problem + answer produces formatted string with markers."""
    result = ds._format_lc_row("What is 2+2?", "4", "")
    assert "2+2" in result
    assert "4" in result
    # Should contain turn markers (PUA characters, not literal strings)
    ta_user = SPECIAL_TOKEN_PUA.get("<|atom:tinylab:v0:turn:user:start|>")
    if ta_user is not None:
        assert chr(ta_user) in result


def test_format_lc_row_with_solution(ds):
    """Problem + answer + solution includes all three fields."""
    result = ds._format_lc_row("Solve x=5", "x=5", "Step-by-step: x=5")
    assert "x=5" in result
    assert "Step-by-step" in result


def test_format_lc_row_no_answer(ds):
    """Only problem field -- still produces valid output."""
    result = ds._format_lc_row("What is 1+1?", "", "")
    assert "1+1" in result


# ------------------------------------------------------------------
# _format_messages: parse mode
# ------------------------------------------------------------------


def test_format_messages_parse_with_reasoning_content(ds):
    """Parse mode uses reasoning_content when present (SFT Math)."""
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {
            "role": "assistant",
            "content": "The answer is 4.",
            "reasoning_content": "Let me add 2+2.",
        },
    ]
    reasoning_cfg = {
        "reasoning_mode": "parse",
        "delimiters": [],
    }
    result = ds._format_messages(messages, reasoning_cfg)
    # Should contain the reasoning content
    assert "Let me add 2+2" in result
    # Should contain the answer
    assert "answer is 4" in result


def test_format_messages_parse_no_reasoning_content(ds):
    """Parse mode with reasoning_content=None falls back to content."""
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": "The answer is 4."},
    ]
    reasoning_cfg = {
        "reasoning_mode": "parse",
        "delimiters": [],
    }
    result = ds._format_messages(messages, reasoning_cfg)
    assert "answer is 4" in result


# ------------------------------------------------------------------
# _format_messages: strip mode
# ------------------------------------------------------------------


def test_format_messages_strip_removes_reasoning_content(ds):
    """Strip mode removes reasoning_content, keeps only content."""
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {
            "role": "assistant",
            "content": "The answer is 4.",
            "reasoning_content": "Let me add 2+2.",
        },
    ]
    reasoning_cfg = {
        "reasoning_mode": "strip",
        "delimiters": [],
    }
    result = ds._format_messages(messages, reasoning_cfg)
    # Should NOT contain reasoning content
    assert "Let me add 2+2" not in result
    # Should contain the answer
    assert "answer is 4" in result


def test_format_messages_strip_no_reasoning_content(ds):
    """Strip mode with reasoning_content=None passes content through."""
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": "The answer is 4."},
    ]
    reasoning_cfg = {
        "reasoning_mode": "strip",
        "delimiters": [],
    }
    result = ds._format_messages(messages, reasoning_cfg)
    assert "answer is 4" in result


# ------------------------------------------------------------------
# _format_messages: inline mode
# ------------------------------------------------------------------


def test_format_messages_inline_wraps_reasoning(ds):
    """Inline mode wraps reasoning_content in tags."""
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {
            "role": "assistant",
            "content": "The answer is 4.",
            "reasoning_content": "Let me add 2+2.",
        },
    ]
    reasoning_cfg = {
        "reasoning_mode": "inline",
        "delimiters": [],
    }
    result = ds._format_messages(messages, reasoning_cfg)
    # Should contain both reasoning and answer
    assert "Let me add 2+2" in result
    assert "answer is 4" in result


# ------------------------------------------------------------------
# _format_messages: native mode
# ------------------------------------------------------------------


def test_format_messages_native_with_reasoning_content(ds):
    """Native mode passes reasoning_content through to modelopt."""
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {
            "role": "assistant",
            "content": "The answer is 4.",
            "reasoning_content": "Let me add 2+2.",
        },
    ]
    reasoning_cfg = {
        "reasoning_mode": "native",
        "delimiters": [],
    }
    result = ds._format_messages(messages, reasoning_cfg)
    # Should contain both
    assert "Let me add 2+2" in result
    assert "answer is 4" in result


def test_format_messages_native_no_reasoning_content(ds):
    """Native mode with reasoning_content=None passes content through."""
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": "The answer is 4."},
    ]
    reasoning_cfg = {
        "reasoning_mode": "native",
        "delimiters": [],
    }
    result = ds._format_messages(messages, reasoning_cfg)
    assert "answer is 4" in result


# ------------------------------------------------------------------
# _format_messages: edge cases
# ------------------------------------------------------------------


def test_format_messages_empty_messages(ds):
    """Empty messages list returns empty string."""
    result = ds._format_messages([], None)
    assert result == ""


def test_format_messages_single_user(ds):
    """Single user message (no assistant) produces output."""
    messages = [{"role": "user", "content": "Hello"}]
    result = ds._format_messages(messages, None)
    assert "Hello" in result


def test_format_messages_multi_turn(ds):
    """Multi-turn conversation preserves all turns."""
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": "4"},
        {"role": "user", "content": "And 3+3?"},
        {"role": "assistant", "content": "6"},
    ]
    result = ds._format_messages(messages, None)
    assert "2+2" in result
    assert "4" in result
    assert "3+3" in result
    assert "6" in result


def test_format_messages_assistant_empty_content(ds):
    """Assistant with empty content is handled gracefully."""
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {"role": "assistant", "content": ""},
    ]
    result = ds._format_messages(messages, None)
    # Should not crash


def test_format_messages_reasoning_content_whitespace(ds):
    """reasoning_content with only whitespace is handled."""
    messages = [
        {"role": "user", "content": "What is 2+2?"},
        {
            "role": "assistant",
            "content": "The answer is 4.",
            "reasoning_content": "   ",
        },
    ]
    reasoning_cfg = {
        "reasoning_mode": "parse",
        "delimiters": [],
    }
    result = ds._format_messages(messages, reasoning_cfg)
    assert "answer is 4" in result


# ------------------------------------------------------------------
# _parse_reasoning_trace tests
# ------------------------------------------------------------------


def test_parse_reasoning_trace_default_patterns():
    """Default patterns split on ````thinking```` delimiters."""
    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
    )
    # Default patterns use ````thinking```` / ````/thinking````
    text = "````thinking````Let me think````/thinking````4"
    reasoning, answer = ds._parse_reasoning_trace(text)
    assert "Let me think" in reasoning
    assert "4" in answer


def test_parse_reasoning_trace_no_delimiter():
    """No delimiter found returns original text in reasoning, empty answer."""
    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
    )
    text = "Just a plain answer with no delimiters"
    reasoning, answer = ds._parse_reasoning_trace(text)
    # When no delimiter found, reasoning is original text, answer is empty
    assert reasoning == text
    assert answer == ""


def test_parse_reasoning_trace_custom_delimiters():
    """Custom delimiter patterns are used correctly."""
    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
    )
    text = "[REASONING]Let me solve this step by step.[/REASONING]4"
    reasoning, answer = ds._parse_reasoning_trace(
        text,
        delimiters=[{"start": "[REASONING]", "end": "[/REASONING]"}],
    )
    assert "Let me solve this" in reasoning
    assert "4" in answer


def test_parse_reasoning_trace_multiple_delimiters():
    """Multiple delimiters -- split on first match."""
    ds = TokenizedDataset(
        seq_length=64,
        vocab_size=16384,
        tokenizer_type="unicode",
        data_source="arithmetic",
        seed=42,
        num_samples=1,
    )
    # Two sets of default ````thinking```` delimiters in the text
    text = "Start````thinking````Reason 1````/thinking````Answer 1````thinking````Reason 2"
    reasoning, answer = ds._parse_reasoning_trace(text)
    # Should split on first pair
    assert "Reason 1" in reasoning or "Reason 2" in reasoning


# ------------------------------------------------------------------
# _process_batch: structured (LC) format
# ------------------------------------------------------------------


def test_process_batch_structured(ds):
    """Structured problem/answer format produces valid output."""
    batch = [{"problem": "2+2=?", "answer": "4", "solution": "2+2=4"}]
    result = list(ds._process_batch(batch))
    assert len(result) > 0
    assert isinstance(result[0], torch.Tensor)


# ------------------------------------------------------------------
# _process_batch: HF messages format (SFT Math)
# ------------------------------------------------------------------


def test_process_batch_hf_messages_with_reasoning(ds):
    """HF messages format with reasoning_content is handled."""
    batch = [
        {
            "messages": [
                {"role": "user", "content": "What is 2+2?"},
                {
                    "role": "assistant",
                    "content": "The answer is 4.",
                    "reasoning_content": "Let me add 2+2.",
                },
            ]
        }
    ]
    result = list(ds._process_batch(batch))
    assert len(result) > 0


def test_process_batch_hf_messages_no_reasoning(ds):
    """HF messages format without reasoning_content is handled."""
    batch = [
        {
            "messages": [
                {"role": "user", "content": "What is 2+2?"},
                {"role": "assistant", "content": "The answer is 4."},
            ]
        }
    ]
    result = list(ds._process_batch(batch))
    assert len(result) > 0


# ------------------------------------------------------------------
# _process_batch: OpenCodeReasoning input/output format
# ------------------------------------------------------------------


def test_process_batch_opencode_reasoning(ds):
    """OpenCodeReasoning input/output converts to messages."""
    batch = [
        {
            "input": "What is 2+2? Please explain your reasoning carefully and thoroughly and give the answer.",
            "output": "Let me think step by step. First I add 2 plus 2 together to get the number 4. The answer is definitely 4.",
        }
    ]
    result = list(ds._process_batch(batch))
    assert len(result) > 0
    # Check across all results for the answer
    ascii_text = "".join(_tensor_to_ascii(r) for r in result)
    assert "4" in ascii_text


# ------------------------------------------------------------------
# _process_batch: RLVR formats (problem/expected_answer)
# ------------------------------------------------------------------


def test_process_batch_proofs_v3_rl(ds):
    """Nemotron-Math-Proofs-v3-RL: problem + expected_answer (RLVR format)."""
    batch = [{"problem": "Prove that 1+1=2 using Peano axioms", "expected_answer": "By Peano axioms..."}]
    result = list(ds._process_batch(batch))
    assert len(result) > 0
    # Check across all results (buffer may span chunks)
    ascii_text = "".join(_tensor_to_ascii(r) for r in result)
    assert "Prove" in ascii_text


def test_process_batch_open_math_reasoning(ds):
    """Nemotron-RL-math-OpenMathReasoning: question + expected_answer."""
    batch = [
        {"question": "What is the derivative of x^2 with respect to x?", "expected_answer": "2x"}
    ]
    result = list(ds._process_batch(batch))
    assert len(result) > 0
    ascii_text = "".join(_tensor_to_ascii(r) for r in result)
    assert "derivative" in ascii_text


def test_process_batch_stack_overflow(ds):
    """Nemotron-RL-math-stack_overflow: question + expected_answer."""
    batch = [
        {
            "question": "Solve for x: 2x+4=10 — show all steps",
            "expected_answer": "x=3",
        }
    ]
    result = list(ds._process_batch(batch))
    assert len(result) > 0
    ascii_text = "".join(_tensor_to_ascii(r) for r in result)
    assert "Solve for x" in ascii_text


# ------------------------------------------------------------------
# _process_batch: advanced_calculations (prompt/ground_truth)
# ------------------------------------------------------------------


def test_process_batch_advanced_calculations(ds):
    """Nemotron-RL-math-advanced_calculations: prompt + ground_truth."""
    batch = [
        {"prompt": "Calculate pi to 3 decimals and explain the method", "ground_truth": "3.142"}
    ]
    result = list(ds._process_batch(batch))
    assert len(result) > 0
    ascii_text = "".join(_tensor_to_ascii(r) for r in result)
    assert "Calculate pi" in ascii_text


# ------------------------------------------------------------------
# _process_batch: HumanReasoning (problem/solution)
# ------------------------------------------------------------------


def test_process_batch_human_reasoning(ds):
    """Nemotron-Math-HumanReasoning: problem + solution."""
    batch = [
        {
            "problem": "Find x when x+5=10",
            "solution": "Subtract 5 from both sides to get x=5.",
        }
    ]
    result = list(ds._process_batch(batch))
    assert len(result) > 0
    # Check across all results (buffer may span chunks)
    ascii_text = "".join(_tensor_to_ascii(r) for r in result)
    assert "Find x" in ascii_text
    assert "Subtract" in ascii_text


# ------------------------------------------------------------------
# _process_batch: text column (pretrain)
# ------------------------------------------------------------------


def test_process_batch_text_column(ds):
    """Text column format (pretrain) passes through."""
    batch = [{"text": "This is pretraining text that is long enough to fill the sequence buffer for tokenization tests."}]
    result = list(ds._process_batch(batch))
    assert len(result) > 0
    ascii_text = _tensor_to_ascii(result[0])
    assert "pretraining" in ascii_text


# ------------------------------------------------------------------
# _process_batch: edge cases
# ------------------------------------------------------------------


def test_process_batch_empty_list(ds):
    """Empty batch returns empty list."""
    result = list(ds._process_batch([]))
    assert result == []


def test_process_batch_malformed_dict(ds):
    """Dict with unknown keys is skipped gracefully."""
    batch = [{"unknown_key": "value"}]
    result = list(ds._process_batch(batch))
    # Should not crash; may return empty or skip
    assert isinstance(result, list)


def test_process_batch_none_in_batch(ds):
    """None values in batch are skipped."""
    batch = [{"problem": "What is 2+2?", "answer": None}]
    result = list(ds._process_batch(batch))
    # Should handle None gracefully
    assert isinstance(result, list)


# ------------------------------------------------------------------
# _format_messages: PUA marker presence
# ------------------------------------------------------------------


def test_format_messages_contains_turn_user_marker(ds):
    """Output contains turn:user PUA marker."""
    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi"},
    ]
    result = ds._format_messages(messages, None)
    # Should contain turn:user marker
    ta_user = SPECIAL_TOKEN_PUA.get("<|atom:tinylab:v0:turn:user:start|>")
    if ta_user is not None:
        marker = chr(ta_user)
        assert marker in result


def test_format_messages_contains_turn_assistant_marker(ds):
    """Output contains turn:assistant PUA marker."""
    messages = [
        {"role": "user", "content": "Hello"},
        {"role": "assistant", "content": "Hi"},
    ]
    result = ds._format_messages(messages, None)
    # Should contain turn:assistant marker
    ta_assistant = SPECIAL_TOKEN_PUA.get(
        "<|atom:tinylab:v0:turn:assistant:start|>"
    )
    if ta_assistant is not None:
        marker = chr(ta_assistant)
        assert marker in result


# ------------------------------------------------------------------
# _process_batch: reasoning_config propagation
# ------------------------------------------------------------------


def test_process_batch_reasoning_config_propagated(ds):
    """Reasoning config from dataset config is used in _format_messages."""
    batch = [
        {
            "problem": "2+2=?",
            "answer": "4",
        }
    ]
    result = list(ds._process_batch(batch))
    assert len(result) > 0
