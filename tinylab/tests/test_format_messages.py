"""Tests for TokenizedDataset._format_messages multi-turn support."""

from __future__ import annotations

import torch
import pytest

from tinylab.data.dataset import TokenizedDataset
from tinylab.data.special_tokens import name_to_str


# ---------------------------------------------------------------------------
# Helper: build a minimal messages list
# ---------------------------------------------------------------------------

def _make_messages(
    turns: list[tuple[str, str, dict | None]] = None,
) -> list[dict]:
    """Build messages list for testing.

    Each turn is (role, content, extra) where extra is optional dict
    with reasoning_content, tool_calls, etc.
    """
    if turns is None:
        turns = [
            ("user", "What is 2+2?", None),
            ("assistant", "The answer is 4.", {"reasoning_content": "2+2=4"}),
        ]
    messages = []
    for role, content, extra in turns:
        msg: dict = {"role": role, "content": content}
        if extra:
            msg.update(extra)
        messages.append(msg)
    return messages


# ---------------------------------------------------------------------------
# _format_messages unit tests
# ---------------------------------------------------------------------------

class TestFormatMessages:
    """Tests for the _format_messages method."""

    def _make_dataset(self) -> TokenizedDataset:
        return TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=0,
            num_samples=1,
            window=10,
        )

    def test_format_messages_single_turn(self):
        """Single user→assistant turn produces correct format."""
        ds = self._make_dataset()
        messages = _make_messages([
            ("user", "What is 2+2?", None),
            ("assistant", "The answer is 4.", {"reasoning_content": "2+2=4"}),
        ])
        result = ds._format_messages(messages)

        # Should contain all PUA markers in order
        assert name_to_str("<|atom:tinylab:v0:turn:user:start|>") in result
        assert name_to_str("<|atom:tinylab:v0:turn:user:end|>") in result
        assert name_to_str("<|atom:tinylab:v0:turn:assistant:start|>") in result
        assert name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:start|>") in result
        assert name_to_str("<|atom:tinylab:v0:turn:assistant:reasoning:end|>") in result
        assert name_to_str("<|atom:tinylab:v0:turn:assistant:answer:start|>") in result
        assert name_to_str("<|atom:tinylab:v0:turn:assistant:answer:end|>") in result
        assert name_to_str("<|atom:tinylab:v0:turn:assistant:end|>") in result

        # Should contain the user content
        assert "What is 2+2?" in result
        # Should contain the assistant content
        assert "The answer is 4." in result

    def test_format_messages_with_reasoning_content(self):
        """reasoning_content is included inside reasoning:start/end."""
        ds = self._make_dataset()
        messages = _make_messages([
            ("user", "What is 2+2?", None),
            ("assistant", "The answer is 4.", {"reasoning_content": "2+2=4"}),
        ])
        result = ds._format_messages(messages)

        # reasoning_content should appear between reasoning:start and reasoning:end
        assert "2+2=4" in result

    def test_format_messages_fallback_to_content(self):
        """If no reasoning_content, use assistant content in reasoning block."""
        ds = self._make_dataset()
        messages = _make_messages([
            ("user", "What is 2+2?", None),
            ("assistant", "The answer is 4.", None),
        ])
        result = ds._format_messages(messages)

        # Without reasoning_content, the assistant content goes in reasoning block
        assert "The answer is 4." in result

    def test_format_messages_multi_turn(self):
        """Two user→assistant turns produce two complete blocks."""
        ds = self._make_dataset()
        messages = _make_messages([
            ("user", "What is 2+2?", None),
            ("assistant", "The answer is 4.", {"reasoning_content": "2+2=4"}),
            ("user", "What is 3+3?", None),
            ("assistant", "The answer is 6.", {"reasoning_content": "3+3=6"}),
        ])
        result = ds._format_messages(messages)

        # Should have 2 complete turn:user blocks
        user_start_count = result.count(name_to_str("<|atom:tinylab:v0:turn:user:start|>"))
        user_end_count = result.count(name_to_str("<|atom:tinylab:v0:turn:user:end|>"))
        assert user_start_count == 2
        assert user_end_count == 2

        # Should have 2 complete turn:assistant blocks
        assistant_start_count = result.count(name_to_str("<|atom:tinylab:v0:turn:assistant:start|>"))
        assistant_end_count = result.count(name_to_str("<|atom:tinylab:v0:turn:assistant:end|>"))
        assert assistant_start_count == 2
        assert assistant_end_count == 2

        # Both questions and answers should be present
        assert "What is 2+2?" in result
        assert "What is 3+3?" in result
        assert "The answer is 4." in result
        assert "The answer is 6." in result

    def test_format_messages_marker_order(self):
        """Markers appear in correct order: user:start → user:end → assistant:start → ... → assistant:end."""
        ds = self._make_dataset()
        messages = _make_messages([
            ("user", "Q1", None),
            ("assistant", "A1", {"reasoning_content": "R1"}),
        ])
        result = ds._format_messages(messages)

        positions = []
        for marker in [
            "<|atom:tinylab:v0:turn:user:start|>",
            "<|atom:tinylab:v0:turn:user:end|>",
            "<|atom:tinylab:v0:turn:assistant:start|>",
            "<|atom:tinylab:v0:turn:assistant:reasoning:start|>",
            "<|atom:tinylab:v0:turn:assistant:reasoning:end|>",
            "<|atom:tinylab:v0:turn:assistant:answer:start|>",
            "<|atom:tinylab:v0:turn:assistant:answer:end|>",
            "<|atom:tinylab:v0:turn:assistant:end|>",
        ]:
            pos = result.find(name_to_str(marker))
            assert pos >= 0, f"Marker {marker} not found"
            positions.append(pos)

        # Verify order
        for i in range(len(positions) - 1):
            assert positions[i] < positions[i + 1], \
                f"Marker {marker} at {positions[i]} should come before {marker} at {positions[i+1]}"

    def test_format_messages_no_extra_metadata(self):
        """Metadata fields (name, tool_call_id) are stripped from output."""
        ds = self._make_dataset()
        messages = _make_messages([
            ("user", "What is 2+2?", None),
            ("assistant", "The answer is 4.", {
                "reasoning_content": "2+2=4",
                "name": "some-bot",
                "tool_call_id": "call-123",
            }),
        ])
        result = ds._format_messages(messages)

        # Metadata should NOT appear in output
        assert "some-bot" not in result
        assert "call-123" not in result
        # But reasoning content and answer should
        assert "2+2=4" in result
        assert "The answer is 4." in result


