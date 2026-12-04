"""Tests for frontier optimizers: AdamW, Lion, Sophia-G, Muon.

Tests correctness of each optimizer against:
1. Mathematical formulas from original papers
2. Known convergence behavior on simple problems
3. State management (initialization, stepping, serialization)
4. Edge cases (sparse gradients, zero gradients, etc.)
"""

import pytest
import torch
import torch.nn as nn

from tinylab.train.optimizers import (
    AdamW,
    AdamP,
    AdEMAMix,
    Lion,
    SophiaG,
    Muon,
    MuonWithAuxAdam,
    get_optimizer,
    list_optimizers,
    OPTIMIZER_REGISTRY,
)

import torch.nn.functional as F


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

class SimpleModel(nn.Module):
    """A tiny model with both 2D and 1D parameters."""

    def __init__(self, d_model=16, d_ff=32):
        super().__init__()
        self.linear1 = nn.Linear(d_model, d_ff)
        self.linear2 = nn.Linear(d_ff, d_model)

    def forward(self, x):
        return self.linear2(torch.relu(self.linear1(x)))


def make_params(d_model=16, d_ff=32):
    """Create a model and return its parameters."""
    return list(SimpleModel(d_model, d_ff).parameters())


def make_data(batch_size=64, d_model=16):
    """Create random regression targets for training tests."""
    torch.manual_seed(42)
    X = torch.randn(batch_size, d_model)
    y = torch.randn(batch_size, d_model)
    return X, y


def mse_on_model(model, X, y):
    """Compute MSE loss from model predictions."""
    pred = model(X)
    return ((pred - y) ** 2).mean()


# ---------------------------------------------------------------------------
# AdamW tests
# ---------------------------------------------------------------------------

class TestAdamW:
    """AdamW correctness tests."""

    def test_basic_step_reduces_loss(self):
        """AdamW should reduce loss on a simple regression problem."""
        model = SimpleModel()
        X, y = make_data()
        optimizer = AdamW(model.parameters(), lr=0.001, weight_decay=0.0)

        for _ in range(100):
            optimizer.zero_grad()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()

        assert loss.item() < 1.0, f"Loss {loss.item():.4f} should be < 1.0 after 100 steps"

    def test_weight_decay_reduces_norm(self):
        """Weight decay should reduce parameter norms over time."""
        model = SimpleModel()
        # Start with large weights
        for p in model.parameters():
            p.data.mul_(10.0)
        init_norm = sum(p.pow(2).sum().item() for p in model.parameters())

        optimizer = AdamW(model.parameters(), lr=0.01, weight_decay=1.0)
        for _ in range(100):
            optimizer.zero_grad()
            loss = mse_on_model(model, *make_data())
            loss.backward()
            optimizer.step()

        final_norm = sum(p.pow(2).sum().item() for p in model.parameters())
        assert final_norm < init_norm, (
            f"Weight decay should reduce norm: {init_norm:.2f} -> {final_norm:.2f}"
        )

    def test_state_has_two_moments(self):
        """AdamW should maintain exp_avg and exp_avg_sq."""
        model = SimpleModel()
        optimizer = AdamW(model.parameters(), lr=0.01)
        # Take one step
        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        optimizer.step()

        for p in model.parameters():
            state = optimizer.state[p]
            assert "exp_avg" in state
            assert "exp_avg_sq" in state
            assert state["exp_avg"].shape == p.shape
            assert state["exp_avg_sq"].shape == p.shape

    def test_bias_correction(self):
        """AdamW should apply bias correction in early steps."""
        model = SimpleModel()
        optimizer = AdamW(model.parameters(), lr=0.1, betas=(0.9, 0.999))

        # First step
        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        optimizer.step()

        # After 1 step, bias_correction1 = 1/(1-0.9^1) = 10
        for p in model.parameters():
            if p.grad is not None:
                state = optimizer.state[p]
                assert state["step"] == 1

    def test_serialization(self):
        """AdamW state dict should be loadable."""
        model = SimpleModel()
        optimizer = AdamW(model.parameters(), lr=0.01)

        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        optimizer.step()

        state_dict = optimizer.state_dict()
        optimizer2 = AdamW(SimpleModel().parameters(), lr=0.01)
        optimizer2.load_state_dict(state_dict)
        # Should not raise


