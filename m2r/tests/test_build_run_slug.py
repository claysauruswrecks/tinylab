"""Tests for build_run_slug() in bench/runners/launch.py.

The slug-building logic was previously duplicated between build_train_args()
and run_experiment(), which caused metrics harvesting to break.  This test
module verifies the extracted helper produces correct, deterministic slugs.
"""

import pytest

from m2r.bench.runners.launch import build_run_slug


def _base_experiment(model="v0"):
    """Return a minimal experiment dict."""
    return {"model": model}


# -- Basic slug construction --


def test_slug_with_all_sweep_keys():
    exp = {
        "model": "v0",
        "d_model": 256,
        "n_layers": 8,
        "window": 256,
        "lr": 0.0003,
        "dtype": "bf16",
        "seq_len": 4096,
        "seq_len_cap": 4096,
        "tokens_per_step": 256,
        "warmup": 2000,
    }
    slug = build_run_slug(exp)
    # model comes first, then sweep keys in sorted order
    assert slug.startswith("v0-")
    # all keys present
    assert "d_model256" in slug
    assert "n_layers8" in slug
    assert "window256" in slug
    assert "lr0.0003" in slug
    assert "dtypebf16" in slug


def test_slug_with_boolean_true():
    exp = {"model": "v0", "reasoning_mode": True}
    slug = build_run_slug(exp)
    # reasoning_mode=True appends "reason" (not "reasoning_mode")
    assert "reason" in slug


def test_slug_with_boolean_false():
    exp = {"model": "v0", "reasoning_mode": False}
    slug = build_run_slug(exp)
    assert "reasoning_mode" not in slug


def test_slug_with_list_value():
    exp = {"model": "v1", "layer_types": ["linear", "mlp", "rope"]}
    slug = build_run_slug(exp)
    # key is prepended: "layer_typeslinear-mlp-rope"
    assert "layer_typeslinear-mlp-rope" in slug


def test_slug_with_synthetic_data():
    exp = {
        "model": "v0",
        "data_file": "data/synthetic/arithmetic.csv",
    }
    slug = build_run_slug(exp)
    assert "synthetic" in slug


def test_slug_deterministic():
    exp = {
        "model": "v0-coconut",
        "d_model": 128,
        "latent_tokens": 8,
        "coconut": True,
    }
    slug1 = build_run_slug(exp)
    slug2 = build_run_slug(exp)
    assert slug1 == slug2


def test_slug_no_reasoning_mode():
    exp = {"model": "v0"}
    slug = build_run_slug(exp)
    assert "reason" not in slug


def test_slug_flag_coconut():
    exp = {"model": "v0-coconut", "coconut": True, "latent_tokens": 4}
    slug = build_run_slug(exp)
    assert "lat4" in slug


def test_slug_flag_fprm():
    exp = {"model": "v0-fprm", "fprm": True, "fp_thresh": 0.1, "max_iter": 3}
    slug = build_run_slug(exp)
    assert "q0.1" in slug
    assert "iter3" in slug


def test_slug_flag_moe_routing():
    exp = {"model": "v0", "moe_routing": True, "moe_routes": 4}
    slug = build_run_slug(exp)
    assert "moe" in slug


def test_slug_flag_fixed_init():
    exp = {"model": "v0", "fixed_init": True}
    slug = build_run_slug(exp)
    assert "fixed_init" in slug


def test_slug_empty_extras():
    exp = {"model": "v0"}
    slug = build_run_slug(exp)
    assert slug == "v0"


def test_slug_model_first():
    exp = {"model": "v1-allswa", "d_model": 256, "n_layers": 6}
    slug = build_run_slug(exp)
    assert slug.startswith("v1-allswa-")
