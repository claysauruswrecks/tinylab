"""Tests for m2r.elicitation — tracer, filter, retrain, and full loop.

Tests:
- test_tracer_generate_shape: traces have correct format
- test_filter_top_k: filter keeps top-k traces
- test_filter_quality_score: scores are positive floats
- test_retrain_loads: retrain loads filtered data
- test_elicitation_loop: full loop runs for one iteration
- test_elicitation_checkpoint: checkpoint file created

Uses tiny model configs for speed.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import pytest
import torch

# Ensure m2r package is importable
M2R_ROOT = Path(__file__).resolve().parents[2]
if str(M2R_ROOT) not in sys.path:
    sys.path.insert(0, str(M2R_ROOT))

from m2r.config import ModelConfig
from m2r.model.rlt_model import RLTModel
from m2r.data.tokenizer import UnicodeTokenizer
from m2r.elicitation.tracer import (
    Trace,
    compute_trace_score,
    _length_reward,
    _vocabulary_diversity,
    _repetition_penalty,
    _coherence_score,
    generate_traces,
)
from m2r.elicitation.filter import (
    filter_traces,
    score_traces,
    save_filtered_traces,
    load_filtered_traces,
    get_quality_summary,
)
from m2r.elicitation.retrain import (
    retrain_model,
    retrain_from_jsonl,
    _tokenize_text,
)


# ---------------------------------------------------------------------------
# Fixture: tiny RLTModel + tokenizer
# ---------------------------------------------------------------------------

@pytest.fixture
def tiny_model():
    """Create a very small RLTModel for fast testing."""
    c = ModelConfig(
        d_model=32,
        n_layers=2,
        layer_types=("swa", "swa"),
        vocab_size=64,
        q_heads=1,
        d_head=32,
        kv_heads=1,
        d_ff=64,
        rms_eps=1e-6,
        logit_bias="none",
    )
    model = RLTModel(c, encoder_layers=1, decoder_layers=1, sliding_window=16)
    return model


@pytest.fixture
def tiny_tokenizer():
    """Create a UnicodeTokenizer large enough for tiny_model."""
    return UnicodeTokenizer(vocab_size=256)


# ---------------------------------------------------------------------------
# Trace helpers
# ---------------------------------------------------------------------------

def _make_traces(n: int = 20, seed: int = 42) -> list[Trace]:
    """Produce synthetic traces with known scores."""
    import random
    random.seed(seed)
    traces: list[Trace] = []
    for i in range(n):
        # Longer, more diverse traces get higher scores
        base_len = 30 + i * 5
        diversity = 0.5 + (i % 7) * 0.1
        repeats = i > 15  # last few are repetitive
        text = "a b c d e f g h i j " * (base_len // 15 + 1)
        if repeats:
            text = text[: base_len] + " " * (base_len - len(text))
        traces.append(Trace(
            input_text=f"problem_{i}",
            output_text=text,
            score=float(i),  # monotonic scores for easy testing
        ))
    return traces


# ===================================================================
# Tracer tests
# ===================================================================

class TestTraceScoring:
    """Tests for trace quality scoring helpers."""

    def test_length_reward_short(self):
        """Very short texts get a low length reward."""
        score = _length_reward("hi")
        assert 0.0 <= score < 1.0

    def test_length_reward_near_target(self):
        """Text near target length (~60 chars) gets a high reward."""
        text = "x " * 30  # ~60 chars
        score = _length_reward(text)
        assert score > 0.5

    def test_length_reward_empty(self):
        """Empty text returns 0."""
        assert _length_reward("") == 0.0

    def test_vocabulary_diversity(self):
        """Diverse text has higher TTR."""
        diverse = "a b c d e f g h i j k l"
        repetitive = "a a a a a a a a a"
        assert _vocabulary_diversity(diverse) > _vocabulary_diversity(repetitive)

    def test_vocabulary_diversity_empty(self):
        """Empty text returns 0."""
        assert _vocabulary_diversity("") == 0.0

    def test_repetition_penalty(self):
        """Repetitive text gets lower penalty score."""
        repetitive = "abc abc abc abc abc abc"
        diverse = "a b c d e f g h i j k l m n o p"
        assert _repetition_penalty(repetitive) <= _repetition_penalty(diverse)

    def test_coherence_score(self):
        """Text with step markers gets higher coherence."""
        with_markers = "Step 1: do this. Step 2: do that. Finally done."
        without_markers = "Just a random sentence here."
        assert _coherence_score(with_markers) > _coherence_score(without_markers)

    def test_compute_trace_score(self):
        """Overall score is a reasonable float."""
        text = "Step 1: do this. Step 2: do that. Finally done."
        score = compute_trace_score(text)
        assert isinstance(score, float)
        assert 0.0 <= score <= 1.0


class TestTraceGeneration:
    """Tests for generate_traces function."""

    def test_generate_traces_empty_dataset(self, tiny_model, tiny_tokenizer):
        """generate_traces returns empty list for empty dataset."""
        model = tiny_model
        model.tokenizer = tiny_tokenizer
        traces = generate_traces(model, [], sample_size=0)
        assert isinstance(traces, list)
        assert len(traces) == 0

    def test_generate_traces_format(self, tiny_model, tiny_tokenizer):
        """Generated traces have correct format (input_text, output_text, score)."""
        model = tiny_model
        model.tokenizer = tiny_tokenizer

        # Create a small dataset in problem/answer format
        dataset = [
            {"problem": "What is 1+1?", "answer": "2"},
            {"problem": "What is 2+2?", "answer": "4"},
        ]
        traces = generate_traces(model, dataset, sample_size=2, max_new_tokens=8)

        assert isinstance(traces, list)
        for t in traces:
            assert isinstance(t, Trace)
            assert isinstance(t.input_text, str) and len(t.input_text) > 0
            assert isinstance(t.output_text, str)
            assert isinstance(t.score, float)


# ===================================================================
# Filter tests
# ===================================================================

class TestFilterTraces:
    """Tests for filter_traces."""

    def test_filter_top_k(self):
        """filter_traces keeps top-k fraction of traces."""
        traces = _make_traces(n=20, seed=42)
        filtered = filter_traces(traces, top_k=0.2)
        # With 20 traces and top_k=0.2, we expect ~4 traces
        assert len(filtered) <= 20
        assert len(filtered) >= 1
        # Scores should be non-decreasing (kept the highest)
        scores = [t.score for t in filtered]
        assert scores == sorted(scores, reverse=True)

    def test_filter_top_k_exact(self):
        """filter_traces with top_k=1.0 keeps all traces."""
        traces = _make_traces(n=10, seed=42)
        filtered = filter_traces(traces, top_k=1.0)
        assert len(filtered) == 10

    def test_filter_empty_raises(self):
        """filter_traces raises ValueError on empty input."""
        with pytest.raises(ValueError, match="empty"):
            filter_traces([])

    def test_filter_quality_score(self):
        """All scores are positive floats (or zero)."""
        traces = _make_traces(n=15, seed=123)
        filtered = filter_traces(traces, top_k=0.3)
        for t in filtered:
            assert isinstance(t.score, float)
            assert t.score >= 0.0

    def test_filter_min_score(self):
        """filter_traces respects min_score threshold."""
        traces = _make_traces(n=10, seed=42)
        filtered = filter_traces(traces, top_k=1.0, min_score=5.0)
        for t in filtered:
            assert t.score >= 5.0

    def test_score_traces(self):
        """score_traces returns (input, output, score) tuples."""
        traces = _make_traces(n=5, seed=99)
        scored = score_traces(traces)
        assert len(scored) == 5
        for item in scored:
            assert len(item) == 3
            assert isinstance(item[0], str)
            assert isinstance(item[1], str)
            assert isinstance(item[2], float)


class TestFilterIO:
    """Tests for save/load filtered traces as JSONL."""

    def test_save_and_load_filtered_traces(self):
        """save_filtered_traces and load_filtered_traces are inverse operations."""
        traces = _make_traces(n=10, seed=77)

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "filtered.jsonl"
            saved_path = save_filtered_traces(traces, path)
            assert saved_path.exists()

            loaded = load_filtered_traces(saved_path)
            assert len(loaded) == len(traces)
            for orig, loaded_t in zip(traces, loaded):
                assert orig.input_text == loaded_t.input_text
                assert abs(orig.score - loaded_t.score) < 1e-4

    def test_jsonl_format(self):
        """Saved JSONL has correct input/output/score fields."""
        traces = _make_traces(n=3, seed=42)

        with tempfile.TemporaryDirectory() as tmpdir:
            path = Path(tmpdir) / "test.jsonl"
            save_filtered_traces(traces, path)

            with open(path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            assert len(lines) == 3

            for line in lines:
                record = json.loads(line)
                assert "input" in record
                assert "output" in record
                assert "score" in record
                assert isinstance(record["score"], (int, float))


class TestQualitySummary:
    """Tests for get_quality_summary."""

    def test_summary_empty(self):
        """Summary for empty list has zeroed stats."""
        summary = get_quality_summary([])
        assert summary["count"] == 0
        assert summary["mean_score"] == 0.0

    def test_summary_nonempty(self):
        """Summary computes correct stats for non-empty list."""
        traces = _make_traces(n=10, seed=42)
        summary = get_quality_summary(traces)
        assert summary["count"] == 10
        assert summary["min_score"] >= 0
        assert summary["max_score"] >= 0
        assert summary["max_score"] >= summary["min_score"]


# ===================================================================
# Retrain tests
# ===================================================================

class TestRetrainModule:
    """Tests for retrain_model and retrain_from_jsonl."""

    def test_retrain_loads_data(self, tiny_model, tiny_tokenizer):
        """retrain_model processes the filtered traces."""
        model = tiny_model
        model.tokenizer = tiny_tokenizer

        traces = _make_traces(n=10, seed=42)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "checkpoints"
            result = retrain_model(model, traces, output_path, epochs=1, batch_size=4)
            assert result is model  # same object, in-place training

    def test_retrain_from_jsonl(self, tiny_model, tiny_tokenizer):
        """retrain_from_jsonl loads from file and trains."""
        model = tiny_model
        model.tokenizer = tiny_tokenizer

        traces = _make_traces(n=10, seed=42)

        with tempfile.TemporaryDirectory() as tmpdir:
            jsonl_path = Path(tmpdir) / "traces.jsonl"
            save_filtered_traces(traces, jsonl_path)

            output_path = Path(tmpdir) / "checkpoints"
            result = retrain_from_jsonl(
                model, jsonl_path, output_path, epochs=1, batch_size=4
            )
            assert result is model

    def test_retrain_checkpoint_created(self, tiny_model, tiny_tokenizer):
        """retrain_model creates checkpoint files."""
        model = tiny_model
        model.tokenizer = tiny_tokenizer

        traces = _make_traces(n=10, seed=42)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "checkpoints"
            retrain_model(model, traces, output_path, epochs=2, batch_size=4)

            # Should have epoch_1 and epoch_2 checkpoints
            ckpts = list(output_path.glob("checkpoint_epoch_*.pt"))
            assert len(ckpts) >= 1

    def test_retrain_save_loads(self, tiny_model, tiny_tokenizer):
        """Checkpoint saved by retrain_model loads successfully."""
        model = tiny_model
        model.tokenizer = tiny_tokenizer

        traces = _make_traces(n=10, seed=42)

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "checkpoints"
            retrain_model(model, traces, output_path, epochs=1, batch_size=4)

            ckpt_path = output_path / "checkpoint_epoch_1.pt"
            state = torch.load(ckpt_path, map_location="cpu", weights_only=True)
            assert isinstance(state, dict)

    def test_tokenize_text_empty(self, tiny_model, tiny_tokenizer):
        """_tokenize_text returns empty tensor for empty string."""
        empty = _tokenize_text("", tiny_tokenizer, tiny_model.c.vocab_size)
        assert empty.numel() == 0

    def test_tokenize_text_basic(self, tiny_model, tiny_tokenizer):
        """_tokenize_text returns valid tensor for simple text."""
        tok_tensor = _tokenize_text("hello world", tiny_tokenizer, tiny_model.c.vocab_size)
        assert tok_tensor.numel() > 0
        assert tok_tensor.dtype == torch.long


# ===================================================================
# Integration tests — full elicitation loop
# ===================================================================

class TestElicitationLoop:
    """End-to-end tests for the full elicitation loop."""

    def test_elicitation_loop(self, tiny_model, tiny_tokenizer):
        """Full loop runs for one iteration: generate → filter → retrain."""
        model = tiny_model
        model.tokenizer = tiny_tokenizer

        # Small dataset
        dataset = [
            {"problem": "What is 1+1?", "answer": "2"},
            {"problem": "What is 2+2?", "answer": "4"},
            {"problem": "What is 3+3?", "answer": "6"},
            {"problem": "What is 4+4?", "answer": "8"},
            {"problem": "What is 5+5?", "answer": "10"},
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "elicitation"
            traces = generate_traces(model, dataset, sample_size=5, max_new_tokens=8)
            assert len(traces) >= 1

            filtered = filter_traces(traces, top_k=0.4)
            assert len(filtered) >= 1

            saved_model = retrain_model(
                model, filtered, output_path, lr=1e-3, epochs=1, batch_size=4
            )
            assert saved_model is model

    def test_elicitation_checkpoint(self, tiny_model, tiny_tokenizer):
        """Checkpoint file is created after loop iteration."""
        model = tiny_model
        model.tokenizer = tiny_tokenizer

        dataset = [
            {"problem": "What is 1+1?", "answer": "2"},
            {"problem": "What is 2+2?", "answer": "4"},
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "elicitation"

            # Run one iteration
            traces = generate_traces(model, dataset, sample_size=2, max_new_tokens=8)
            filtered = filter_traces(traces, top_k=0.5)
            retrain_model(model, filtered, output_path, epochs=2, batch_size=4)

            # Verify checkpoint file exists
            ckpts = list(output_path.glob("checkpoint_epoch_*.pt"))
            assert len(ckpts) == 2

            # Verify checkpoint loads
            state = torch.load(ckpts[0], map_location="cpu", weights_only=True)
            assert isinstance(state, dict)
            assert len(state) > 0

    def test_full_pipeline_jsonl_roundtrip(self, tiny_model, tiny_tokenizer):
        """Full pipeline: generate → filter → save JSONL → load → retrain."""
        model = tiny_model
        model.tokenizer = tiny_tokenizer

        dataset = [
            {"problem": "What is 1+1?", "answer": "2"},
            {"problem": "What is 2+2?", "answer": "4"},
        ]

        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = Path(tmpdir) / "elicitation"
            jsonl_path = output_path / "filtered.jsonl"

            # Generate and filter
            traces = generate_traces(model, dataset, sample_size=2, max_new_tokens=8)
            filtered = filter_traces(traces, top_k=0.5)

            # Save to JSONL
            save_filtered_traces(filtered, jsonl_path)

            # Load from JSONL and retrain
            loaded = load_filtered_traces(jsonl_path)
            assert len(loaded) > 0

            retrain_model(model, loaded, output_path, epochs=1, batch_size=4)

            # Verify output
            assert output_path.exists()


# ===================================================================
# Dataclass tests
# ===================================================================

class TestTraceDataclass:
    """Tests for the Trace dataclass."""

    def test_trace_creation(self):
        """Trace dataclass can be instantiated."""
        t = Trace(input_text="q", output_text="a", score=0.5)
        assert t.input_text == "q"
        assert t.output_text == "a"
        assert t.score == 0.5

    def test_trace_length_score(self):
        """length_score reflects output length."""
        short = Trace(input_text="", output_text="hi", score=0.0)
        long = Trace(input_text="", output_text="x " * 30, score=0.0)
        assert short.length_score < long.length_score

    def test_trace_token_count(self):
        """token_count is a positive int."""
        t = Trace(input_text="", output_text="a b c d", score=0.0)
        assert t.token_count == 4
