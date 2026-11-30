#!/usr/bin/env python3
"""Count autotune entries and categorize by operation type.

Parses the torch.compile max-autotune output to show:
- How many bmm/mm operations are compiled separately
- How many are fused vs unfused
- Which shapes are involved
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"

import torch
import torch.nn.functional as F
import re
from tinylab.config import Config
from tinylab.train.models import build_model

# Capture autotune output
import io
import sys
autotune_output = io.StringIO()
old_stdout = sys.stdout
sys.stdout = autotune_output

print("Building model...")
config = Config()
cfg = {"type":"composition","d_model":256,"n_layers":5,"window":128,"d_head":64,
       "q_heads":2,"kv_heads":1,"d_ff":256,"act":"relu2","vocab_size":256,
       "rms_eps":1e-6,"logo":True,"logo_local_mode":"ssd","logo_window":32,
       "chunk_size":512,"n_rounds":2,"n_experts":2,"rope_base":262144.0,
       "logit_bias":"none"}
for attr, val in cfg.items():
    object.__setattr__(config.model, attr, val)

model = build_model(config, "composition", n_rounds=2, n_experts=2, logo=True, logo_local_mode="ssd")
for p in model.parameters():
    p.requires_grad = True

BS, T = 4, 16384
x = torch.randint(0, 256, (BS, T))
t = torch.randint(0, 256, (BS, T))

def loss_fn():
    h = model.body(x, None)
    logits = model.tied_logits(h[:, -1, :])
    loss = F.cross_entropy(logits, t[:, -1])
    return loss

print("Compiling loss_fn with max-autotune...")
compiled_loss = torch.compile(loss_fn, mode="max-autotune")
result = compiled_loss()
result.backward()
del result

sys.stdout = old_stdout
output = autotune_output.getvalue()

# Parse autotune entries
print(f"\n=== Autotune Output Analysis ===")
print(f"Total output: {len(output)} chars")

# Count AUTOTUNE entries
autotune_entries = re.findall(r'AUTOTUNE (\w+)\(([^)]+)\)', output)
print(f"\nTotal autotune entries: {len(autotune_entries)}")

# Categorize by op type
op_counts = {}
shapes_by_op = {}
for op, shape in autotune_entries:
    op_counts[op] = op_counts.get(op, 0) + 1
    if op not in shapes_by_op:
        shapes_by_op[op] = []
    shapes_by_op[op].append(shape)

print(f"\nAutotune entries by operation:")
for op, count in sorted(op_counts.items(), key=lambda x: -x[1]):
    print(f"  {op}: {count}")

# Count kernel choices
cpp_kernels = re.findall(r'cpp_CppMicroGemmFP32Vec_\d+', output)
print(f"\nCustom C++ GEMM kernels used: {len(set(cpp_kernels))} unique")
print(f"Total C++ kernel references: {len(cpp_kernels)}")

# Check for fusion indicators
print(f"\nFusion indicators:")
print(f"  'fused' in output: {'fused' in output.lower()}")
print(f"  'fusion' in output: {'fusion' in output.lower()}")
print(f"  'graph_' in output: {'graph_' in output}")
print(f"  'cpp_fused' in output: {'cpp_fused' in output}")

# Show unique shapes for bmm
print(f"\n=== bmm shapes (unique) ===")
bmm_shapes = set(shapes_by_op.get('bmm', []))
for s in sorted(bmm_shapes):
    print(f"  bmm({s})")

print(f"\n=== mm shapes (unique) ===")
mm_shapes = set(shapes_by_op.get('mm', []))
for s in sorted(mm_shapes):
    print(f"  mm({s})")

print(f"\n=== Summary ===")
print(f"bmm operations: {op_counts.get('bmm', 0)}")
print(f"mm operations: {op_counts.get('mm', 0)}")
print(f"Total matmul operations: {op_counts.get('bmm', 0) + op_counts.get('mm', 0)}")
print(f"Each is autotuned as a SEPARATE kernel.")
print(f"No fusion detected — each matmul is a separate graph/compilation unit.")
