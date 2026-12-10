"""Direct SSD forward comparison: original SSD vs SSDRecompute."""
import os
os.environ["OMP_NUM_THREADS"] = "4"
os.environ["MKL_NUM_THREADS"] = "4"
os.environ["OPENBLAS_NUM_THREADS"] = "4"

import torch
from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.train.models import build_model
from tinylab.model.ssd_recompute import SSDRecompute
import tinylab.model.logo_attention as la

# Build original model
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
model_orig.eval()

# Monkey-patch SSD in all modules that import it
import tinylab.model.ssd as ssd_mod
ssd_mod.SSD = SSDRecompute
la.SSD = SSDRecompute
cm_ssd = __import__('tinylab.model.composition_model', fromlist=['SSD'])
cm_ssd.SSD = SSDRecompute

model_new = build_model(cfg, "composition", n_rounds=2, re_inject=True, logo=True, logo_pool_ratio=4, logo_local_mode="ssd", logo_local_window=None, logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128)
model_new = model_new.cpu()
model_new.load_state_dict(model_orig.state_dict(), strict=False)
model_new.eval()

torch.manual_seed(123)
x = torch.randint(0, 256, (2, 256))
mask = torch.ones(2, 256, dtype=torch.bool)

# Full model forward comparison
with torch.no_grad():
    out_orig = model_orig(x, mask)
    out_new = model_new(x, mask)
    diff = (out_orig - out_new).abs().max().item()
    print(f"Full model diff: {diff:.8f}")
    print(f"  Orig: [{out_orig.min():.4f}, {out_orig.max():.4f}]")
    print(f"  New:  [{out_new.min():.4f}, {out_new.max():.4f}]")