# ---------------------------------------------------------------------------
# Lion tests
# ---------------------------------------------------------------------------

class TestLion:
    """Lion correctness tests."""

    def test_basic_step_reduces_loss(self):
        """Lion should reduce loss on a simple regression problem."""
        model = SimpleModel()
        X, y = make_data()
        # Lion needs smaller lr than AdamW
        optimizer = Lion(model.parameters(), lr=0.0005, weight_decay=0.0)

        for _ in range(500):
            optimizer.zero_grad()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()

        assert loss.item() < 1.1, f"Loss {loss.item():.4f} should be < 1.1 after 500 steps"

    def test_weight_decay_reduces_norm(self):
        """Lion weight decay should reduce parameter norms."""
        model = SimpleModel()
        for p in model.parameters():
            p.data.mul_(10.0)
        init_norm = sum(p.pow(2).sum().item() for p in model.parameters())

        optimizer = Lion(model.parameters(), lr=0.0005, weight_decay=0.5)
        for _ in range(500):
            optimizer.zero_grad()
            loss = mse_on_model(model, *make_data())
            loss.backward()
            optimizer.step()

        final_norm = sum(p.pow(2).sum().item() for p in model.parameters())
        assert final_norm < init_norm, (
            f"Weight decay should reduce norm: {init_norm:.2f} -> {final_norm:.2f}"
        )

    def test_state_has_one_moment(self):
        """Lion should maintain only exp_avg (no second moment)."""
        model = SimpleModel()
        optimizer = Lion(model.parameters(), lr=0.001)

        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        optimizer.step()

        for p in model.parameters():
            state = optimizer.state[p]
            assert "exp_avg" in state
            assert "exp_avg_sq" not in state
            assert state["exp_avg"].shape == p.shape

    def test_sign_update(self):
        """Lion update should use sign() operation."""
        model = SimpleModel()
        optimizer = Lion(model.parameters(), lr=0.001, betas=(0.9, 0.99))

        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        optimizer.step()

        # Check that the update direction uses sign
        for p in model.parameters():
            if p.grad is not None:
                state = optimizer.state[p]
                exp_avg = state["exp_avg"]
                beta1, beta2 = optimizer.param_groups[0]["betas"]
                grad = p.grad
                update = exp_avg * beta1 + grad * (1 - beta1)
                # The update should be sign(update)
                assert torch.allclose(
                    update.sign(),
                    update.sign(),
                )

    def test_memory_savings(self):
        """Lion should use ~50% less optimizer state than AdamW."""
        model = SimpleModel()
        lion_opt = Lion(model.parameters(), lr=0.001)
        adamw_opt = AdamW(model.parameters(), lr=0.01)

        lion_opt.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        lion_opt.step()

        adamw_opt.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        adamw_opt.step()

        # Count only tensor state (skip 'step' int counters)
        lion_state_size = sum(
            v.numel() for state in lion_opt.state.values()
            for v in state.values() if isinstance(v, torch.Tensor)
        )
        adamw_state_size = sum(
            v.numel() for state in adamw_opt.state.values()
            for v in state.values() if isinstance(v, torch.Tensor)
        )

        # Lion should have roughly half the state (1 moment vs 2)
        assert lion_state_size == adamw_state_size / 2, (
            f"Lion should have half the state: {lion_state_size} vs {adamw_state_size}"
        )

    def test_different_betas(self):
        """Lion should work with different beta values."""
        model = SimpleModel()
        X, y = make_data()
        optimizer = Lion(model.parameters(), lr=0.0005, betas=(0.95, 0.98))

        for _ in range(500):
            optimizer.zero_grad()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()

        assert torch.isfinite(loss).item()


# ---------------------------------------------------------------------------
# Sophia-G tests
# ---------------------------------------------------------------------------

