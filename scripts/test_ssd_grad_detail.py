"""Compare gradients per-parameter."""
import os
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"

import torch
import torch.nn.functional as F
from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.train.models import build_model

model_cfg = ModelConfig(
    d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
    d_ff=128, window=128, rms_eps=1e-6, rope_base=262144, vocab_size=256,
    logo=True, logo_local_mode="ssd", logo_local_window=None,
    logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128,
    mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
    act="relu2",
)
cfg = Config(
    model=model_cfg,
    data=DataConfig(batch_size=2, sequence_length=256, tokenizer="unicode"),
    train=TrainConfig(seed=42),
)

model_orig = build_model(cfg, "composition", n_rounds=2, re_inject=True, logo=True, logo_pool_ratio=4, logo_local_mode="ssd", logo_local_window=None, logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128)
model_orig = model_orig.cpu()

from tinylab.model.ssd_recompute import SSDRecompute
import tinylab.model.logo_attention as la
import tinylab.model.composition_model as cm

la.SSD = SSDRecompute
cm.SSD = SSDRecompute

model_new = build_model(cfg, "composition", n_rounds=2, re_inject=True, logo=True, logo_pool_ratio=4, logo_local_mode="ssd", logo_local_window=None, logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128)
model_new = model_new.cpu()
model_new.load_state_dict(model_orig.state_dict(), strict=False)

model_orig.train()
model_new.train()
x2 = torch.randint(0, 256, (2, 256))
tgt = torch.randint(0, 256, (2, 256))
from tinylab.model.swa import swa_mask
mask = swa_mask(model_cfg, device="cpu")

loss_orig = model_orig.full_loss(x2, tgt, mask)
loss_new = model_new.full_loss(x2, tgt, mask)
loss_orig.backward()
loss_new.backward()

# Compare gradients per-parameter
print(f"Loss orig: {loss_orig.item():.6f}")
print(f"Loss new: {loss_new.item():.6f}")
print()

for (n1, p1), (n2, p2) in zip(model_orig.named_parameters(), model_new.named_parameters()):
    if p1.grad is not None and p2.grad is not None:
        g1 = p1.grad
        g2 = p2.grad
        max_diff = (g1 - g2).abs().max().item()
        mean_diff = (g1 - g2).abs().mean().item()
        g1_norm = g1.abs().mean().item()
        rel_err = max_diff / (g1_norm + 1e-10)
        if rel_err > 1e-4:
            print(f"  {n1}: max_diff={max_diff:.6e}, mean_diff={mean_diff:.6e}, orig_mean={g1_norm:.6e}, rel_err={rel_err:.6e}")
