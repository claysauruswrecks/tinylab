#!/usr/bin/env python3
"""Check what Inductor is fusing on CPU.

Uses TORCH_COMPILE_DEBUG=1 to dump IR pre/post fusion and output_code.py.
Also checks TORCHINDUCTOR_DEBUG_FUSION=1 for fusion comments.

Reads the compiled graph for the backward pass of the composition model.
"""

import os
os.environ["TORCH_COMPILE_DEBUG"] = "1"
os.environ["TORCHINDUCTOR_FORCE_DISABLE_CACHES"] = "1"
os.environ["TORCHINDUCTOR_DEBUG_FUSION"] = "1"
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"

import torch
import torch.nn.functional as F
from pathlib import Path
from tinylab.config import Config
from tinylab.train.models import build_model

print("Building model with compilation...")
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
model.enable_compile(mode="max-autotune")

# Warmup compilation
BS, T = 4, 16384
x = torch.randint(0, 256, (BS, T))
t = torch.randint(0, 256, (BS, T))
loss = model.compiled_loss(x, t, None)
loss.backward()
del loss, x, t
print("Compilation done. Looking for debug artifacts...")

# Find debug directories
debug_dirs = []
base_dirs = [Path("/tmp"), Path("."), Path.home() / ".hermes" / "cache" / "scratch"]
for base in base_dirs:
    if base.exists():
        for d in base.glob("torchinductor*/**/"):
            if d.is_dir() and d.name.startswith("model") and (d / "output_code.py").exists():
                debug_dirs.append(d)
        for d in base.glob("torchinductor*/**/"):
            if d.is_dir() and d.name.startswith("aot") and (d / "output_code.py").exists():
                debug_dirs.append(d)

# Also try the standard location
std = Path("/tmp/torchinductor_root")
if std.exists():
    for d in std.glob("*/model*/"):
        if (d / "output_code.py").exists():
            debug_dirs.append(d)
    for d in std.glob("*/aot*/"):
        if (d / "output_code.py").exists():
            debug_dirs.append(d)

# Deduplicate
seen = set()
unique_dirs = []
for d in debug_dirs:
    s = str(d.resolve())
    if s not in seen:
        seen.add(s)
        unique_dirs.append(d)
debug_dirs = unique_dirs

if not debug_dirs:
    print("No debug artifacts found. Trying broader search...")
    for d in Path("/tmp").rglob("output_code.py"):
        debug_dirs.append(d.parent)
    for d in Path(".").rglob("output_code.py"):
        debug_dirs.append(d.parent)
    seen = set()
    unique_dirs = []
    for d in debug_dirs:
        s = str(d.resolve())
        if s not in seen:
            seen.add(s)
            unique_dirs.append(d)
    debug_dirs = unique_dirs

if not debug_dirs:
    print("No output_code.py found anywhere. Check TORCH_COMPILE_DEBUG output for paths.")
    exit(0)

print(f"\nFound {len(debug_dirs)} debug directories:")
for d in debug_dirs:
    print(f"  {d}")

# Analyze each debug directory
for d in debug_dirs:
    print(f"\n{'='*60}")
    print(f"Analyzing: {d}")
    print(f"{'='*60}")

    # Check files present
    files = [f.name for f in d.iterdir() if f.is_file()]
    print(f"Files: {sorted(files)}")

    # Read output_code.py and extract fused kernel names
    code_file = d / "output_code.py"
    if code_file.exists():
        code = code_file.read_text()
        # Find fused kernel names
        import re
        fused_kernels = re.findall(r'cpp_fused_([a-zA-Z0-9_]+)', code)
        fused_kernels = sorted(set(fused_kernels))
        if fused_kernels:
            print(f"\nFused kernels found ({len(fused_kernels)}):")
            for k in fused_kernels[:30]:
                print(f"  graph_0_cpp_fused_{k}")
            if len(fused_kernels) > 30:
                print(f"  ... and {len(fused_kernels) - 30} more")
        else:
            print("\nNo fused kernels found in output_code.py")

    # Read ir_post_fusion.txt to see fusion groups
    ir_file = d / "ir_post_fusion.txt"
    if ir_file.exists():
        ir_text = ir_file.read_text()
        # Count SchedulerNode entries (each is a fused kernel group)
        nodes = re.findall(r'buf\d+:', ir_text)
        print(f"\nIR post-fusion: {len(nodes)} SchedulerNode groups (fused kernel groups)")

    # Read ir_pre_fusion.txt
    ir_pre = d / "ir_pre_fusion.txt"
    if ir_pre.exists():
        ir_text = ir_pre.read_text()
        nodes = re.findall(r'buf\d+:', ir_text)
        print(f"IR pre-fusion: {len(nodes)} SchedulerNode groups")

    # Read fx_graph_readable.py
    fx_file = d / "fx_graph_readable.py"
    if fx_file.exists():
        fx_text = fx_file.read_text()
        # Count aten ops
        aten_ops = re.findall(r'aten::(\w+)', fx_text)
        op_counts = {}
        for op in aten_ops:
            op_counts[op] = op_counts.get(op, 0) + 1
        print(f"\nFX Graph aten ops ({len(aten_ops)} total):")
        for op, count in sorted(op_counts.items(), key=lambda x: -x[1])[:20]:
            print(f"  aten::{op}: {count}")