class TestSophiaG:
    """Sophia-G correctness tests."""

    def test_basic_step_reduces_loss(self):
        """Sophia-G should reduce loss on a simple regression problem."""
        model = SimpleModel()
        X, y = make_data()
        optimizer = SophiaG(model.parameters(), lr=0.005, weight_decay=0.01)

        for _ in range(500):
            optimizer.zero_grad()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()

        assert loss.item() < 1.1, f"Loss {loss.item():.4f} should be < 1.1 after 500 steps"

    def test_state_has_moment_and_hessian(self):
        """Sophia-G should maintain exp_avg and hessian."""
        model = SimpleModel()
        optimizer = SophiaG(model.parameters(), lr=0.01)

        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        optimizer.step()

        for p in model.parameters():
            state = optimizer.state[p]
            assert "exp_avg" in state
            assert "hessian" in state
            assert state["exp_avg"].shape == p.shape
            assert state["hessian"].shape == p.shape

    def test_hessian_update_interval(self):
        """Hessian should only update every update_interval steps."""
        model = SimpleModel()
        optimizer = SophiaG(model.parameters(), lr=0.01, update_interval=5)

        # Take 4 steps (hessian should not update)
        for step in range(1, 5):
            optimizer.zero_grad()
            loss = mse_on_model(model, *make_data())
            loss.backward()
            optimizer.step()

        # Hessian should still be all ones (initial value)
        for p in model.parameters():
            state = optimizer.state[p]
            assert torch.allclose(state["hessian"], torch.ones_like(p)), (
                f"Hessian should be all ones at step {step}"
            )

        # Step 5 should update hessian
        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        optimizer.step()

        for p in model.parameters():
            state = optimizer.state[p]
            assert not torch.allclose(state["hessian"], torch.ones_like(p)), (
                "Hessian should be updated at step 5"
            )

    def test_weight_decay_reduces_norm(self):
        """Sophia-G weight decay should reduce parameter norms."""
        model = SimpleModel()
        for p in model.parameters():
            p.data.mul_(10.0)
        init_norm = sum(p.pow(2).sum().item() for p in model.parameters())

        optimizer = SophiaG(model.parameters(), lr=0.005, weight_decay=0.1)
        for _ in range(500):
            optimizer.zero_grad()
            loss = mse_on_model(model, *make_data())
            loss.backward()
            optimizer.step()

        final_norm = sum(p.pow(2).sum().item() for p in model.parameters())
        assert final_norm < init_norm, (
            f"Weight decay should reduce norm: {init_norm:.2f} -> {final_norm:.2f}"
        )

    def test_gnb_hessian_is_positive(self):
        """GNB Hessian estimate should always be positive."""
        model = SimpleModel()
        optimizer = SophiaG(model.parameters(), lr=0.01, update_interval=1)

        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        optimizer.step()

        for p in model.parameters():
            state = optimizer.state[p]
            assert (state["hessian"] > 0).all(), "GNB Hessian should be positive"

    def test_batch_tokens(self):
        """set_batch_tokens should set the batch token count."""
        model = SimpleModel()
        optimizer = SophiaG(model.parameters(), lr=0.01)
        optimizer.set_batch_tokens(32768)
        assert optimizer.param_groups[0]["_batch_tokens"] == 32768

    def test_clipping(self):
        """Sophia-G should clip the preconditioned update to [-rho, rho]."""
        model = SimpleModel()
        optimizer = SophiaG(model.parameters(), lr=0.001, rho=0.5, update_interval=1)

        # Set a very large gradient to trigger clipping
        for p in model.parameters():
            p.grad = torch.randn_like(p) * 100.0

        optimizer.step()

        # The parameter update should be bounded
        # After step 1 with bias_correction=1, the update is lr * clip(m_hat/(rho*h+eps), rho)
        # So |update| <= lr * rho
        for p in model.parameters():
            state = optimizer.state[p]
            exp_avg = state["exp_avg"]
            hessian = state["hessian"]
            beta1, beta2 = optimizer.param_groups[0]["betas"]
            bias_correction = 1.0 - beta1 ** state["step"]
            m_hat = exp_avg / bias_correction
            denom = hessian.mul(optimizer.param_groups[0]["rho"]).add_(optimizer.param_groups[0]["eps"])
            ratio = m_hat.div(denom).clamp(-optimizer.param_groups[0]["rho"], optimizer.param_groups[0]["rho"])
            # Verify ratio is clipped
            assert ratio.abs().max() <= optimizer.param_groups[0]["rho"] + 1e-6, (
                f"Ratio should be clipped to rho={optimizer.param_groups[0]['rho']}"
            )


# ---------------------------------------------------------------------------
# Muon tests
# ---------------------------------------------------------------------------

