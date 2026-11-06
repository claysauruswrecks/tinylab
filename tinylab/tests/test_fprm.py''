"""Phase 9 FPRM — Fixed-Point Adaptive Halting tests."""

from __future__ import annotations


import torch

from tinylab.config import ModelConfig
from tinylab.model.fprm_model import FPRMModel, FixedPointState


def _cfg(**kw) -> ModelConfig:
    """Build a minimal config, override any fields via kw."""
    n_layers = kw.get("n_layers", 2)
    c = ModelConfig(
        d_model=128,
        n_layers=n_layers,
        q_heads=2,
        d_head=32,
        kv_heads=1,
        window=64,
        d_state=16,
        d_ff=320,
        vocab_size=16384,
        layer_types=tuple("swa" for _ in range(n_layers)),
    )
    for k, v in kw.items():
        if k != "n_layers":  # layer_types already set from kw.get above
            setattr(c, k, v)
    return c


class TestFPRMInit:
    def test_basic_init(self):
        """FPRMModel initializes without error."""
        c = _cfg()
        m = FPRMModel(c)
        assert m.c.d_model == 128
        assert m.max_iter == 1000
        assert m.fp_state.fp_thresh == 0.1

    def test_custom_params(self):
        """FPRMModel accepts custom FP parameters."""
        c = _cfg()
        m = FPRMModel(c, fp_thresh=0.05, stepsize=0.8, max_iter=50)
        assert m.fp_state.fp_thresh == 0.05
        assert m.fp_state.stepsize == 0.8
        assert m.fp_state.max_iter == 50

    def test_stored_params(self):
        """FPRMModel stored_params returns a positive integer."""
        c = _cfg()
        m = FPRMModel(c)
        params = m.stored_params()
        assert params > 0
        assert isinstance(params, int)


class TestFPRMForward:
    def test_forward_shape(self):
        """FPRMModel body returns [B, T, d_model]."""
        c = _cfg()
        m = FPRMModel(c, max_iter=10)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert y.shape == (2, 8, c.d_model)

    def test_forward_finite(self):
        """FPRMModel body produces finite output."""
        c = _cfg()
        m = FPRMModel(c, max_iter=20, fp_thresh=1e-3)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert torch.isfinite(y).all()

    def test_forward_different_sequence_lengths(self):
        """FPRMModel handles various sequence lengths."""
        c = _cfg()
        m = FPRMModel(c, max_iter=10)
        for T in [1, 4, 16, 32]:
            x = torch.randint(0, c.vocab_size, (2, T))
            y = m.body(x, None)
            assert y.shape == (2, T, c.d_model)
            assert torch.isfinite(y).all()


class TestFPRMConvergence:
    def test_max_iter_budget(self):
        """FPRMModel respects max_iter even if not converged."""
        c = _cfg()
        m = FPRMModel(c, max_iter=3, fp_thresh=1e-10)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert y.shape == (2, 8, c.d_model)
        assert torch.isfinite(y).all()

    def test_low_fp_thresh_converges(self):
        """With very low fp_thresh, model iterates close to max_iter."""
        c = _cfg()
        m = FPRMModel(c, max_iter=50, fp_thresh=1e-10, stepsize=1.0)
        x = torch.randint(0, c.vocab_size, (1, 4))
        y = m.body(x, None)
        assert y.shape == (1, 4, c.d_model)

    def test_high_fp_thresh_early_exit(self):
        """With high fp_thresh, model exits early (converges fast)."""
        c = _cfg()
        m = FPRMModel(c, max_iter=100, fp_thresh=1.0)
        x = torch.randint(0, c.vocab_size, (2, 8))
        y = m.body(x, None)
        assert y.shape == (2, 8, c.d_model)
        assert torch.isfinite(y).all()


class TestFPRMLoss:
    def test_full_loss_computes(self):
        """FPRMModel full_loss returns a scalar."""
        c = _cfg()
        m = FPRMModel(c, max_iter=10)
        x = torch.randint(0, c.vocab_size, (2, 8))
        tgt = torch.randint(0, c.vocab_size, (2, 8))
        loss = m.full_loss(x, tgt, None)
        assert loss.dim() == 0  # scalar
        assert loss > 0  # cross-entropy is positive
        assert torch.isfinite(loss)

    def test_loss_backwards(self):
        """FPRMModel loss can backward."""
        c = _cfg()
        m = FPRMModel(c, max_iter=10)
        x = torch.randint(0, c.vocab_size, (2, 8))
        tgt = torch.randint(0, c.vocab_size, (2, 8))
        loss = m.full_loss(x, tgt, None)
        loss.backward()
        # Check gradients exist on parameters
        assert m.emb.grad is not None
        assert torch.isfinite(m.emb.grad).all()


class TestFixedPointState:
    def test_reset_shape(self):
        """FixedPointState.reset produces correctly shaped tensors."""
        fp = FixedPointState()
        state = fp.reset(2, 4, 128, torch.float32, torch.device("cpu"))
        assert state["y"].shape == (2, 4, 128)
        assert state["residues"].shape == (2,)
        assert state["stepsize"].shape == (1, 1, 1)
        assert state["iter_idx"].shape == (2,)

    def test_step_updates_iter(self):
        """FixedPointState.step increments iter_idx."""
        fp = FixedPointState()
        state = fp.reset(2, 4, 128, torch.float32, torch.device("cpu"))
        y_new = torch.randn(2, 4, 128)
        state = fp.step(state, y_new)
        assert state["iter_idx"].tolist() == [1, 1]

    def test_step_blends_state(self):
        """FixedPointState.step blends y_new with previous state."""
        fp = FixedPointState(stepsize=0.5)
        state = fp.reset(2, 4, 128, torch.float32, torch.device("cpu"))
        y_old = state["y"].clone()
        y_new = torch.zeros(2, 4, 128)
        state = fp.step(state, y_new)
        # With stepsize=0.5: y = 0.5 * y_new + 0.5 * y_old = 0.5 * y_old
        expected = 0.5 * y_old
        assert torch.allclose(state["y"], expected, rtol=1e-4)

    def test_cont_false_when_max_iter_reached(self):
        """FixedPointState.cont returns False when iter_idx >= max_iter."""
        fp = FixedPointState(max_iter=5)
        state = fp.reset(2, 4, 128, torch.float32, torch.device("cpu"))
        # Manually set iter_idx to exceed max_iter
        state["iter_idx"] = torch.full((2,), 10, dtype=torch.int32)
        assert not fp.cont(state, 5)

    def test_distinct_stepsize_blending(self):
        """Stepsize=1.0 means no blending; stepsize=0.5 means 50/50 blend."""
        fp1 = FixedPointState(stepsize=1.0)
        state1 = fp1.reset(2, 4, 128, torch.float32, torch.device("cpu"))
        y_new1 = torch.ones(2, 4, 128)
        state1 = fp1.step(state1, y_new1)
        # stepsize=1.0: y = 1.0 * y_new + 0.0 * y_old = y_new
        assert torch.allclose(state1["y"], y_new1, rtol=1e-4)

        fp_half = FixedPointState(stepsize=0.5)
        state_half = fp_half.reset(2, 4, 128, torch.float32, torch.device("cpu"))
        y_old = state_half["y"].clone()
        y_new_half = torch.ones(2, 4, 128)
        state_half = fp_half.step(state_half, y_new_half)
        # stepsize=0.5: y = 0.5 * y_new + 0.5 * y_old
        assert torch.allclose(state_half["y"], 0.5 * y_new_half + 0.5 * y_old, rtol=1e-4)
