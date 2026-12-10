"""Direct SSD layer forward comparison."""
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

# Create SSD instances directly
torch.manual_seed(42)
ssd_orig = SSD(d_model=256, n_heads=2, d_head=64, n_state=32, chunk_size=128, c=c).cpu()
ssd_orig.eval()

torch.manual_seed(42)
ssd_new = SSDRecompute(d_model=256, n_heads=2, d_head=64, n_state=32, chunk_size=128, c=c).cpu()
ssd_new.eval()

# Copy weights
ssd_new.load_state_dict(ssd_orig.state_dict(), strict=False)

# Test
torch.manual_seed(123)
x = torch.randn(2, 256, 256)

with torch.no_grad():
    out_orig = ssd_orig(x)
    out_new = ssd_new(x)
    diff = (out_orig - out_new).abs().max().item()
    print(f"SSD layer diff: {diff:.8f}")
    print(f"  Orig: [{out_orig.min():.4f}, {out_orig.max():.4f}]")
    print(f"  New:  [{out_new.min():.4f}, {out_new.max():.4f}]")
    if diff > 1e-5:
        print("MISMATCH - investigating chunk by chunk...")
        # Compare per-chunk
        B, T, D = x.shape
        C = 128
        nc = (T + C - 1) // C
        pad = nc * C - T
        if pad > 0:
            x_pad = torch.nn.functional.pad(x, (0, 0, 0, pad))
        else:
            x_pad = x
        for i in range(nc):
            x_chunk = x_pad[:, i*C:(i+1)*C]
            o_orig = ssd_orig(x_chunk)
            o_new = ssd_new(x_chunk)
            d = (o_orig - o_new).abs().max().item()
            print(f"  Chunk {i}: diff={d:.8f}, orig=[{o_orig.min():.4f}, {o_orig.max():.4f}], new=[{o_new.min():.4f}, {o_new.max():.4f}]")
