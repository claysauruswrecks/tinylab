"""Tests for Suite 16: four_axis_component — 11 components across 4 axes.

Suite 16 benchmarks: BottleneckFFN, QKNorm, CastedLinear, VectorizedLinearAttention,
BandedSlidingWindowAttention, SpectralNormedLinear, ScalarRMSNorm, PoolAttention,
MoRRouter, LoopBlock, AdaptiveSoftmaxHead.

Each component is tested with forward pass timing and loss computation.
"""

import pytest


@pytest.fixture(scope="module")
def suite_results():
    """Run Suite 16 once and cache results for all tests."""
    from m2r.bench.suites.four_axis_component import run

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
]


class TestFourAxisComponentRun:
    """Tests for the Suite 16 run() function."""

    def test_run_returns_dict(self, suite_results):
        """run() returns a dict."""
        assert isinstance(suite_results, dict)

    def test_run_returns_status_pass(self, suite_results):
        """run() returns status == 'pass' on success."""
        assert suite_results.get("status") == "pass"

    def test_run_has_all_11_components(self, suite_results):
        """All 11 component keys are present in results."""
        for comp in COMPONENTS:
            key = f"{comp}_forward_ms"
            assert key in suite_results, f"Missing {key}"

    def test_run_has_axis_tok_s(self, suite_results):
        """axis_tok_s dict is present."""
        assert "axis_tok_s" in suite_results
        assert isinstance(suite_results["axis_tok_s"], dict)

    def test_run_has_axis_loss_step(self, suite_results):
        """axis_loss_step dict is present."""
        assert "axis_loss_step" in suite_results
        assert isinstance(suite_results["axis_loss_step"], dict)

    def test_run_has_axis_l3_cache_mb(self, suite_results):
        """axis_l3_cache_mb dict is present."""
        assert "axis_l3_cache_mb" in suite_results
        assert isinstance(suite_results["axis_l3_cache_mb"], dict)

    def test_run_has_axis_tps_lps(self, suite_results):
        """axis_tps_lps dict is present."""
        assert "axis_tps_lps" in suite_results
        assert isinstance(suite_results["axis_tps_lps"], dict)

    def test_run_with_none_config(self, suite_results):
        """run(None) works same as run()."""
        from m2r.bench.suites.four_axis_component import run

        result = run(None)
        assert result["status"] == "pass"

    def test_run_with_empty_config(self, suite_results):
        """run({}) works same as run()."""
        from m2r.bench.suites.four_axis_component import run

        result = run({})
        assert result["status"] == "pass"


class TestAxisThroughput:
    """Tests for axis_tok_s (throughput in tok/s)."""

    def test_tok_s_values_positive(self, suite_results):
        """Throughput values > 0 for successful components."""
        axis = suite_results["axis_tok_s"]
        for comp in COMPONENTS:
            val = axis.get(comp, 0)
            assert val > 0, f"{comp} throughput should be > 0, got {val}"

    def test_tok_s_all_components_present(self, suite_results):
        """All 11 components appear in axis_tok_s."""
        axis = suite_results["axis_tok_s"]
        for comp in COMPONENTS:
            assert comp in axis, f"Missing {comp} in axis_tok_s"


class TestAxisLoss:
    """Tests for axis_loss_step (loss per step)."""

    def test_loss_values_positive(self, suite_results):
        """Loss values > 0 for successful components."""
        axis = suite_results["axis_loss_step"]
        for comp in COMPONENTS:
            val = axis.get(comp, 0)
            assert val > 0, f"{comp} loss should be > 0, got {val}"

    def test_loss_all_components_present(self, suite_results):
        """All 11 components appear in axis_loss_step."""
        axis = suite_results["axis_loss_step"]
        for comp in COMPONENTS:
            assert comp in axis, f"Missing {comp} in axis_loss_step"


class TestAxisL3Cache:
    """Tests for axis_l3_cache_mb (L3 cache pressure in MB)."""

    def test_l3_values_non_negative(self, suite_results):
        """L3 cache values >= 0 for all components."""
        axis = suite_results["axis_l3_cache_mb"]
        for comp in COMPONENTS:
            key = f"{comp}_mb"
            assert key in axis, f"Missing {key}"
            val = axis[key]
            assert val >= 0, f"{key} should be >= 0, got {val}"

    def test_l3_all_components_present(self, suite_results):
        """All 11 components appear in axis_l3_cache_mb (with _mb suffix)."""
        axis = suite_results["axis_l3_cache_mb"]
        for comp in COMPONENTS:
            key = f"{comp}_mb"
            assert key in axis, f"Missing {key}"


class TestAxisTPSLPS:
    """Tests for axis_tps_lps (throughput/loss ratio)."""

    def test_tps_lps_values_non_negative(self, suite_results):
        """TPS/LPS ratio >= 0 for all components."""
        axis = suite_results["axis_tps_lps"]
        for comp in COMPONENTS:
            val = axis.get(comp, -1)
            assert val >= 0, f"{comp} TPS/LPS should be >= 0, got {val}"

    def test_tps_lps_all_components_present(self, suite_results):
        """All 11 components appear in axis_tps_lps."""
        axis = suite_results["axis_tps_lps"]
        for comp in COMPONENTS:
            assert comp in axis, f"Missing {comp} in axis_tps_lps"


class TestAxisKeysMatchComponents:
    """Tests that all axes contain exactly the 11 components."""

    def test_all_axes_have_same_components(self, suite_results):
        """All 4 axes contain the same set of 11 component names."""
        axis_tok_s = set(suite_results["axis_tok_s"].keys())
        axis_loss = set(suite_results["axis_loss_step"].keys())
        axis_l3 = {k.replace("_mb", "") for k in suite_results["axis_l3_cache_mb"].keys()}
        axis_tps_lps = set(suite_results["axis_tps_lps"].keys())

        assert axis_tok_s == set(COMPONENTS), f"tok_s mismatch: {axis_tok_s}"
        assert axis_loss == set(COMPONENTS), f"loss mismatch: {axis_loss}"
        assert axis_l3 == set(COMPONENTS), f"l3 mismatch: {axis_l3}"
        assert axis_tps_lps == set(COMPONENTS), f"tps_lps mismatch: {axis_tps_lps}"


class TestComponentTimings:
    """Tests that specific component forward_ms values exist and are finite."""

    def _check_timing(self, suite_results, comp):
        """Helper to check a component's forward_ms is present and finite."""
        key = f"{comp}_forward_ms"
        assert key in suite_results, f"Missing {key}"
        val = suite_results[key]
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
