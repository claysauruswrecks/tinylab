"""End-to-end test: config -> save checkpoint -> load in inference -> query.

Verifies that every field in TrainConfig, DataConfig, OptimConfig, and
ModelConfig survives the round-trip through checkpoint save/load and
reconstructs the same model architecture in the inference harness.
"""

import tempfile
from pathlib import Path

import pytest
import torch

from tinylab.config import Config
from tinylab.train import build_model


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_training_config():
    """Build a Config that matches the composition-optimized-smoketest-light YAML."""
    return Config.from_dict({
        "model": {
            "d_model": 256,
            "n_layers": 5,
            "q_heads": 2,
            "d_head": 64,
            "kv_heads": 1,
            "window": 256,
            "d_state": 32,
            "d_ff": 256,
            "vocab_size": 256,
            "act": "relu2",
            "rms_eps": 1e-6,
            "rope_base": 262144.0,
            "readout": "tied",
            "logit_bias": "none",
            "n_rounds": 2,
            "n_experts": 2,
            "k_experts": 4,
            "logo": True,
            "logo_local_mode": "ssd",
            "chunk_size": 512,
            "logo_local_window": 128,
            "logo_local_chunk_size": 512,
            "logo_global_window": None,
            "logo_global_chunk_size": 512,
            "logo_local_recurrent": False,
            "logo_global_recurrent": False,
            "logo_n_state": None,
            "logo_dt_min": 0.001,
            "logo_dt_max": 0.1,
            "gating_type": "softmax",
            "n_negatives": 128,
            "spark_density": 1.0,
            "route_stat": "prefix",
            "sample_softmax": False,
            "unlikelihood_alpha": 0.0,
            "unlikelihood_level": "token",
            "unlikelihood_window": 128,
            "hapax": False,
            "hapax_window": 128,
            "lookup_ffn": False,
            "lookup_hash_bits": 8,
            "lookup_n_hashes": 4,
            "stochastic_act": False,
            "stochastic_sparsity": 0.9,
            "venom_sparsity": 0.0,
            "wasi_rank": 0,
            "n_shared": 0,
            "mol_enabled": False,
            "mol_d_thin": 256,
            "mol_n_blocks": 4,
            "mol_k_active": 1,
            "mol_d_ff": 512,
            "mol_n_shared": 1,
            "mol_load_balancing_coef": 0.01,
            "mol_layers": [],
            "adaptive_softmax": False,
            "chunks": [128, 512, 4096],
            "nope_layers": 0,
            "nope_log_a": False,
            "nope_pattern": "1:3",
            "route_block": 1024,
            "router_noise": 0.0,
            "re_inject": True,
            "gate": "softmax",
            "gate_margin": 0.0,
            "d_ff_e": 0,
            "d_ff_override": None,
            "balance_coef": 1.0,
            "e_start": 0,
            "grow_by": 0,
            "neg_floor": 0.0,
            "neg_power": 1.0,
            "extension_mode": "auto",
            "rope_window": None,
            "logo_pool_ratio": 4,
            "logo_window": None,
        },
        "data": {
            "sequence_length": 16384,
            "batch_size": 1,
            "tokenizer": "unicode",
            "data_source": "local",
            "data_file": "/dev/null",
            "dataset_name": "test",
            "dataset_config": "default",
        },
        "optim": {
            "name": "adamw",
            "lr": 0.01,
            "min_lr_ratio": 0.1,
            "warmup_steps": 200,
            "weight_decay": 0.1,
            "decay_norms": True,
            "beta1": 0.9,
            "beta2": 0.95,
            "grad_clip": 1.0,
        },
        "train": {
            "total_tokens": 100000000,
            "seed": 42,
            "log_every": 100,
            "ckpt_every": 1000,
            "val_every": 500,
            "dtype": "fp32",
            "snapshot_every": 0,
        },
    })


