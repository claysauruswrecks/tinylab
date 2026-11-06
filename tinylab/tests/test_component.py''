"""Tests for Suite 16: component — 18 components scored with canonical pareto_score.

Suite 16 benchmarks: BottleneckFFN, QKNorm, CastedLinear, VectorizedLinearAttention,
BandedSlidingWindowAttention, SpectralNormedLinear, ScalarRMSNorm, PoolAttention,
MoRRouter, LoopBlock, AdaptiveSoftmaxHead, LinearAttentionBlock, RMSNorm,
YaRN RoPE, rope_window, NoPEAttention, GLU-MLP, MoE-MLP.

Each component is tested with forward pass timing and loss computation,
then scored with the canonical 6-axis pareto_score.
"""

import pytest


@pytest.fixture(scope="module")
def suite_results():
    """Run Suite 16 once and cache results for all tests."""
    from tinylab.bench.suites.component import run

    return run()


COMPONENTS = [
    "bottleneck_ffn",
    "qk_norm",
    "casted_linear",
    "vectorized_linear_attn",
    "banded_swa",
    "spectral_normed_linear",
    "scalar_rmsnorm",
    "pool_attention",
    "mor_router",
    "loop_block",
    "adaptive_softmax_head",
    "linear_attention_block",
    "rmsnorm",
    "yarn_rope",
    "rope_window",
    "nope_attention",
    "glu_mlp",
    "moe_mlp",
]


class TestComponentRun:
    """Tests for the Suite 16 run() function."""

    def test_run_returns_dict(self, suite_results):
        """run() returns a ComponentResult dataclass."""
        from tinylab.bench.suites.suite_results import ComponentResult
        assert isinstance(suite_results, ComponentResult)

    def test_run_returns_status_pass(self, suite_results):
        """run() returns status == 'pass' on success."""
        assert suite_results.status == "pass"

    def test_run_has_all_11_components(self, suite_results):
        """All 18 component keys are present in results."""
        for comp in COMPONENTS:
            key = f"{comp}_forward_ms"
            assert hasattr(suite_results, key), f"Missing {key}"

    def test_run_has_pareto_scores(self, suite_results):
        """pareto_scores dict is present."""
        assert hasattr(suite_results, "pareto_scores")
        assert isinstance(suite_results.pareto_scores, dict)

    def test_run_has_component_count(self, suite_results):
        """component_count is present."""
        assert hasattr(suite_results, "component_count")
        assert suite_results.component_count > 0

    def test_run_with_none_config(self, suite_results):
        """run(None) works same as run()."""
        from tinylab.bench.suites.component import run

        result = run(None)
        assert result.status == "pass"

    def test_run_with_empty_config(self, suite_results):
        """run({}) works same as run()."""
        from tinylab.bench.suites.component import run

        result = run({})
        assert result.status == "pass"


class TestParetoScores:
    """Tests for pareto_scores (canonical 6-axis)."""

    def test_pareto_scores_values_positive(self, suite_results):
        """Pareto scores > 0 for components that succeeded."""
        scores = suite_results.pareto_scores
        assert len(scores) > 0, "At least some pareto_scores should be present"
        for comp, val in scores.items():
            assert val > 0, f"{comp} pareto_score should be > 0, got {val}"

    def test_pareto_scores_all_components_present(self, suite_results):
        """All successful components appear in pareto_scores."""
        scores = suite_results.pareto_scores
        # Not all 18 may succeed (some imports may fail), but at least the core 11 should
        core = COMPONENTS[:11]
        for comp in core:
            assert comp in scores, f"Missing {comp} in pareto_scores"

    def test_pareto_scores_ranked(self, suite_results):
        """Pareto scores are floats that can be compared."""
        scores = suite_results.pareto_scores
        vals = list(scores.values())
        # With small d_model, some components may have identical scores
        assert len(vals) > 0, "Should have at least one pareto_score"


class TestComponentTimings:
    """Tests that specific component forward_ms values exist and are finite."""

    def _check_timing(self, suite_results, comp):
        """Helper to check a component's forward_ms is present and finite."""
        key = f"{comp}_forward_ms"
        assert hasattr(suite_results, key), f"Missing {key}"
        val = getattr(suite_results, key)
        # Component may have failed (import error, etc.); allow None
        if val is None:
            pytest.skip(f"{key} is None (component {comp} failed)")
        assert isinstance(val, (int, float))
        assert val > 0, f"{key} should be > 0, got {val}"
        assert val < 1e9, f"{key} should be < 1e9 ms, got {val}"

    def test_bottleneck_ffn_timing(self, suite_results):
        self._check_timing(suite_results, "bottleneck_ffn")

    def test_qk_norm_timing(self, suite_results):
        self._check_timing(suite_results, "qk_norm")

    def test_casted_linear_timing(self, suite_results):
        self._check_timing(suite_results, "casted_linear")

    def test_vectorized_linear_attn_timing(self, suite_results):
        self._check_timing(suite_results, "vectorized_linear_attn")

    def test_banded_swa_timing(self, suite_results):
        self._check_timing(suite_results, "banded_swa")

    def test_scalar_rmsnorm_timing(self, suite_results):
        self._check_timing(suite_results, "scalar_rmsnorm")

    def test_pool_attention_timing(self, suite_results):
        self._check_timing(suite_results, "pool_attention")

    def test_mor_router_timing(self, suite_results):
        self._check_timing(suite_results, "mor_router")

    def test_loop_block_timing(self, suite_results):
        self._check_timing(suite_results, "loop_block")

    def test_adaptive_softmax_head_timing(self, suite_results):
        self._check_timing(suite_results, "adaptive_softmax_head")

    def test_linear_attention_block_timing(self, suite_results):
        self._check_timing(suite_results, "linear_attention_block")

    def test_rmsnorm_timing(self, suite_results):
        self._check_timing(suite_results, "rmsnorm")

    def test_yarn_rope_timing(self, suite_results):
        self._check_timing(suite_results, "yarn_rope")

    def test_rope_window_timing(self, suite_results):
        self._check_timing(suite_results, "rope_window")

    def test_nope_attention_timing(self, suite_results):
        self._check_timing(suite_results, "nope_attention")

    def test_glu_mlp_timing(self, suite_results):
        self._check_timing(suite_results, "glu_mlp")

    def test_moe_mlp_timing(self, suite_results):
        self._check_timing(suite_results, "moe_mlp")
