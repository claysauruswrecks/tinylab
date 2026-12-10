"""Find where gelu is called in the backward pass."""
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import torch
import torch.nn.functional as F

# Monkey-patch F.gelu to trace calls
original_gelu = F.gelu
call_stack = []

def traced_gelu(input, *args, **kwargs):
    import traceback
    stack = traceback.extract_stack()
    # Find the first frame that's not this file or torch internals
    for frame in reversed(stack):
        if 'tinylab/model' in frame.filename and 'stochastic_act' not in frame.filename:
            call_stack.append(f"{frame.filename}:{frame.lineno} in {frame.name}: {frame.line}")
            break
    return original_gelu(input, *args, **kwargs)

F.gelu = traced_gelu

from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.train.models import build_model
from tinylab.model.swa import swa_mask

model_cfg = ModelConfig(
    d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
    d_ff=128, window=128, rms_eps=1e-6, rope_base=262144, vocab_size=256,
    logo=True, logo_local_mode="ssd", logo_local_window=None,
    logo_local_chunk_size=128, logo_global_window=None, logo_global_chunk_size=128,
    mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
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
loss = model.full_loss(idx, tgt, mask)
loss.backward()
for p in model.parameters():
    if p.grad is not None:
        p.grad.zero_()

call_stack.clear()

# Benchmark with tracing
loss = model.full_loss(idx, tgt, mask)
loss.backward()

print(f"\n=== GELU CALL SITES ({len(call_stack)} calls) ===")
for call in call_stack:
    print(f"  {call}")

# Count by file
from collections import Counter
files = Counter()
for call in call_stack:
    for part in call.split():
        if '.py:' in part:
            files.update([part.split(':')[0]])
            break

print(f"\n=== GELU BY FILE ===")
for fname, count in files.most_common():
    print(f"  {fname}: {count} calls")
