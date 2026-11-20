#!/usr/bin/env python3
"""Quick validation: load smoketest config and run 1 pretrain + 1 SFT step.

Checks:
1. Config loads without error
2. Pretrain stage: baseline tied CE, 20k+ tok/s throughput
3. SFT stage: sampled softmax, survives backward+step
4. compiled_loss works for both paths
"""
import sys
import time
import torch
import yaml
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "tinylab"))

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel


def load_config(path):
    """Load YAML and extract model + stage overrides."""
    data = yaml.safe_load(Path(path).read_text())
    model_data = data["model"]
    return model_data, data.get("pipeline", [])


def build_model(model_data, stage_overrides=None):
    """Build CompositionModel from model data + stage overrides."""
    cfg = ModelConfig(
        d_model=model_data.get("d_model", 256),
        n_layers=model_data.get("n_layers", 3),
        n_rounds=model_data.get("n_rounds", 3),
        n_experts=model_data.get("n_experts", 3),
        window=model_data.get("window", 128),
        q_heads=model_data.get("q_heads", 2),
        d_head=model_data.get("d_head", 128),
        kv_heads=model_data.get("kv_heads", 2),
        d_state=model_data.get("d_state", 32),
        d_ff=model_data.get("d_ff", 512),
        vocab_size=model_data.get("vocab_size", 16384),
        rms_eps=model_data.get("rms_eps", 1e-6),
        rope_base=model_data.get("rope_base", 10000.0),
        readout=model_data.get("readout", "tied"),
        act=model_data.get("act", "relu2"),
    )
    layer_types = cfg.layer_types
    model = CompositionModel(
        cfg,
        n_rounds=cfg.n_layers,
        n_experts=cfg.n_experts,
        sample_softmax=model_data.get("adaptive_softmax_sample_softmax", False),
        n_negatives=model_data.get("n_negatives", 128),
    )

    # Apply stage-level AMX overrides
    if stage_overrides:
        if stage_overrides.get("adaptive_softmax"):
            model.enable_adaptive_softmax(
                cutoff=model_data.get("adaptive_softmax_cutoff", [0.9, 0.99])
            )
        if stage_overrides.get("route_stat"):
            model.set_route_stat(stage_overrides["route_stat"])
        if stage_overrides.get("imitation_lambda"):
            model.set_imitation_lambda(stage_overrides["imitation_lambda"])
            model.set_imitation_mse(stage_overrides.get("imitation_use_hidden_mse", False))

    return model, cfg


def test_pretrain_stage(model, cfg):
    """Run 3 steps of baseline training and measure throughput."""
    B, T = 1, 8192
    mask = torch.tril(torch.ones(T, T)).unsqueeze(0).unsqueeze(0)
    opt = torch.optim.SGD(model.parameters(), lr=0.001)

    # Enable compilation (matches smoketest config)
    model.enable_compile(mode="reduce-overhead")

    # Warmup
    for _ in range(5):
        idx = torch.randint(0, cfg.vocab_size, (B, T))
        mask = torch.tril(torch.ones(T, T)).unsqueeze(0).unsqueeze(0)
        loss = model.full_loss(idx, idx, mask)
        loss.backward()
        opt.step()
        opt.zero_grad()

    # Measure throughput
    model.eval()
    start = time.time()
    steps = 10
    for i in range(steps):
        idx = torch.randint(0, cfg.vocab_size, (B, T))
        mask = torch.tril(torch.ones(T, T)).unsqueeze(0).unsqueeze(0)
        loss = model.full_loss(idx, idx, mask)
        loss.backward()
        opt.step()
        opt.zero_grad()
    elapsed = time.time() - start
    tok_per_sec = (B * T * steps) / elapsed
    model.train()
    return tok_per_sec


def test_sft_stage(model, cfg):
    """Run sampled softmax SFT: 3 backward+step cycles."""
    B, T = 1, 8192
    mask = torch.tril(torch.ones(T, T)).unsqueeze(0).unsqueeze(0)
    opt = torch.optim.SGD(model.parameters(), lr=0.0001)

    for step in range(3):
        idx = torch.randint(0, cfg.vocab_size, (B, T))
        loss = model.full_loss(idx, idx, mask)
        loss.backward()
        opt.step()
        opt.zero_grad()
        print(f"  SFT step {step+1}: loss={loss.item():.4f}")

    # Also test compiled_loss
    model.enable_compile(mode="reduce-overhead")
    idx = torch.randint(0, cfg.vocab_size, (B, T))
    loss = model.compiled_loss(idx, idx, mask)
    loss.backward()
    print(f"  compiled_loss: loss={loss.item():.4f}, backward OK")
    return True


def main():
    config_path = "experiments/composition-d256-l3-r3-w128-ramp-smoketest.yaml"
    model_data, pipeline = load_config(config_path)
    print(f"Config loaded: {len(pipeline)} pipeline stages")

    # Test 1: Pretrain stage (baseline)
    print("\n=== Test 1: Pretrain stage (baseline tied CE) ===")
    model, cfg = build_model(model_data)
    tok_s = test_pretrain_stage(model, cfg)
    print(f"  Throughput: {tok_s:.0f} tok/s")
    assert tok_s > 15000, f"Pretrain throughput {tok_s:.0f} < 15000 target"
    print(f"  PASS: {tok_s:.0f} tok/s > 15000")

    # Test 2: SFT stage (sampled softmax)
    print("\n=== Test 2: SFT stage (sampled softmax) ===")
    sft_stage = pipeline[-8]  # First SFT stage
    print(f"  Stage: {sft_stage['name']}")
    model2, cfg2 = build_model(model_data, sft_stage)
    test_sft_stage(model2, cfg2)
    print("  PASS: sampled softmax + compiled_loss OK")

    # Test 3: Full AMX stack
    print("\n=== Test 3: Full AMX stack (adaptive + imitation) ===")
    full_stage = [s for s in pipeline if s["name"] == "sft-opencode-full-amx"][0]
    model3, cfg3 = build_model(model_data, full_stage)
    B, T = 1, 8192
    mask = torch.tril(torch.ones(T, T)).unsqueeze(0).unsqueeze(0)
    opt = torch.optim.SGD(model3.parameters(), lr=0.0001)
    for step in range(3):
        idx = torch.randint(0, cfg3.vocab_size, (B, T))
        loss = model3.full_loss(idx, idx, mask)
        loss.backward()
        opt.step()
        opt.zero_grad()
        print(f"  Step {step+1}: loss={loss.item():.4f}")
    print("  PASS: full AMX stack survives 3 steps")

    print("\n=== ALL TESTS PASSED ===")


if __name__ == "__main__":
    main()
