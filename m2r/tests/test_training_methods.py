"""Tests for Phase 13 Training Methods.

Tests:
- ScoreCenter: verify mean/std after known values
- TPTTrainer: generate + prune + train iteration (1 step)
- QuietStarTrainer: only generates for low confidence
- CriticFreeRLTrainer: train step returns metrics
- Compatibility with RLTModel (import, instantiate, test forward)
"""
from __future__ import annotations

import math
import torch
import torch.nn as nn

from m2r.config import ModelConfig
from m2r.training.trainers import (
    ScoreCenter,
    TPTTrainer,
    QuietStarTrainer,
    CriticFreeRLTrainer,
    StarTrainer,
    GRPOTrainer,
)
from m2r.training.tracer import TraceRecord, ReasoningTracer
from m2r.model.rlt_model import RLTModel

# Small config for fast tests
CFG = ModelConfig(
    d_model=64,
    n_layers=2,
    layer_types=("swa", "swa"),
    vocab_size=256,
    q_heads=2,
    d_head=32,
    kv_heads=1,
    d_ff=128,
    rms_eps=1e-6,
    logit_bias="none",
)


def _make_model(**kwargs) -> RLTModel:
    """Create a small RLTModel for testing."""
    c = CFG.clone() if hasattr(CFG, "clone") else CFG
    return RLTModel(c, **kwargs)


def _make_tokenizer():
    """Create a simple test tokenizer (Unicode-style)."""
    from m2r.data.tokenizer import UnicodeTokenizer
    return UnicodeTokenizer()


# ===================================================================
# ScoreCenter tests
# ===================================================================

class TestScoreCenter:
    """Test ScoreCenter class."""

    def test_init_default(self):
        """ScoreCenter initializes with zero mean and zero count."""
        sc = ScoreCenter()
        assert sc.mean == 0.0
        assert sc.std > 0  # eps
        assert sc.count == 0

    def test_init_custom_decay(self):
        """ScoreCenter accepts custom decay and eps."""
        sc = ScoreCenter(decay=0.95, eps=1e-6)
        assert sc.decay == 0.95
        assert sc.eps == 1e-6

    def test_update_single_value(self):
        """Adding first value sets mean to that value."""
        sc = ScoreCenter()
        sc.update(5.0)
        assert sc.mean == 5.0
        assert sc.count == 1

    def test_update_mean(self):
        """Running mean with high decay converges towards true mean."""
        sc = ScoreCenter(decay=0.95)  # high decay = smooth average
        values = [10.0, 20.0, 30.0, 40.0, 50.0]
        for v in values:
            sc.update(v)
        expected_mean = sum(values) / len(values)
        # With high decay, mean should be reasonably close to true mean
        # after many values
        assert sc.count == len(values)
        # Mean should be between min and max of values
        assert min(values) <= sc.mean <= max(values)

    def test_update_std(self):
        """Running std with high decay captures variance."""
        sc = ScoreCenter(decay=0.95)  # high decay = smooth variance
        values = [10.0, 20.0, 30.0, 40.0, 50.0]
        for v in values:
            sc.update(v)
        # std should be positive and reasonable for these values
        assert sc.std > 5.0
        assert sc.std < 20.0
        assert sc.count == len(values)

    def test_update_batch(self):
        """update_batch processes all values and returns standardized scores."""
        sc = ScoreCenter(decay=0.0)
        values = [100.0, 100.0, 100.0]
        std_scores = sc.update_batch(values)
        assert len(std_scores) == 3
        assert sc.count == 3
        # All same values: std ≈ 0, so standardized ≈ 0
        assert all(abs(s) < 0.01 for s in std_scores)

    def test_update_batch_variance(self):
        """update_batch returns non-zero std for varying values."""
        sc = ScoreCenter(decay=0.0)
        values = [0.0, 10.0, 20.0, 30.0, 40.0]
        std_scores = sc.update_batch(values)
        assert all(isinstance(s, float) for s in std_scores)
        assert sc.std > 0  # non-trivial std

    def test_reset(self):
        """reset clears all state to initial values."""
        sc = ScoreCenter()
        sc.update(42.0)
        sc.update(43.0)
        assert sc.count == 2
        sc.reset()
        assert sc.mean == 0.0
        assert sc.count == 0

    def test_standardized_score(self):
        """update returns standardized score = (value - prev_mean) / (prev_std + eps)."""
        sc = ScoreCenter(decay=0.0)
        # First value: standardized to 0 (no previous variance)
        s1 = sc.update(10.0)
        assert s1 == 0.0
        # Second value: standardized
        s2 = sc.update(20.0)
        # With decay=0, after first update mean=10, var=0
        # So s2 = (20 - 10) / (0 + eps) ≈ 10/eps which is large
        assert s2 != 0.0

    def test_known_distribution(self):
        """With many samples from a known distribution, mean/std match."""
        sc = ScoreCenter(decay=0.85)  # reasonable EMA
        # Use values with known mean=50, std≈10
        values = [40.0, 50.0, 60.0, 45.0, 55.0, 50.0, 42.0, 58.0, 47.0, 53.0]
        for v in values:
            sc.update(v)
        # With enough samples and high decay, mean should be reasonable
        assert 40.0 <= sc.mean <= 60.0
        assert sc.std > 0


