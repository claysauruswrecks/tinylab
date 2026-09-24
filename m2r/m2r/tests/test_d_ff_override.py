"""Tests for d_ff_override in ModelConfig.

Verifies:
1. d_ff_override reduces d_ff in the config
2. stored_params() reflects the reduced d_ff
3. from_dict/to_dict round-trips d_ff_override
4. Model trains with reduced d_ff
"""
import torch

from m2r.config import ModelConfig
from m2r.model.core import Model


def test_d_ff_override_default():
    """Default d_ff=640 when d_ff_override is None."""
    c = ModelConfig()
    assert c.d_ff == 640
    assert c.d_ff_override is None


def test_d_ff_override_applied():
    """d_ff_override=256 sets d_ff=256 in __post_init__."""
    c = ModelConfig(d_ff_override=256)
    assert c.d_ff == 256
    assert c.d_ff_override == 256


def test_d_ff_override_512():
    """d_ff_override=512 sets d_ff=512."""
    c = ModelConfig(d_ff_override=512)
    assert c.d_ff == 512


def test_d_ff_override_params():
    """stored_params() decreases with reduced d_ff."""
    c_default = ModelConfig()
    c_reduced = ModelConfig(d_ff_override=256)

    params_default = c_default.stored_params()
    params_reduced = c_reduced.stored_params()

    assert params_reduced < params_default, (
        f"Reduced params {params_reduced} should be < default {params_default}"
    )
    # d_ff=640 -> d_ff=256 reduces MLP params by (640-256)*d_model*3 per layer
    # = 384*256*3*6 = 1,769,472 params saved
    expected_diff = 3 * (640 - 256) * c_default.d_model * c_default.n_layers
    assert params_default - params_reduced == expected_diff, (
        f"Param diff {params_default - params_reduced} != expected {expected_diff}"
    )


def test_d_ff_override_roundtrip():
    """from_dict(to_dict(...)) preserves d_ff_override."""
    c = ModelConfig(d_ff_override=384)
    d = c.to_dict()
    assert d["d_ff_override"] == 384
    assert d["d_ff"] == 384

    c2 = ModelConfig.from_dict(d)
    assert c2.d_ff == 384
    assert c2.d_ff_override == 384


def test_model_trains_with_reduced_d_ff():
    """Model with d_ff_override=256 trains without errors."""
    c = ModelConfig(
        d_ff_override=256,
        n_layers=2,
        layer_types=("swa", "lin"),
        d_model=64,
        d_ff=256,  # must match override in constructor
        window=32,
        q_heads=2,
        d_head=32,
        kv_heads=1,
        d_state=16,
        vocab_size=1024,
        rms_eps=1e-6,
        rope_base=10000.0,
        readout="tied",
        logit_bias="none",
    )

    model = Model(c)
    idx = torch.randint(0, 1024, (1, 64))
    mask = None

    # Forward
    h = model.body(idx, mask)
    assert h.shape == (1, 64, 64)

    # Backward
    loss = h.mean()
    loss.backward()

    # Check gradients
    has_grad = any(p.grad is not None and p.grad.abs().sum() > 0
                   for p in model.parameters())
    assert has_grad, "No gradients computed with d_ff=256"


if __name__ == "__main__":
    tests = [
        ("d_ff_override_default", test_d_ff_override_default),
        ("d_ff_override_applied", test_d_ff_override_applied),
        ("d_ff_override_512", test_d_ff_override_512),
        ("d_ff_override_params", test_d_ff_override_params),
        ("d_ff_override_roundtrip", test_d_ff_override_roundtrip),
        ("model_trains_with_reduced_d_ff", test_model_trains_with_reduced_d_ff),
    ]

    for name, fn in tests:
        try:
            fn()
            print(f"  {name}: PASS")
        except Exception as e:
            print(f"  {name}: FAIL — {e}")
            raise

    print("\nAll tests passed!")
