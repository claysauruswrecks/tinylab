"""Test SSDCheckpointed correctness and performance."""
import os
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"

import torch
from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.train.models import build_model
from tinylab.model.ssd_checkpointed import SSDCheckpointed
from tinylab.model.swa import swa_mask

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

# Build original
model_orig = build_model(cfg, "composition", n_rounds=2, re_inject=True, logo=True, logo_pool_ratio=4, logo_local_mode="ssd", logo_local_window=None, logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128)
model_orig = model_orig.cpu()

# Build checkpointed
import tinylab.model.logo_attention as la
import tinylab.model.composition_model as cm
import tinylab.model.ssd as ssd_mod

orig_ssd = la.SSD
la.SSD = SSDCheckpointed
cm.SSD = SSDCheckpointed
ssd_mod.SSD = SSDCheckpointed

model_ck = build_model(cfg, "composition", n_rounds=2, re_inject=True, logo=True, logo_pool_ratio=4, logo_local_mode="ssd", logo_local_window=None, logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128)
model_ck = model_ck.cpu()
model_ck.load_state_dict(model_orig.state_dict(), strict=False)

# Forward correctness
torch.manual_seed(123)
x = torch.randint(0, 256, (2, 256))
mask = torch.ones(2, 256, dtype=torch.bool)

model_orig.eval()
model_ck.eval()
with torch.no_grad():
    out_orig = model_orig(x, mask)
    out_ck = model_ck(x, mask)
diff = (out_orig - out_ck).abs().max().item()
print(f"Forward diff: {diff:.8f}")
print(f"  Orig: [{out_orig.min():.4f}, {out_orig.max():.4f}]")
print(f"  CK:   [{out_ck.min():.4f}, {out_ck.max():.4f}]")

# Backward correctness
model_orig.train()
model_ck.train()
x2 = torch.randint(0, 256, (2, 256))
tgt = torch.randint(0, 256, (2, 256))
mask = swa_mask(model_cfg, device="cpu")

loss_orig = model_orig.full_loss(x2, tgt, mask)
loss_ck = model_ck.full_loss(x2, tgt, mask)
loss_orig.backward()
loss_ck.backward()

print(f"\nLoss orig: {loss_orig.item():.6f}")
print(f"Loss ck:   {loss_ck.item():.6f}")
print()

# Show params with largest gradient differences
for (n1, p1), (n2, p2) in zip(model_orig.named_parameters(), model_ck.named_parameters()):
    if p1.grad is not None and p2.grad is not None:
        g1 = p1.grad
        g2 = p2.grad
        max_diff = (g1 - g2).abs().max().item()
        g1_norm = g1.abs().mean().item()
        rel_err = max_diff / (g1_norm + 1e-10)
        if rel_err > 1e-4:
            print(f"  {n1}: max_diff={max_diff:.6e}, rel_err={rel_err:.6e}")
