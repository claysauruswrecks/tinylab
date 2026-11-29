"""Check 2D param shapes for Muon Newton-Schulz cost analysis."""

import os
os.environ["OMP_NUM_THREADS"] = "12"

import torch
from tinylab.config import Config
from tinylab.train.models import build_model

config = Config()
object.__setattr__(config.model, "type", "composition")
object.__setattr__(config.model, "d_model", 256)
object.__setattr__(config.model, "n_layers", 3)
object.__setattr__(config.model, "window", 128)
object.__setattr__(config.model, "d_head", 64)
object.__setattr__(config.model, "q_heads", 2)
object.__setattr__(config.model, "kv_heads", 1)
object.__setattr__(config.model, "d_ff", 256)
object.__setattr__(config.model, "act", "relu2")
object.__setattr__(config.model, "vocab_size", 256)
object.__setattr__(config.model, "rms_eps", 1e-6)
object.__setattr__(config.model, "logo", True)
object.__setattr__(config.model, "logo_local_mode", "ssd")
object.__setattr__(config.model, "logo_window", 32)
object.__setattr__(config.model, "chunk_size", 512)
object.__setattr__(config.model, "n_rounds", 3)
object.__setattr__(config.model, "n_experts", 3)
object.__setattr__(config.model, "rope_base", 262144.0)
object.__setattr__(config.model, "logit_bias", "none")

model = build_model(config, "composition", n_rounds=3, n_experts=3, logo=True, logo_local_mode="ssd")
model = model.eval()

print("All parameters:")
for name, p in model.named_parameters():
    print(f"  {name:40s} shape={str(tuple(p.shape)):>30s} numel={p.numel():>10,} ndim={p.ndim}")

print(f"\nTotal params: {sum(p.numel() for p in model.parameters()):,}")
print(f"2D params: {sum(p.numel() for p in model.parameters() if p.ndim == 2):,}")
print(f"3D params: {sum(p.numel() for p in model.parameters() if p.ndim == 3):,}")
print(f"1D params: {sum(p.numel() for p in model.parameters() if p.ndim == 1):,}")
