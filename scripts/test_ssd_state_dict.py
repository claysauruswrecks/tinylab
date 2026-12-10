"""Check if state dict copy is correct."""
import os
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"

import torch
from tinylab.config import ModelConfig
from tinylab.model.ssd import SSD
from tinylab.model.ssd_recompute import SSDRecompute

c = ModelConfig(
    d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
    d_ff=128, window=128, rms_eps=1e-6, rope_base=262144, vocab_size=256,
    logo=True, logo_local_mode="ssd", logo_local_window=None,
    logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128,
    mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
    act="relu2",
)

torch.manual_seed(42)
ssd_orig = SSD(d_model=256, n_heads=2, d_head=64, n_state=32, chunk_size=128, c=c).cpu()
ssd_orig.eval()

torch.manual_seed(42)
ssd_new = SSDRecompute(d_model=256, n_heads=2, d_head=64, n_state=32, chunk_size=128, c=c).cpu()
ssd_new.eval()

# Check state dict keys
orig_keys = set(ssd_orig.state_dict().keys())
new_keys = set(ssd_new.state_dict().keys())
print(f"Original keys: {sorted(orig_keys)}")
print(f"New keys: {sorted(new_keys)}")
print(f"Only in orig: {orig_keys - new_keys}")
print(f"Only in new: {new_keys - orig_keys}")

# Copy weights
ssd_new.load_state_dict(ssd_orig.state_dict(), strict=False)

# Check if weights match
for name in orig_keys & new_keys:
    orig_t = ssd_orig.state_dict()[name]
    new_t = ssd_new.state_dict()[name]
    diff = (orig_t - new_t).abs().max().item()
    if diff > 1e-6:
        print(f"  {name}: diff={diff:.8f}")

# Test
torch.manual_seed(123)
x = torch.randn(2, 256, 256)

with torch.no_grad():
    out_orig = ssd_orig(x)
    out_new = ssd_new(x)
    diff = (out_orig - out_new).abs().max().item()
    print(f"\nSSD layer diff: {diff:.8f}")