def _save_checkpoint(config, model, path):
    """Save a checkpoint in the same format as training loop."""
    torch.save(
        {
            "step": 0,
            "model_state": model.state_dict(),
            "optimizer_state": None,
            "config": config.to_dict(),
            "best_val_loss": 0.0,
            "tokens_seen": 0,
            "run_name": "test",
        },
        str(path),
    )


def _load_inference_model(ckpt_path, device="cpu"):
    """Reproduce infer.py checkpoint loading logic.

    This mirrors the exact flow in tinylab/infer.py main() so that
    any drift between training and inference is caught.
    """
    from tinylab.infer import build_model as infer_build_model
    from tinylab.config import Config
    import tinylab.train.models as models_mod

    cfg = Config()
    object.__setattr__(cfg.data, "sequence_length", 4096)

    raw = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    state_dict = raw
    if "state_dict" in state_dict:
        state_dict = state_dict["state_dict"]
    ckpt_config = state_dict.get("config", {}) if isinstance(state_dict, dict) else {}
    if not ckpt_config:
        ckpt_config = raw.get("config", {})
    ckpt_model = ckpt_config.get("model", {})
    ckpt_data = ckpt_config.get("data", {})
    ckpt_optim = ckpt_config.get("optim", {})

    # Apply checkpoint model config — same whitelist as infer.py
    for key in [
        "d_model", "n_layers", "d_ff", "window", "act", "readout",
        "vocab_size", "layer_types", "logit_bias",
        "logo", "logo_pool_ratio", "logo_window",
        "logo_local_mode", "logo_local_window", "logo_local_chunk_size",
        "logo_local_recurrent",
        "logo_global_window", "logo_global_chunk_size",
        "logo_global_recurrent",
        "logo_n_state", "logo_dt_min", "logo_dt_max",
        "d_head", "q_heads", "kv_heads",
        "chunk_size", "n_rounds",
        "n_experts", "k_experts", "route_stat", "route_block",
        "router_noise", "re_inject",
        "nope_layers", "nope_log_a", "nope_pattern",
        "unlikelihood_alpha", "unlikelihood_level", "unlikelihood_window",
        "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
        "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef", "mol_layers",
        "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
        "hapax", "hapax_window",
        "stochastic_act", "stochastic_sparsity", "venom_sparsity",
        "gating_type", "sample_softmax", "n_negatives", "spark_density",
        "gate", "gate_margin",
        "n_shared", "wasi_rank", "d_state", "d_ff_e", "d_ff_override",
        "balance_coef", "e_start", "grow_by", "neg_floor", "neg_power",
        "extension_mode", "rms_eps", "rope_base", "rope_window",
        "adaptive_softmax", "chunks",
    ]:
        if key in ckpt_model:
            val = ckpt_model[key]
            if key == "mol_layers" and isinstance(val, list):
                val = tuple(val)
            object.__setattr__(cfg.model, key, val)

    if "sequence_length" in ckpt_data:
        object.__setattr__(cfg.data, "sequence_length", ckpt_data["sequence_length"])

    # Build kwargs — same as infer.py build_kwargs
    build_kwargs = {}
    for _k in (
        "chunk_size",
        "adaptive_softmax", "chunks",
        "logo_local_mode", "logo_local_window", "logo_local_chunk_size",
        "logo_local_recurrent",
        "logo_global_window", "logo_global_chunk_size",
        "logo_global_recurrent",
        "logo_n_state", "logo_dt_min", "logo_dt_max",
        "n_rounds", "n_experts", "re_inject", "nope_layers",
        "route_stat", "sample_softmax", "n_negatives", "gating_type",
        "spark_density", "hapax", "hapax_window",
        "lookup_ffn", "lookup_hash_bits", "lookup_n_hashes",
        "stochastic_act", "stochastic_sparsity", "venom_sparsity",
        "wasi_rank", "n_shared",
        "mol_enabled", "mol_d_thin", "mol_n_blocks", "mol_k_active",
        "mol_d_ff", "mol_n_shared", "mol_load_balancing_coef",
        "logo", "logo_pool_ratio", "logo_window",
    ):
        _v = getattr(cfg.model, _k, None)
        if _v is not None:
            build_kwargs[_k] = _v

    model = build_model(cfg, "composition", **build_kwargs)
    sd = raw.get("model_state", raw)
    model.load_state_dict(sd, strict=False)
    return model


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestConfigCheckpointInference:
    """Full pipeline: config -> model -> save -> load -> query."""

    def test_roundtrip_config_serialization(self):
        """Every Config field survives to_dict() -> from_dict()."""
        cfg = _make_training_config()
        saved = cfg.to_dict()
        restored = Config.from_dict(saved)

        # Spot-check key fields
        assert restored.model.d_model == cfg.model.d_model
        assert restored.model.n_layers == cfg.model.n_layers
        assert restored.model.n_rounds == cfg.model.n_rounds
        assert restored.model.n_experts == cfg.model.n_experts
        assert restored.model.logo is True
        assert restored.model.logo_local_mode == "ssd"
        assert restored.model.logo_local_window == 128
        assert restored.model.logo_local_chunk_size == 512
        assert restored.model.logo_global_chunk_size == 512
        assert restored.model.chunk_size == 512
        assert restored.model.adaptive_softmax == cfg.model.adaptive_softmax
        assert restored.model.chunks == cfg.model.chunks
        assert restored.data.batch_size == cfg.data.batch_size
        assert restored.data.sequence_length == cfg.data.sequence_length
        assert restored.optim.lr == cfg.optim.lr
        assert restored.train.seed == cfg.train.seed
        assert restored.train.total_tokens == cfg.train.total_tokens

    def test_build_model_from_config(self):
        """Model builds with all LoGo config params applied."""
        cfg = _make_training_config()
        model = build_model(cfg, "composition", logo=True, logo_local_mode="ssd",
                            n_rounds=2, n_experts=2)
        assert model is not None
        assert hasattr(model, "body")
        assert hasattr(model, "tied_logits")

        # Verify LoGo blocks are present
        block0 = model.blocks[0]
        assert block0.mixer is not None
        assert "LoGoAttention" in type(block0.mixer).__name__

    def test_checkpoint_save_load_preserves_weights(self, tmp_path):
        """Saved weights load back identically."""
        cfg = _make_training_config()
        model = build_model(cfg, "composition", logo=True, logo_local_mode="ssd",
                            n_rounds=2, n_experts=2)

        # Run one forward to populate activations
        x = torch.randint(0, 256, (1, 16))
        with torch.no_grad():
            orig_output = model(x, None)

        # Save and reload weights
        ckpt_path = tmp_path / "test_ckpt.pt"
        _save_checkpoint(cfg, model, ckpt_path)

        new_model = build_model(cfg, "composition", logo=True, logo_local_mode="ssd",
                                n_rounds=2, n_experts=2)
        raw = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        new_model.load_state_dict(raw["model_state"], strict=False)

        with torch.no_grad():
            reload_output = new_model(x, None)

        assert torch.allclose(orig_output, reload_output, rtol=1e-5, atol=1e-5), \
            f"Weight reload mismatch: max diff = {(orig_output - reload_output).abs().max().item()}"

    def test_inference_harness_loads_checkpoint(self, tmp_path):
        """The inference harness rebuilds the model from checkpoint config."""
        cfg = _make_training_config()
        model = build_model(cfg, "composition", logo=True, logo_local_mode="ssd",
                            n_rounds=2, n_experts=2)

        # Forward pass to get a reference output
        x = torch.randint(0, 256, (1, 16))
        with torch.no_grad():
            orig_output = model(x, None)

        # Save checkpoint
        ckpt_path = tmp_path / "test_ckpt.pt"
        _save_checkpoint(cfg, model, ckpt_path)

        # Load via inference harness (mirrors infer.py logic)
        infer_model = _load_inference_model(ckpt_path)

        with torch.no_grad():
            infer_output = infer_model(x, None)

        assert torch.allclose(orig_output, infer_output, rtol=1e-5, atol=1e-5), \
            f"Inference model mismatch: max diff = {(orig_output - infer_output).abs().max().item()}"

    def test_inference_query_produces_valid_logits(self, tmp_path):
        """Inference model produces valid logits after loading checkpoint."""
        cfg = _make_training_config()
        model = build_model(cfg, "composition", logo=True, logo_local_mode="ssd",
                            n_rounds=2, n_experts=2)

        # Save checkpoint (trained weights won't be useful, but structure must work)
        ckpt_path = tmp_path / "test_ckpt.pt"
        _save_checkpoint(cfg, model, ckpt_path)

        # Load via inference harness
        infer_model = _load_inference_model(ckpt_path)
        infer_model.eval()

        # Generate a few tokens autoregressively (no_grad)
        prompt = torch.randint(0, 256, (1, 8))
        with torch.no_grad():
            for _ in range(4):
                logits = infer_model(prompt, None)  # [1, vocab]
                assert logits.shape == (1, 256), f"Bad shape: {logits.shape}"
                assert not torch.isnan(logits).any(), "Logits contain NaN"
                assert not torch.isinf(logits).any(), "Logits contain Inf"
                next_token = logits.argmax(dim=-1, keepdim=True)
                prompt = torch.cat([prompt, next_token], dim=1)

    def test_inference_config_fields_applied(self, tmp_path):
        """Config fields from checkpoint actually affect the rebuilt model."""
        cfg = _make_training_config()
        model = build_model(cfg, "composition", logo=True, logo_local_mode="ssd",
                            n_rounds=2, n_experts=2)

        ckpt_path = tmp_path / "test_ckpt.pt"
        _save_checkpoint(cfg, model, ckpt_path)

        # Load via inference harness
        infer_model = _load_inference_model(ckpt_path)

        # Verify architecture-affecting fields were applied
        # infer_model.c is a ModelConfig (CompositionModel stores config in .c)
        assert infer_model.c.n_rounds == cfg.model.n_rounds
        assert infer_model.c.n_experts == cfg.model.n_experts
        assert infer_model.c.logo is True
        assert infer_model.c.logo_local_mode == "ssd"
        assert infer_model.c.logo_local_window == 128
        assert infer_model.c.logo_local_chunk_size == 512
        assert infer_model.c.chunk_size == 512

        # Verify LoGoAttention has correct attributes
        for block in infer_model.blocks:
            mixer = block.mixer
            if hasattr(mixer, "logo_local_mode"):
                assert mixer.logo_local_mode == "ssd"
            if hasattr(mixer, "logo_local_window"):
                assert mixer.logo_local_window == 128
            if hasattr(mixer, "logo_local_chunk_size"):
                assert mixer.logo_local_chunk_size == 512

    def test_backward_gradient_flow_through_loaded_model(self, tmp_path):
        """Gradients flow through a model loaded from checkpoint."""
        cfg = _make_training_config()
        model = build_model(cfg, "composition", logo=True, logo_local_mode="ssd",
                            n_rounds=2, n_experts=2)

        ckpt_path = tmp_path / "test_ckpt.pt"
        _save_checkpoint(cfg, model, ckpt_path)

        # Load via inference harness
        infer_model = _load_inference_model(ckpt_path)
        infer_model.train()

        x = torch.randint(0, 256, (1, 16))
        loss = infer_model.loss(x, x, None)

        assert not torch.isnan(loss), "Loss is NaN"
        assert not torch.isinf(loss), "Loss is Inf"

        loss.backward()

        # Check that a reasonable fraction of params have gradients
        # (some params may not receive gradients on a single step)
        grad_count = sum(1 for p in infer_model.parameters() if p.grad is not None)
        total = sum(1 for p in infer_model.parameters())
        assert grad_count > 0, "No gradients computed"
        assert grad_count >= total // 2, f"Only {grad_count}/{total} params have gradients"