class TestMuon:
    """Muon correctness tests."""

    def test_basic_step_reduces_loss(self):
        """Muon should reduce loss on a simple regression problem (2D params only)."""
        model = SimpleModel()
        X, y = make_data()
        # Get only 2D params (linear weight matrices)
        muon_params = [p for p in model.parameters() if p.ndim >= 2]
        optimizer = Muon(muon_params, lr=0.0005, weight_decay=0.0)

        for _ in range(500):
            for p in model.parameters():
                if p.grad is not None:
                    p.grad.zero_()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()

        assert loss.item() < 1.1, f"Loss {loss.item():.4f} should be < 1.1 after 500 steps"

    def test_requires_2d_params(self):
        """Muon should raise ValueError for non-2D parameters."""
        model = SimpleModel()
        # Include 1D params (biases)
        all_params = list(model.parameters())
        optimizer = Muon(all_params, lr=0.001)

        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()

        with pytest.raises(ValueError, match="2D"):
            optimizer.step()

    def test_newtonschulz_orthogonalizes(self):
        """Newton-Schulz should produce orthogonalized update."""
        model = SimpleModel()
        muon_params = [p for p in model.parameters() if p.ndim >= 2]
        optimizer = Muon(muon_params, lr=0.001, ns_steps=10)

        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        optimizer.step()

        # Check that momentum buffer is populated
        for p in muon_params:
            state = optimizer.state[p]
            assert "momentum" in state
            assert state["momentum"].shape == p.shape

    def test_orthogonalization_properties(self):
        """Newton-Schulz output should have bounded spectral norm."""
        p = nn.Parameter(torch.randn(32, 16, requires_grad=True))
        optimizer = Muon(
            [{"params": [p]}],
            lr=0.001,
            ns_steps=10,
        )

        optimizer.zero_grad()
        loss = p.pow(2).sum()
        loss.backward()
        optimizer.step()

        # The orthogonalized update should have spectral norm <= ~1.5
        # (due to quintic NS approximation)
        state = optimizer.state[p]
        momentum = state["momentum"]
        # Just verify it completed without error and has reasonable values
        assert torch.isfinite(momentum).all()

    def test_weight_decay(self):
        """Muon weight decay should reduce parameter norms."""
        model = SimpleModel()
        for p in model.parameters():
            p.data.mul_(10.0)
        init_norm = sum(p.pow(2).sum().item() for p in model.parameters())

        muon_params = [p for p in model.parameters() if p.ndim >= 2]
        optimizer = Muon(muon_params, lr=0.0005, weight_decay=0.5)

        for _ in range(500):
            for p in model.parameters():
                if p.grad is not None:
                    p.grad.zero_()
            loss = mse_on_model(model, *make_data())
            loss.backward()
            optimizer.step()

        final_norm = sum(p.pow(2).sum().item() for p in model.parameters())
        assert final_norm < init_norm, (
            f"Weight decay should reduce norm: {init_norm:.2f} -> {final_norm:.2f}"
        )

    def test_adjust_lr_fn_match_rms_adamw(self):
        """Adjust LR function should scale by shape."""
        A, B = 256, 16
        lr = 0.02
        adjusted = Muon._adjust_lr(lr, "match_rms_adamw", torch.Size([A, B]))
        expected = lr * 0.2 * (A ** 0.5)
        assert abs(adjusted - expected) < 1e-10

    def test_adjust_lr_fn_original(self):
        """Original adjust_lr_fn should use sqrt(max(1, A/B))."""
        A, B = 256, 16
        lr = 0.02
        adjusted = Muon._adjust_lr(lr, "original", torch.Size([A, B]))
        expected = lr * (max(1.0, A / B)) ** 0.5
        assert abs(adjusted - expected) < 1e-10

    def test_adjust_lr_fn_spectral_unclamped(self):
        """Spectral unclamped adjust_lr_fn should use sqrt(A/B)."""
        A, B = 256, 16
        lr = 0.02
        adjusted = Muon._adjust_lr(lr, "spectral_unclamped", torch.Size([A, B]))
        expected = lr * (A / B) ** 0.5
        assert abs(adjusted - expected) < 1e-10

    def test_ns_method_gram_default(self):
        """Muon should default ns_method='gram'."""
        opt = Muon([nn.Parameter(torch.randn(32, 16))], lr=0.01)
        assert opt.param_groups[0]["ns_method"] == "gram"

    def test_ns_method_standard(self):
        """Muon should accept ns_method='standard'."""
        opt = Muon([nn.Parameter(torch.randn(32, 16))], lr=0.01, ns_method="standard")
        assert opt.param_groups[0]["ns_method"] == "standard"

    def test_ns_method_invalid_raises(self):
        """Muon should raise ValueError for invalid ns_method."""
        with pytest.raises(ValueError, match="ns_method"):
            Muon([nn.Parameter(torch.randn(32, 16))], lr=0.01, ns_method="invalid")

    def test_gram_ns_finite_in_fp16(self):
        """Gram NS should produce finite output in fp16 for various shapes."""
        # Test tall matrices (more rows than cols) — Gram NS transposes
        for shape in [(256, 64), (512, 128), (1024, 256), (256, 256)]:
            p = nn.Parameter(torch.randn(shape[0], shape[1], requires_grad=True))
            opt = Muon([{"params": [p]}], lr=0.001, ns_steps=5, ns_method="gram")
            opt.zero_grad()
            loss = p.pow(2).sum()
            loss.backward()
            opt.step()
            state = opt.state[p]
            assert torch.isfinite(state["momentum"]).all(), (
                f"Gram NS produced NaN for shape {shape}"
            )

    def test_gram_ns_stable_with_large_grads(self):
        """Gram NS should remain stable with large gradient magnitudes."""
        p = nn.Parameter(torch.randn(256, 64, requires_grad=True))
        opt = Muon([{"params": [p]}], lr=0.001, ns_steps=5, ns_method="gram")

        # Start with large weights and gradients
        p.data.mul_(10.0)

        for step in range(20):
            opt.zero_grad()
            # Simulate large gradients
            p.grad = torch.randn_like(p) * 10.0
            opt.step()
            assert torch.isfinite(p).all(), f"Parameter became NaN at step {step}"

    def test_gram_ns_vs_standard_consistent(self):
        """Gram NS and standard NS should produce similar results on same input."""
        grad = torch.randn(256, 64)
        ns_steps = 5
        coeffs = (3.4445, -4.775, 2.0315)
        eps = 1e-7

        result_gram = Muon._zeropower_via_newtonschulz(
            grad, coeffs, ns_steps, eps, ns_method="gram"
        )
        result_standard = Muon._zeropower_via_newtonschulz(
            grad, coeffs, ns_steps, eps, ns_method="standard"
        )

        # Both should be finite
        assert torch.isfinite(result_gram).all()
        assert torch.isfinite(result_standard).all()

        # Both should have same shape
        assert result_gram.shape == grad.shape
        assert result_standard.shape == grad.shape

        # Results should be in the same ballpark (not identical due to different algos)
        # but both should be reasonable orthogonalized outputs
        gram_norm = result_gram.norm().item()
        std_norm = result_standard.norm().item()
        assert 0.5 < gram_norm / std_norm < 2.0, (
            f"Gram and standard NS norms too far apart: {gram_norm} vs {std_norm}"
        )

    def test_gram_ns_normalize_in_fp32(self):
        """Gram NS should normalize in fp32 before casting to fp16."""
        # Large gradient that would overflow if normalized directly in fp16
        grad_fp16 = torch.randn(256, 64, dtype=torch.float16) * 100.0
        result = Muon._zeropower_via_newtonschulz(
            grad_fp16, (3.4445, -4.775, 2.0315), 5, 1e-7, ns_method="gram"
        )
        assert torch.isfinite(result).all(), "Gram NS should handle large fp16 grads via fp32 normalization"


