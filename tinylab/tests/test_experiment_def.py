"""Tests for ExperimentDef serialization and slotted dataclass handling.

Covers the bugs fixed in commit eaa41a4 (vars/to_dict crash on slotted dataclass)
and commit 00be6d4 (select_fastest AttributeError on GridMetricRow).
"""

from __future__ import annotations

import dataclasses

import pytest

from tinylab.bench.runners.experiment_def import ExperimentDef


def _make_exp(
    name: str = "test-exp",
    model: str = "v0",
    d_model: int = 128,
    n_layers: int = 2,
    total_tokens: int = 100000,
    lr: float = 0.0003,
    warmup: int = 2000,
    seq_len: int = 4096,
    window: int = 64,
    data_source: str = "local",
    data_file: str = "~/.cache/huggingface/hub/datasets--littlelearner--LittleCurriculum-Chat/snapshots/16eaf620a5aa6da48ec766a37f3538df4e884293/math.parquet",
    tokenizer_type: str = "bpe",
) -> ExperimentDef:
    """Helper to create a minimal ExperimentDef."""
    return ExperimentDef(
        name=name,
        model=model,
        d_model=d_model,
        n_layers=n_layers,
        total_tokens=total_tokens,
        lr=lr,
        warmup=warmup,
        seq_len=seq_len,
        window=window,
        data_source=data_source,
        data_file=data_file,
        tokenizer_type=tokenizer_type,
    )


# ── Slots ──────────────────────────────────────────────────────────

class TestExperimentDefSlots:
    """Verify ExperimentDef is a slotted dataclass (no __dict__)."""

    def test_has_slots(self) -> None:
        exp = _make_exp()
        assert hasattr(exp, "__slots__")

    def test_no_dict(self) -> None:
        exp = _make_exp()
        assert not hasattr(exp, "__dict__")

    def test_vars_raises(self) -> None:
        """vars() must fail on slotted dataclass (the original bug)."""
        exp = _make_exp()
        with pytest.raises(TypeError):
            vars(exp)


# ── to_dict ────────────────────────────────────────────────────────

class TestExperimentDefToDict:
    """Test to_dict serialization correctness."""

    def test_to_dict_returns_dict(self) -> None:
        exp = _make_exp()
        d = exp.to_dict()
        assert isinstance(d, dict)

    def test_to_dict_contains_required_fields(self) -> None:
        exp = _make_exp(name="my-test", d_model=256)
        d = exp.to_dict()
        assert d["name"] == "my-test"
        assert d["d_model"] == 256
        assert d["model"] == "v0"

    def test_to_dict_excludes_none_values(self) -> None:
        """Fields with None default must not appear in the dict."""
        exp = _make_exp()
        d = exp.to_dict()
        # weight_decay, grad_clip, dtype all default to None
        assert "weight_decay" not in d
        assert "grad_clip" not in d
        assert "dtype" not in d

    def test_to_dict_excludes_empty_lists(self) -> None:
        """Fields set to [] must not appear in the dict."""
        exp = _make_exp()
        d = exp.to_dict()
        for field in dataclasses.fields(exp):
            val = getattr(exp, field.name)
            if val == []:
                assert field.name not in d

    def test_to_dict_preserves_all_non_none_values(self) -> None:
        """Every non-None, non-empty field must round-trip."""
        exp = _make_exp()
        d = exp.to_dict()
        for field in dataclasses.fields(exp):
            val = getattr(exp, field.name)
            if val is not None and val != []:
                assert field.name in d
                assert d[field.name] == val

    def test_from_dict_round_trip(self) -> None:
        """from_dict → to_dict should preserve all values."""
        exp = _make_exp(name="round-trip", d_model=512)
        d = exp.to_dict()
        exp2 = ExperimentDef.from_dict(d)
        d2 = exp2.to_dict()
        for k, v in d.items():
            assert d2[k] == v, f"Mismatch on {k}: {d2[k]} != {v}"


# ── Token override (the original vars() crash) ─────────────────────

class TestExperimentDefTokenOverride:
    """Verify token override via to_dict (replaces the broken vars() call)."""

    def test_token_override_via_dict(self) -> None:
        """New ExperimentDef with overridden tokens using to_dict()."""
        exp = _make_exp(total_tokens=100000)
        new_tokens = 200000
        new_exp = ExperimentDef(**{**exp.to_dict(), "total_tokens": new_tokens})
        assert new_exp.total_tokens == new_tokens
        assert new_exp.name == exp.name
        assert new_exp.model == exp.model

    def test_token_override_preserves_other_fields(self) -> None:
        """Token override must not change other fields."""
        exp = _make_exp(name="original", d_model=512, n_layers=4)
        new_exp = ExperimentDef(**{**exp.to_dict(), "total_tokens": 999999})
        assert new_exp.name == "original"
        assert new_exp.d_model == 512
        assert new_exp.n_layers == 4

    def test_no_token_override_returns_same_value(self) -> None:
        """If token already matches, to_dict should not change it."""
        exp = _make_exp(total_tokens=500000)
        d = exp.to_dict()
        assert d["total_tokens"] == 500000