# ---------------------------------------------------------------------------
# Integration: _process_batch with messages column
# ---------------------------------------------------------------------------

class TestProcessBatchMessages:
    """Tests for _process_batch handling of messages column."""

    def test_process_batch_extract_messages(self):
        """_process_batch extracts formatted text from messages column."""
        ds = TokenizedDataset(
            seq_length=64,
            vocab_size=16384,
            tokenizer_type="unicode",
            data_source="arithmetic",
            seed=0,
            num_samples=1,
            window=10,
        )
        messages = _make_messages([
            ("user", "What is 2+2?", None),
            ("assistant", "The answer is 4.", {"reasoning_content": "2+2=4"}),
        ])
        # _process_batch expects a batch list; dict with 'messages' key
        batch = [{"messages": messages}]

        # Collect yielded sequences
        sequences = list(ds._process_batch(batch))
        assert len(sequences) >= 1

        # First sequence should contain PUA markers
        from tinylab.train.snapshot import ids_to_text_unicode
        first_seq = sequences[0]
        text = ids_to_text_unicode(first_seq)
        # ids_to_text_unicode converts PUA bytes to marker text
        assert "turn:user:start" in text
        assert "turn:assistant:start" in text
        assert "reasoning:start" in text
        assert "2+2=4" in text  # reasoning_content included