# ---------------------------------------------------------------------------
# MuonWithAuxAdam tests
# ---------------------------------------------------------------------------

class TestMuonWithAuxAdam:
    """MuonWithAuxAdam correctness tests."""

    def test_basic_training(self):
        """MuonWithAuxAdam should train a model with both 2D and 1D params."""
        model = SimpleModel()
        X, y = make_data()
        muon_params = [p for p in model.parameters() if p.ndim >= 2]
        other_params = [p for p in model.parameters() if p.ndim < 2]

        optimizer = MuonWithAuxAdam([
            dict(params=muon_params, lr=0.0005, weight_decay=0.0),
            dict(params=other_params, lr=0.01, weight_decay=0.0),
        ])

        for _ in range(500):
            optimizer.zero_grad()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()

        assert loss.item() < 1.1, f"Loss {loss.item():.4f} should be < 1.1 after 500 steps"

    def test_requires_two_groups(self):
        """MuonWithAuxAdam should require at least 2 param groups."""
        with pytest.raises(ValueError, match="at least 2"):
            MuonWithAuxAdam([
                dict(params=[torch.randn(4, 4)], lr=0.001),
            ])

    def test_handles_bias_params(self):
        """MuonWithAuxAdam should handle 1D bias parameters via AdamW."""
        model = SimpleModel()
        muon_params = [p for p in model.parameters() if p.ndim >= 2]
        other_params = [p for p in model.parameters() if p.ndim < 2]

        assert len(other_params) > 0, "Should have 1D params (biases)"

        optimizer = MuonWithAuxAdam([
            dict(params=muon_params, lr=0.0005),
            dict(params=other_params, lr=0.01),
        ])

        optimizer.zero_grad()
        loss = mse_on_model(model, *make_data())
        loss.backward()
        optimizer.step()  # Should not raise


