"""Tests for Phase 4a: ReasoningTracer (tinylab.training.tracer).

Tests:
- TraceRecord.full_text format
- ReasoningTracer init (default + custom)
- Trace generation (addition, subtraction, generic)
- Number extraction (integers, fractions)
- Operation detection (addition, subtraction, comparison)
- Filtering (heuristic mode, LLM mode)
- LLM mode error handling
"""

from __future__ import annotations


# ===================================================================
# TraceRecord tests
# ===================================================================


class TestTraceRecord:
    """Test TraceRecord class."""

    def test_full_text_format(self):
        """TraceRecord.full_text produces correct format."""
        from tinylab.training.tracer import TraceRecord

        rec = TraceRecord(
            problem="What is 2+2?",
            reasoning="2+2=4",
            answer="4",
            correct=True,
        )
        assert "2+2" in rec.full_text
        assert "4" in rec.full_text
        assert "Problem:" in rec.full_text
        assert "Answer:" in rec.full_text

    def test_full_text_contains_reasoning(self):
        """full_text includes the reasoning field at the top."""
        from tinylab.training.tracer import TraceRecord

        rec = TraceRecord(
            problem="What is 5+5?",
            reasoning="5 plus 5 equals 10",
            answer="10",
            correct=True,
        )
        assert rec.full_text.startswith("5 plus 5 equals 10")


# ===================================================================
# ReasoningTracer init tests
# ===================================================================


class TestReasoningTracerInit:
    """Test ReasoningTracer initialization."""

    def test_default_init(self):
        """ReasoningTracer initializes with defaults."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        assert tracer.mode == "heuristic"
        assert tracer.max_traces_per_problem == 3

    def test_custom_init(self):
        """ReasoningTracer accepts custom params."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer(
            mode="llm",
            max_traces_per_problem=5,
            seed=123,
        )
        assert tracer.mode == "llm"
        assert tracer.max_traces_per_problem == 5


# ===================================================================
# Trace generation tests
# ===================================================================


class TestTraceGeneration:
    """Test trace generation methods."""

    def test_addition_trace(self):
        """Tracer generates traces for addition problems."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        traces = tracer.trace("What is 2 plus 3?", "5")
        assert len(traces) > 0
        assert isinstance(traces[0], str)
        assert "Step" in traces[0]

    def test_subtraction_trace(self):
        """Tracer generates traces for subtraction problems."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        traces = tracer.trace("What is 10 minus 3?", "7")
        assert len(traces) > 0
        assert isinstance(traces[0], str)

    def test_generic_trace_always_produced(self):
        """A generic trace is always produced even for unknown operations."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        traces = tracer.trace("Compare 5 and 3", "5")
        assert len(traces) >= 1

    def test_max_traces_enforced(self):
        """Tracer respects max_traces_per_problem."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer(max_traces_per_problem=1)
        traces = tracer.trace("What is 2 plus 3?", "5")
        assert len(traces) <= 1

    def test_multiple_traces_default(self):
        """Default max_traces_per_problem produces up to 3 traces."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        traces = tracer.trace("What is 2 plus 3?", "5")
        assert len(traces) <= 3


# ===================================================================
# Number extraction tests
# ===================================================================


class TestNumberExtraction:
    """Test _extract_numbers method."""

    def test_extract_integers(self):
        """Tracer extracts integers from text."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        nums = tracer._extract_numbers("What is 2 plus 3?")
        assert 2.0 in nums
        assert 3.0 in nums

    def test_extract_fractions(self):
        """Tracer extracts fractions from text."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        nums = tracer._extract_numbers("Compare 1/2 and 3/4")
        assert 0.5 in nums
        assert 0.75 in nums

    def test_extract_single_number(self):
        """Tracer extracts a single number."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        nums = tracer._extract_numbers("What is 42?")
        assert 42.0 in nums

    def test_no_numbers(self):
        """Tracer returns empty list when no numbers found."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        nums = tracer._extract_numbers("What is the answer?")
        assert nums == []


# ===================================================================
# Operation detection tests
# ===================================================================


class TestOperationDetection:
    """Test _detect_operation method."""

    def test_detect_addition(self):
        """Tracer detects addition operations."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        assert tracer._detect_operation("What is 2 plus 3?") == "addition"

    def test_detect_subtraction(self):
        """Tracer detects subtraction operations."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        assert tracer._detect_operation("What is 10 minus 3?") == "subtraction"

    def test_detect_comparison(self):
        """Tracer detects comparison operations."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        assert tracer._detect_operation("Compare 5 and 3") == "comparison"

    def test_detect_multiplication(self):
        """Tracer detects multiplication operations."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        assert tracer._detect_operation("What is 3 times 4?") == "multiplication"

    def test_detect_division(self):
        """Tracer detects division operations."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        assert tracer._detect_operation("What is 10 divided by 2?") == "division"

    def test_fallback_to_comparison(self):
        """Undetectable operations fall back to comparison."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer()
        assert tracer._detect_operation("Something random") == "comparison"


# ===================================================================
# Filtering tests
# ===================================================================


class TestFiltering:
    """Test filter method."""

    def test_filter_heuristic_mode(self):
        """In heuristic mode, filter returns all chains."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer(mode="heuristic")
        chains = ["chain 1", "chain 2"]
        result = tracer.filter(chains, "42")
        assert result == chains

    def test_filter_llm_mode_missing_answer(self):
        """In LLM mode, filter requires answer in chain."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer(mode="llm")
        chains = ["some reasoning without the answer"]
        result = tracer.filter(chains, "42")
        assert len(result) == 0

    def test_filter_llm_mode_contains_answer(self):
        """In LLM mode, filter keeps chains with the answer and keywords."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer(mode="llm")
        chains = ["The answer is 42 because..."]
        result = tracer.filter(chains, "42")
        assert len(result) == 1

    def test_filter_llm_mode_no_keyword(self):
        """In LLM mode, chains without answer keywords are filtered out."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer(mode="llm")
        chains = ["42 is the answer to everything"]
        result = tracer.filter(chains, "42")
        # "42" is in the chain but no keyword like "the answer is"
        assert len(result) == 0


# ===================================================================
# LLM mode tests
# ===================================================================


class TestLLMMode:
    """Test LLM mode behavior."""

    def test_llm_mode_raises(self):
        """LLM mode raises RuntimeError when not configured."""
        from tinylab.training.tracer import ReasoningTracer

        tracer = ReasoningTracer(mode="llm")
        try:
            tracer.trace("What is 2+2?", "4")
            assert False, "Should have raised"
        except RuntimeError as e:
            assert "LLM mode" in str(e)
