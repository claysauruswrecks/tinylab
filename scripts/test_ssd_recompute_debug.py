"""Debug test for SSDRecompute."""
import os
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"

import torch
from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.model.ssd_recompute import SSDRecompute

model_cfg = ModelConfig(
    d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
    d_ff=128, window=128, rms_eps=1e-6, rope_base=262144, vocab_size=256,
    logo=True, logo_local_mode="ssd", logo_local_window=None,
    logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128,
    mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
    act="relu2",
)

ssd = SSDRecompute(
    d_model=256, n_heads=2, d_head=64, n_state=32, chunk_size=128,
    dt_min=0.001, dt_max=0.1, c=model_cfg, mode="parallel",
)
ssd = ssd.cpu()
ssd.eval()

x = torch.randn(2, 256, 256)
print(f"Input shape: {x.shape}")
print(f"SSD chunk_size: {ssd.chunk_size}")
print(f"SSD n_heads: {ssd.n_heads}")

try:
    with torch.no_grad():
        out = ssd(x)
    print(f"Output shape: {out.shape}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