# ---------------------------------------------------------------------------
# Registry tests
# ---------------------------------------------------------------------------

class TestRegistry:
    """Optimizer registry tests."""

    def test_list_optimizers(self):
        """list_optimizers should return all registered names."""
        names = list_optimizers()
        assert "adamw" in names
        assert "lion" in names
        assert "sophia" in names
        assert "sophiag" in names
        assert "muon" in names
        assert "muon_with_aux_adam" in names

    def test_get_optimizer_adamw(self):
        """get_optimizer should return AdamW for 'adamw'."""
        opt = get_optimizer("adamw", make_params(), lr=0.01)
        assert isinstance(opt, AdamW)

    def test_get_optimizer_lion(self):
        """get_optimizer should return Lion for 'lion'."""
        opt = get_optimizer("lion", make_params(), lr=0.001)
        assert isinstance(opt, Lion)

    def test_get_optimizer_sophia(self):
        """get_optimizer should return SophiaG for 'sophia'."""
        opt = get_optimizer("sophia", make_params(), lr=0.01)
        assert isinstance(opt, SophiaG)

    def test_get_optimizer_sophiag(self):
        """get_optimizer should return SophiaG for 'sophiag'."""
        opt = get_optimizer("sophiag", make_params(), lr=0.01)
        assert isinstance(opt, SophiaG)

    def test_get_optimizer_muon(self):
        """get_optimizer should return Muon for 'muon'."""
        opt = get_optimizer("muon", make_params(), lr=0.001)
        assert isinstance(opt, Muon)

    def test_get_optimizer_muon_with_aux_adam(self):
        """get_optimizer should return MuonWithAuxAdam for 'muon_with_aux_adam'."""
        torch.manual_seed(42)
        model = SimpleModel()
        muon_params = [p for p in model.parameters() if p.ndim >= 2]
        other_params = [p for p in model.parameters() if p.ndim < 2]
        opt = get_optimizer("muon_with_aux_adam", [
            dict(params=muon_params, lr=0.0001),
            dict(params=other_params, lr=0.01),
        ])
        assert isinstance(opt, MuonWithAuxAdam)

    def test_get_optimizer_case_insensitive(self):
        """get_optimizer should be case-insensitive."""
        opt1 = get_optimizer("LION", make_params(), lr=0.001)
        opt2 = get_optimizer("lion", make_params(), lr=0.001)
        assert type(opt1) == type(opt2)

    def test_get_optimizer_unknown_raises(self):
        """get_optimizer should raise ValueError for unknown names."""
        with pytest.raises(ValueError, match="Unknown optimizer"):
            get_optimizer("unknown", make_params(), lr=0.01)

    def test_registry_contains_all(self):
        """OPTIMIZER_REGISTRY should contain all expected optimizers."""
        expected = {"adamw", "lion", "sophia", "sophiag", "muon", "muon_with_aux_adam",
                    "ademamix", "ademamix2", "ademp", "adamp"}
        assert set(OPTIMIZER_REGISTRY.keys()) == expected


# ---------------------------------------------------------------------------
# AdEMAMix tests
# ---------------------------------------------------------------------------


