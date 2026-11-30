#!/usr/bin/env python3
"""Parse generated Inductor code to count kernel calls.

The TORCH_LOGS=output_code generates C++ code that shows exactly
which operations are fused and which are separate kernel calls.
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"
os.environ["TORCH_LOGS"] = "graph_breaks,graph_code,output_code,autotuning"

import torch
import torch.nn.functional as F
from tinylab.config import Config
from tinylab.train.models import build_model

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

BS, T = 2, 1024
x = torch.randint(0, 256, (BS, T))
t = torch.randint(0, 256, (BS, T))

def loss_fn(x, t):
    h = model.body(x, None)
    logits = model.tied_logits(h[:, -1, :])
    loss = F.cross_entropy(logits, t[:, -1])
    return loss

print("Compiling with TORCH_LOGS...")
compiled_loss = torch.compile(loss_fn, mode="max-autotune")
result = compiled_loss(x, t)
result.backward()
del result

# Parse the output file
import re
from pathlib import Path

# Find the output file path from the log
# The path is in the log output. We need to capture it.
# For now, let's search for the torchinductor directory
torchinductor_dir = Path("/tmp")
output_files = list(torchinductor_dir.glob("**/torchinductor_*/fl/*.py"))
if not output_files:
    torchinductor_dir = Path.home()
    output_files = list(torchinductor_dir.glob("**/torchinductor_*/fl/*.py"))

if not output_files:
    # Try the standard temp location
    output_files = list(Path("/var/folders").rglob("torchinductor_*/fl/*.py"))

if output_files:
    # Read the first output file
    code_file = output_files[0]
    print(f"\nReading: {code_file}")
    code = code_file.read_text()
    
    # Count kernel calls
    fused_kernels = re.findall(r'cpp_fused_\w+', code)
    extern_kernels = re.findall(r'extern_kernels\.(\w+)', code)
    
    print(f"\n=== Kernel Call Analysis ===")
    print(f"Fused C++ kernels: {len(set(fused_kernels))} unique")
    for k in sorted(set(fused_kernels)):
        print(f"  {k}")
    
    print(f"\nExtern kernel calls: {len(extern_kernels)}")
    for k in sorted(set(extern_kernels)):
        print(f"  extern_kernels.{k}")
    
    # Count graph breaks
    graph_breaks = re.findall(r'graph_break: (.+)', code)
    print(f"\nGraph breaks in code: {len(graph_breaks)}")
    
    # Count extern_kernels.mm and extern_kernels.bmm
    mm_calls = len([k for k in extern_kernels if k == 'mm'])
    bmm_calls = len([k for k in extern_kernels if k == 'bmm'])
    print(f"\nSeparate matmul kernel calls:")
    print(f"  extern_kernels.mm: {mm_calls}")
    print(f"  extern_kernels.bmm: {bmm_calls}")
    print(f"  Total matmul calls: {mm_calls + bmm_calls}")
    
    # Count source nodes per graph partition
    partitions = re.findall(r'# Topologically Sorted Source Nodes: \[(.*?)\]', code)
    print(f"\nGraph partitions: {len(partitions)}")
    for i, nodes in enumerate(partitions[:10]):
        node_list = [n.strip() for n in nodes.split(',')]
        print(f"  Partition {i}: {len(node_list)} nodes — {', '.join(node_list[:8])}")
else:
    print("No output files found. Run with TORCH_LOGS=output_code to generate them.")
