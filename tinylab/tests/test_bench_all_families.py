"""Tests for bench_all_families.py — component and family benchmark correctness."""

from __future__ import annotations

import pytest
import torch

from tinylab.bench.suites.bench_all_families import build_model, run, _body_with_mask


class TestBuildModel:
    """Test that each model family builds correctly."""

    @pytest.mark.parametrize("family", [
        "v0", "v1", "v2", "hybrid", "sandwich",
        "rlt", "coconut", "lotus",
        "codi", "simcot", "fprm", "best_block",
        "chain_pool", "spec_router", "ultra",
    ])
    def test_build_all_families(self, family: str) -> None:
        """Each family should build without error at d=64, 1 layer."""
        model, mask = build_model(family, d_model=64, n_layers=1)
        assert model is not None
        assert isinstance(model, torch.nn.Module)

    def test_build_composition(self) -> None:
        """Composition family requires n_layers >= 3."""
        model, mask = build_model("composition", d_model=64, n_layers=3)
        assert model is not None
        assert isinstance(model, torch.nn.Module)

    def test_v0_returns_mask(self) -> None:
        """v0 family should return a mask tensor."""
        model, mask = build_model("v0", d_model=64, n_layers=1)
        assert mask is not None
        assert isinstance(mask, torch.Tensor)

    def test_v1_returns_no_mask(self) -> None:
        """v1 family should return None mask (computes internally)."""
        model, mask = build_model("v1", d_model=64, n_layers=1)
        assert mask is None


class TestBodyWithMask:
    """Test _body_with_mask helper."""

    def test_body_with_mask_calls_body(self) -> None:
        """Should call model.body(idx, mask)."""
        model, mask = build_model("v0", d_model=64, n_layers=1)
        idx = torch.randint(0, 512, (1, 16))
        result = _body_with_mask(model, idx, mask)
        assert isinstance(result, torch.Tensor)

    def test_body_without_mask(self) -> None:
        """Should call model.body(idx, None) when mask is None."""
        model, _ = build_model("v1", d_model=64, n_layers=1)
        idx = torch.randint(0, 512, (1, 16))
        result = _body_with_mask(model, idx, None)
        assert isinstance(result, torch.Tensor)


class TestRunSmoke:
    """Smoke test: run() with tiny dims should complete."""

    def test_run_smoke(self) -> None:
        """run() with 1 family, 1 seq, 1 step should complete."""
        results = run({
            "seq_lens": [64],
            "d_model": 64,
            "n_layers": 1,
            "n_steps": 1,
        })
        assert len(results) > 0
        # All families should have status "ok" or "error" (not crash)
        for name, res in results.items():
            assert hasattr(res, "status")
            assert res.status in ("ok", "error")

    def test_run_has_backward_fields(self) -> None:
        """run() results should include backward_ms and backward_tok_s."""
        results = run({
            "seq_lens": [64],
            "d_model": 64,
            "n_layers": 1,
            "n_steps": 3,
        })
        for name, res in results.items():
            if res.status == "ok":
                for seq_key, seq_res in res.seq_results.items():
                    assert hasattr(seq_res, "backward_ms")
                    assert hasattr(seq_res, "backward_tok_s")
                    assert seq_res.backward_ms > 0
                    assert seq_res.backward_tok_s > 0

    def test_run_v0_results(self) -> None:
        """v0 family should complete with valid metrics."""
        results = run({
            "seq_lens": [64],
            "d_model": 64,
            "n_layers": 1,
            "n_steps": 3,
        })
        v0 = results.get("v0")
        assert v0 is not None
        assert v0.status == "ok"
        # Key is formatted as seq_{seq_len}_d{d_model}_l{n_layers}_w{window}_...
        v0_seq = next(iter(v0.seq_results.values()))
        assert v0_seq.forward_ms > 0
        assert v0_seq.backward_ms > 0
        assert v0_seq.tok_s > 0
        assert v0_seq.backward_tok_s > 0