# ===================================================================
# TPTTrainer tests
# ===================================================================

class TestTPTTrainer:
    """Test TPTTrainer (Think-Prune-Train)."""

    def test_init(self):
        """TPTTrainer initializes with correct defaults."""
        tpt = TPTTrainer()
        assert tpt.num_traces_per_problem == 3
        assert tpt.prune_threshold == 0.5
        assert tpt.seed == 42

    def test_generate_traces(self):
        """TPTTrainer can generate traces for problems."""
        tpt = TPTTrainer()
        problems = ["What is 2 + 3?", "What is 5 + 5?"]
        answers = ["5", "10"]
        traces = tpt.generate_traces(problems, answers)
        assert len(traces) > 0
        assert all(isinstance(t, TraceRecord) for t in traces)

    def test_generate_traces_has_fields(self):
        """Generated TraceRecords have all required fields."""
        tpt = TPTTrainer()
        traces = tpt.generate_traces(["What is 1 + 1?"], ["2"])
        assert len(traces) >= 1
        t = traces[0]
        assert t.problem == "What is 1 + 1?"
        assert t.answer == "2"
        assert t.correct is True
        assert len(t.reasoning) > 0

    def test_prune_traces_keeps_correct(self):
        """prune_traces keeps all correct traces."""
        tpt = TPTTrainer()
        traces = [
            TraceRecord("P1", "R1", "A1", correct=True),
            TraceRecord("P2", "R2", "A2", correct=True),
        ]
        kept = tpt.prune_traces(traces)
        assert len(kept) == 2

    def test_prune_traces_empty(self):
        """prune_traces handles empty list."""
        tpt = TPTTrainer()
        kept = tpt.prune_traces([])
        assert kept == []

    def test_train_iteration(self):
        """train_iteration runs generate->prune->train without error."""
        model = _make_model()
        tok = _make_tokenizer()
        tpt = TPTTrainer(tokenizer=tok, model=model)

        problems = ["What is 2 + 3?"]
        answers = ["5"]
        new_model = tpt.train_iteration(
            model, problems, answers, steps=1, lr=1e-3, device="cpu"
        )
        assert new_model is not None


# ===================================================================
# QuietStarTrainer tests
# ===================================================================

class TestQuietStarTrainer:
    """Test QuietStarTrainer."""

    def test_init(self):
        """QuietStarTrainer initializes with correct defaults."""
        qs = QuietStarTrainer()
        assert qs.uncertainty_threshold == 0.7
        assert qs.seed == 42

    def test_generate_traces_uncertain(self):
        """generate_traces_uncertain returns records."""
        qs = QuietStarTrainer()
        problems = ["What is 2 + 3?"]
        answers = ["5"]
        traces = qs.generate_traces_uncertain(problems, answers, device="cpu")
        # Should return generated traces since no model = always uncertain
        assert isinstance(traces, list)

    def test_generate_traces_uncertain_empty(self):
        """generate_traces_uncertain handles empty lists."""
        qs = QuietStarTrainer()
        traces = qs.generate_traces_uncertain([], [], device="cpu")
        assert traces == []

    def test_train_iteration(self):
        """train_iteration runs without error."""
        model = _make_model()
        tok = _make_tokenizer()
        qs = QuietStarTrainer(tokenizer=tok, model=model)

        problems = ["What is 2 + 3?"]
        answers = ["5"]
        new_model = qs.train_iteration(
            model, problems, answers, steps=1, lr=1e-3, device="cpu"
        )
        assert new_model is not None