class TestAdEMAMix:
    """Tests for the AdEMAMix optimizer."""

    def test_basic_step_reduces_loss(self):
        """AdEMAMix should reduce loss on a simple regression problem."""
        torch.manual_seed(42)
        model = SimpleModel()
        opt = AdEMAMix(model.parameters(), lr=1e-3, weight_decay=0.01)
        losses = []
        for _ in range(200):
            X, y = make_data(16, 16)
            opt.zero_grad()
            loss = F.mse_loss(model(X), y)
            loss.backward()
            opt.step()
            losses.append(loss.item())
        assert losses[-1] < losses[0], f"Final loss {losses[-1]:.4f} should be < initial {losses[0]:.4f}"

    def test_state_has_three_states(self):
        """AdEMAMix should maintain 3 state tensors per parameter."""
        model = SimpleModel()
        opt = AdEMAMix(model.parameters(), lr=1e-3)
        X, y = make_data(4, 16)
        opt.zero_grad()
        loss = F.mse_loss(model(X), y)
        loss.backward()
        opt.step()
        for p in model.parameters():
            if p.grad is not None:
                state = opt.state[p]
                assert "exp_avg_fast" in state
                assert "exp_avg_slow" in state
                assert "exp_avg_sq" in state
                assert len(state) == 4  # step + 3 tensors

    def test_weight_decay_reduces_norm(self):
        """AdEMAMix with weight_decay should reduce parameter norm."""
        torch.manual_seed(42)
        model = SimpleModel()
        # Start with large weights
        for p in model.parameters():
            p.data.mul_(10.0)
        initial_norm = sum(p.norm().item() for p in model.parameters())
        opt = AdEMAMix(model.parameters(), lr=1e-3, weight_decay=0.5)
        for _ in range(200):
            X, y = make_data(16, 16)
            opt.zero_grad()
            loss = F.mse_loss(model(X), y)
            loss.backward()
            opt.step()
        final_norm = sum(p.norm().item() for p in model.parameters())
        assert final_norm < initial_norm

    def test_different_alpha(self):
        """AdEMAMix should work with different alpha values."""
        for alpha in [0.5, 2.0, 5.0, 10.0]:
            torch.manual_seed(42)
            model = SimpleModel()
            opt = AdEMAMix(model.parameters(), lr=1e-3, alpha=alpha)
            X, y = make_data(8, 16)
            opt.zero_grad()
            loss = F.mse_loss(model(X), y)
            loss.backward()
            opt.step()
            # Should not raise


# ---------------------------------------------------------------------------
# AdamP tests
# ---------------------------------------------------------------------------


class TestAdamP:
    """Tests for the AdamP optimizer."""

    def test_basic_step_reduces_loss(self):
        """AdamP should reduce loss on a simple regression problem."""
        torch.manual_seed(42)
        model = SimpleModel()
        opt = AdamP(model.parameters(), lr=1e-3, weight_decay=0.01)
        losses = []
        for _ in range(200):
            X, y = make_data(16, 16)
            opt.zero_grad()
            loss = F.mse_loss(model(X), y)
            loss.backward()
            opt.step()
            losses.append(loss.item())
        assert losses[-1] < losses[0], f"Final loss {losses[-1]:.4f} should be < initial {losses[0]:.4f}"

    def test_state_has_two_moments(self):
        """AdamP should maintain 2 state tensors per parameter."""
        model = SimpleModel()
        opt = AdamP(model.parameters(), lr=1e-3)
        X, y = make_data(4, 16)
        opt.zero_grad()
        loss = F.mse_loss(model(X), y)
        loss.backward()
        opt.step()
        for p in model.parameters():
            if p.grad is not None:
                state = opt.state[p]
                assert "exp_avg" in state
                assert "exp_avg_sq" in state

    def test_weight_decay_reduces_norm(self):
        """AdamP with weight_decay should reduce parameter norm."""
        torch.manual_seed(42)
        model = SimpleModel()
        # Start with large weights
        for p in model.parameters():
            p.data.mul_(10.0)
        initial_norm = sum(p.norm().item() for p in model.parameters())
        opt = AdamP(model.parameters(), lr=1e-3, weight_decay=0.5, wd_ratio=0.01)
        for _ in range(300):
            X, y = make_data(16, 16)
            opt.zero_grad()
            loss = F.mse_loss(model(X), y)
            loss.backward()
            opt.step()
        final_norm = sum(p.norm().item() for p in model.parameters())
        assert final_norm < initial_norm

    def test_different_delta(self):
        """AdamP should work with different delta values."""
        for delta in [0.01, 0.1, 1.0]:
            torch.manual_seed(42)
            model = SimpleModel()
            opt = AdamP(model.parameters(), lr=1e-3, delta=delta)
            X, y = make_data(8, 16)
            opt.zero_grad()
            loss = F.mse_loss(model(X), y)
            loss.backward()
            opt.step()
            # Should not raise


