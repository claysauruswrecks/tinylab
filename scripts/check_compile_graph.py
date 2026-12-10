"""Check what torch.compile produces for our model."""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import torch
from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.train.models import build_model
from tinylab.model.swa import swa_mask

model_cfg = ModelConfig(
    d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
    d_ff=128, window=128, rms_eps=1e-6, rope_base=262144, vocab_size=256,
    logo=True, logo_local_mode="ssd", logo_local_window=None,
    logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128,
    mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
    act="relu2",  # match benchmark
)
cfg = Config(
    model=model_cfg,
    data=DataConfig(batch_size=2, sequence_length=16384, tokenizer="unicode"),
    train=TrainConfig(seed=42),
)
model = build_model(cfg, "composition", n_rounds=2, re_inject=True, logo=True, logo_pool_ratio=4, logo_local_mode="ssd", logo_local_window=None, logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128)
model = model.cpu()
model.train()
model.enable_compile(mode="reduce-overhead")

# Warmup
idx = torch.randint(0, 256, (2, 16384))
tgt = torch.randint(0, 256, (2, 16384))
mask = swa_mask(model_cfg, device="cpu")
loss = model.compiled_loss(idx, tgt, mask)
loss.backward()
for p in model.parameters():
    if p.grad is not None:
        p.grad.zero_()

# Get the graph for the compiled loss
print("=== Checking compiled graph structure ===")
print(f"compiled_loss type: {type(model.compiled_loss)}")

# Check if it's a torch._dynamo.eval_frame.OptimizedModule
if hasattr(model.compiled_loss, '_orig_mod'):
    print(f"Underlying function: {model.compiled_loss._orig_mod}")

# Count graph breaks
print(f"\n=== TorchDynamo stats ===")
print(f"Compilation cache info: {torch._dynamo.config}")

# Try to explain the graph (may be slow)
print(f"\n=== Trying to get graph break info ===")
from torch._dynamo.explain import explain
try:
    result = explain(model.compiled_loss, idx, tgt, mask)
    print(f"Graph breaks: {result.graph_breaks}")
    print(f"Missing graph breaks: {result.missing_graph_breaks}")
    print(f"Exception: {result.exception}")
except Exception as e:
    print(f"explain failed: {e}")