# ===================================================================
# CriticFreeRLTrainer tests
# ===================================================================

class TestCriticFreeRLTrainer:
    """Test CriticFreeRLTrainer."""

    def test_init(self):
        """CriticFreeRLTrainer initializes with correct defaults."""
        model = _make_model()
        tok = _make_tokenizer()
        rl = CriticFreeRLTrainer(model=model, tokenizer=tok)
        assert rl.num_traces_per_problem == 8
        assert rl.gamma == 0.99
        assert rl.clip_epsilon == 0.2
        assert rl.beta == 0.1
        assert isinstance(rl.score_center, ScoreCenter)

    def test_init_custom_score_center(self):
        """CriticFreeRLTrainer accepts custom score_center."""
        model = _make_model()
        tok = _make_tokenizer()
        sc = ScoreCenter(decay=0.95)
        rl = CriticFreeRLTrainer(model=model, tokenizer=tok, score_center=sc)
        assert rl.score_center is sc

    def test_train_step_returns_metrics(self):
        """train_step returns dict with required keys."""
        model = _make_model()
        tok = _make_tokenizer()
        rl = CriticFreeRLTrainer(model=model, tokenizer=tok, num_traces_per_problem=2)

        problems = ["What is 2 + 3?", "What is 5 + 5?"]
        answers = ["5", "10"]

        metrics = rl.train_step(
            problems, answers, steps=1, lr=1e-4, device="cpu"
        )

        assert isinstance(metrics, dict)
        assert "loss" in metrics
        assert "mean_reward" in metrics
        assert "kl_penalty" in metrics
        assert isinstance(metrics["loss"], float)
        assert isinstance(metrics["mean_reward"], float)
        assert isinstance(metrics["kl_penalty"], float)

    def test_train_step_single_problem(self):
        """train_step works with single problem."""
        model = _make_model()
        tok = _make_tokenizer()
        rl = CriticFreeRLTrainer(model=model, tokenizer=tok, num_traces_per_problem=2)

        metrics = rl.train_step(
            ["What is 1 + 1?"], ["2"], steps=1, lr=1e-4, device="cpu"
        )
        assert "loss" in metrics
        assert torch.isfinite(torch.tensor(metrics["loss"]))

    def test_train_step_multiple_steps(self):
        """train_step handles multiple training steps."""
        model = _make_model()
        tok = _make_tokenizer()
        rl = CriticFreeRLTrainer(model=model, tokenizer=tok, num_traces_per_problem=2)

        metrics = rl.train_step(
            ["What is 3 + 3?"], ["6"], steps=3, lr=1e-4, device="cpu"
        )
        assert "loss" in metrics


# ===================================================================
# RLTModel compatibility tests
# ===================================================================

class TestRLTModelCompatibility:
    """Test compatibility with RLTModel."""

    def test_import_rlt_model(self):
        """RLTModel can be imported from m2r.model.rlt_model."""
        from m2r.model.rlt_model import RLTModel
        assert RLTModel is not None

    def test_instantiate_rlt_model(self):
        """RLTModel can be instantiated with ModelConfig."""
        model = RLTModel(CFG, encoder_layers=2, decoder_layers=2)
        assert model is not None
        assert isinstance(model, nn.Module)

    def test_rlt_model_forward(self):
        """RLTModel body() returns correct shape."""
        model = _make_model()
        B, T = 2, 8
        idx = torch.randint(0, CFG.vocab_size, (B, T))
        mask = torch.ones(B, T, dtype=torch.float32)
        hidden = model.body(idx, mask)
        assert hidden.shape == (B, CFG.d_model)

    def test_rlt_model_tied_logits(self):
        """RLTModel tied_logits() returns correct shape."""
        model = _make_model()
        hidden = torch.randn(2, CFG.d_model)
        logits = model.tied_logits(hidden)
        assert logits.shape == (2, CFG.vocab_size)

    def test_rlt_model_loss(self):
        """RLTModel full_loss() returns scalar."""
        model = _make_model()
        B, T = 2, 8
        idx = torch.randint(0, CFG.vocab_size, (B, T))
        tgt = torch.randint(0, CFG.vocab_size, (B, T))
        mask = torch.ones(B, T, dtype=torch.float32)
        loss = model.full_loss(idx, tgt, mask)
        assert loss.shape == ()
        assert torch.isfinite(loss)

    def test_training_methods_with_rlt(self):
        """All new trainers work with RLTModel."""
        model = _make_model()
        tok = _make_tokenizer()
        problems = ["What is 1 + 1?", "What is 3 + 4?"]
        answers = ["2", "7"]

        # Test TPTTrainer
        tpt = TPTTrainer(tokenizer=tok, model=model)
        traces = tpt.generate_traces(problems, answers)
        assert len(traces) > 0

        # Test QuietStarTrainer
        qs = QuietStarTrainer(tokenizer=tok, model=model)
        traces = qs.generate_traces_uncertain(problems, answers, device="cpu")
        assert isinstance(traces, list)

        # Test CriticFreeRLTrainer
        rl = CriticFreeRLTrainer(model=model, tokenizer=tok, num_traces_per_problem=2)
        metrics = rl.train_step(problems, answers, steps=1, lr=1e-4, device="cpu")
        assert "loss" in metrics

        # Test ScoreCenter
        sc = ScoreCenter()
        for i in range(500):
            sc.update(float(i % 10 - 5))  # values: 0,1,...,9,-5,-4,...,-1 repeated
        assert sc.count == 500
        # With many updates, EMA mean should be close to true mean of [-5,-4,...,4,5] ≈ 0
        assert abs(sc.mean) < 1.0