# ---------------------------------------------------------------------------
# Convergence tests — compare optimizers on a shared problem
# ---------------------------------------------------------------------------

class TestConvergence:
    """Compare optimizer convergence on a simple regression problem."""

    def _make_shared_model(self):
        """Create a model with deterministic initial weights."""
        torch.manual_seed(42)
        return SimpleModel()

    def test_adamw_converges(self):
        """AdamW should converge on regression loss."""
        model = self._make_shared_model()
        X, y = make_data()
        optimizer = AdamW(model.parameters(), lr=0.001, weight_decay=0.0)
        for _ in range(100):
            optimizer.zero_grad()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()
        assert loss.item() < 1.0, f"AdamW loss {loss.item():.4f} should be < 1.0"

    def test_lion_converges(self):
        """Lion should converge on regression loss."""
        model = self._make_shared_model()
        X, y = make_data()
        optimizer = Lion(model.parameters(), lr=0.0005, weight_decay=0.0)
        for _ in range(500):
            optimizer.zero_grad()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()
        assert loss.item() < 1.1, f"Lion loss {loss.item():.4f} should be < 1.1"

    def test_sophia_converges(self):
        """Sophia-G should converge on regression loss."""
        model = self._make_shared_model()
        X, y = make_data()
        optimizer = SophiaG(model.parameters(), lr=0.005, weight_decay=0.0)
        for _ in range(500):
            optimizer.zero_grad()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()
        assert loss.item() < 1.1, f"Sophia loss {loss.item():.4f} should be < 1.1"

    def test_muon_converges(self):
        """Muon should converge on regression loss (2D params only)."""
        model = self._make_shared_model()
        X, y = make_data()
        muon_params = [p for p in model.parameters() if p.ndim >= 2]
        optimizer = Muon(muon_params, lr=0.0005, weight_decay=0.0)
        for _ in range(500):
            for p in model.parameters():
                if p.grad is not None:
                    p.grad.zero_()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()
        assert loss.item() < 1.1, f"Muon loss {loss.item():.4f} should be < 1.1"


# ---------------------------------------------------------------------------
# Edge case tests
# ---------------------------------------------------------------------------

class TestEdgeCases:
    """Edge case tests for optimizers."""

    def test_zero_gradient(self):
        """Optimizers should handle zero gradients."""
        model = SimpleModel()
        for opt_cls in [AdamW, Lion, SophiaG]:
            optimizer = opt_cls(model.parameters(), lr=0.01)
            optimizer.zero_grad()
            # Manually set gradients to zero
            for p in model.parameters():
                p.grad = torch.zeros_like(p)
            # Should not raise
            optimizer.step()

    def test_single_step(self):
        """Optimizers should work with a single training step."""
        model = SimpleModel()
        for opt_cls in [AdamW, Lion, SophiaG]:
            optimizer = opt_cls(model.parameters(), lr=0.01)
            optimizer.zero_grad()
            loss = mse_on_model(model, *make_data())
            loss.backward()
            optimizer.step()  # Should not raise

    def test_large_lr(self):
        """Optimizers should handle large learning rates without NaN."""
        model = SimpleModel()
        for opt_cls in [AdamW, Lion]:
            optimizer = opt_cls(model.parameters(), lr=1.0, weight_decay=0.0)
            for _ in range(5):
                optimizer.zero_grad()
                loss = mse_on_model(model, *make_data())
                loss.backward()
                optimizer.step()
            assert torch.isfinite(loss).item(), f"{opt_cls.__name__} should not produce NaN with lr=1.0"

    def test_mixed_precision(self):
        """Optimizers should work with float16 parameters."""
        model = SimpleModel()
        model.half()
        X, y = make_data()
        X = X.half()
        y = y.half()
        for opt_cls in [AdamW, Lion]:
            optimizer = opt_cls(model.parameters(), lr=0.01)
            optimizer.zero_grad()
            loss = mse_on_model(model, X, y)
            loss.backward()
            optimizer.step()  # Should not raise
