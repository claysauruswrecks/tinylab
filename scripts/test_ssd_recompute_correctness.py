"""Quick correctness test for SSDRecompute vs original SSD."""
import os
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"

import torch
import torch.nn.functional as F
from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.train.models import build_model

# Build model with original SSD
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

# Build original model
model_orig = build_model(cfg, "composition", n_rounds=2, re_inject=True, logo=True, logo_pool_ratio=4, logo_local_mode="ssd", logo_local_window=None, logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128)
model_orig = model_orig.cpu()
model_orig.eval()

# Build model with SSDRecompute
from tinylab.model.ssd_recompute import SSDRecompute
import tinylab.model.logo_attention as la
import tinylab.model.composition_model as cm

# Save original SSD class
orig_ssd = la.SSD

# Monkey-patch SSD to use SSDRecompute
la.SSD = SSDRecompute
cm.SSD = SSDRecompute

model_new = build_model(cfg, "composition", n_rounds=2, re_inject=True, logo=True, logo_pool_ratio=4, logo_local_mode="ssd", logo_local_window=None, logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128)
model_new = model_new.cpu()
model_new.load_state_dict(model_orig.state_dict(), strict=False)
model_new.eval()

# Test forward pass
torch.manual_seed(123)
x = torch.randint(0, 256, (2, 256))

mask = torch.ones(2, 256, dtype=torch.bool)
with torch.no_grad():
    out_orig = model_orig(x, mask)
    out_new = model_new(x, mask)

diff = (out_orig - out_new).abs().max().item()
print(f"Max diff: {diff:.8f}")
print(f"Original output range: [{out_orig.min():.4f}, {out_orig.max():.4f}]")
print(f"New output range: [{out_new.min():.4f}, {out_new.max():.4f}]")

if diff < 1e-4:
    print("PASS: Forward outputs match!")
else:
    print(f"FAIL: Outputs differ by {diff:.6f}")

# Test backward pass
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

# Compare gradients
total_diff = 0
count = 0
for (n1, p1), (n2, p2) in zip(model_orig.named_parameters(), model_new.named_parameters()):
    if p1.grad is not None and p2.grad is not None:
        gdiff = (p1.grad - p2.grad).abs().max().item()
        total_diff += gdiff
        count += 1

avg_diff = total_diff / count if count > 0 else 0
print(f"\nGradient comparison ({count} params):")
print(f"  Max grad diff: {total_diff:.8f}")
print(f"  Avg grad diff: {avg_diff:.8f}")

if avg_diff < 1e-4:
    print("PASS: Gradients match!")
else:
    print(f"FAIL: Gradients differ by avg {avg_diff:.6f}")