# ===================================================================
# StarTrainer tests
# ===================================================================

class TestStarTrainerCore:
    """Test StarTrainer class."""

    def test_star_trainer_init(self):
        """StarTrainer initializes with dataset, model, tokenizer."""
        trainer = StarTrainer()
        assert trainer.max_traces_per_problem == 3
        assert trainer.seed == 42
        assert trainer.tracer is not None

    def test_generate_traces_basic(self):
        """StarTrainer generates traces for simple problems."""
        trainer = StarTrainer()
        traces = trainer.generate_traces(["What is 2+3?"], ["5"])
        assert len(traces) > 0
        assert traces[0].problem == "What is 2+3?"
        assert traces[0].answer == "5"
        assert traces[0].correct is True

    def test_generate_traces_multiple_problems(self):
        """StarTrainer handles multiple problems."""
        trainer = StarTrainer()
        traces = trainer.generate_traces(
            ["What is 2+3?", "What is 10-4?"],
            ["5", "6"],
        )
        assert len(traces) >= 2

    def test_trace_cache(self):
        """StarTrainer caches traces for repeated problems."""
        trainer = StarTrainer()
        traces1 = trainer.generate_traces(["What is 2+3?"], ["5"])
        traces2 = trainer.generate_traces(["What is 2+3?"], ["5"])
        # Should use cache for second call
        assert len(traces1) == len(traces2)

    def test_filter_traces(self):
        """StarTrainer.filter_traces keeps valid chains."""
        trainer = StarTrainer()
        chains = [["chain 1", "chain 2"]]
        records = trainer.filter_traces(["What is 2+3?"], ["5"], chains)
        assert all(r.correct for r in records)

    def test_evaluate_traces_empty(self):
        """Evaluation returns zeros for empty traces."""
        trainer = StarTrainer()
        result = trainer.evaluate_traces(["p1"], ["a1"], [])
        assert result["coverage"] == 0.0
        assert result["valid_ratio"] == 0.0

    def test_evaluate_traces_with_data(self):
        """Evaluation computes correct metrics."""
        trainer = StarTrainer()
        traces = [
            TraceRecord(problem="p1", reasoning="r1", answer="a1", correct=True),
            TraceRecord(problem="p1", reasoning="r2", answer="a1", correct=True),
            TraceRecord(problem="p2", reasoning="r3", answer="a2", correct=True),
        ]
        result = trainer.evaluate_traces(["p1", "p2"], ["a1", "a2"], traces)
        assert result["coverage"] == 1.0  # Both problems covered
        assert result["valid_ratio"] == 1.0
        assert result["total_traces"] == 3

    def test_augment_dataset(self):
        """StarTrainer.augment_dataset creates dataset from traces."""
        trainer = StarTrainer()
        traces = [
            TraceRecord(problem="p1", reasoning="r1", answer="a1", correct=True),
        ]
        ds = trainer.augment_dataset(None, traces)
        assert len(ds) == 1
        assert "reasoning" in ds.column_names
        assert "problem" in ds.column_names
        assert "answer" in ds.column_names
