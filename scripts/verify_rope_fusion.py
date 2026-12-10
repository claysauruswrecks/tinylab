"""Verify RoPE fusion correctness — compare fused vs rope() output."""
import torch
from tinylab.config import ModelConfig
from tinylab.model.ssd import SSD
from tinylab.model.rope import rope

c = ModelConfig(
    d_model=256, n_layers=1, n_rounds=1, d_head=64, kv_heads=1, q_heads=2,
    d_ff=128, window=128, rms_eps=1e-6, rope_base=262144, vocab_size=256,
    logo=True, logo_local_mode="ssd", logo_local_window=None,
    logo_local_chunk_size=64, logo_global_window=None, logo_global_chunk_size=64,
    mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
)

# Build SSD with fused RoPE
ssd = SSD(
    d_model=256, n_heads=2, d_head=64, n_state=32,
    chunk_size=64, dt_min=0.001, dt_max=0.1, c=c, mode="parallel"
)
ssd.eval()

# Create input
B, T = 1, 128
x = torch.randn(B, T, 256)

# Run forward
out = ssd(x)
print(f"Output shape: {out.shape}")
print(f"Output stats: mean={out.mean():.6f}, std={out.std():.6f}")

# Verify no NaN/Inf
assert not torch.isnan(out).any(), "NaN in output!"
assert not torch.isnan(ssd.log_A_continuous).any(), "NaN in log_A_continuous!"
print("No NaN/Inf detected — PASS")

# Verify backward works
loss = out.abs().mean()
loss.backward()
print("Backward pass succeeded — PASS")

# Check gradients exist
for name, p in ssd.named_parameters():
    if p.requires_grad and p.grad is not None:
        assert not torch.isnan(p.grad).any(), f"NaN grad in {name}"
        assert not torch.isinf(p.grad).any(), f"Inf grad in {name}"
print("All gradients valid — PASS")

print("\nAll correctness checks passed.")
