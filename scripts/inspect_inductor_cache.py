#!/usr/bin/env python3
"""Find and inspect Inductor-generated C++/Triton kernels.

On the C++ backend, Inductor generates .cpp files in the cache directory.
This script finds them and shows the kernel source.
"""

import os
import glob
import re
from pathlib import Path

os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"
os.environ["TORCHINDUCTOR_FREEZING"] = "1"
os.environ["TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS"] = "CPP"

import torch
from tinylab.config import Config
from tinylab.train.models import build_model


def find_inductor_cache():
    """Find Inductor cache directories."""
    cache_dirs = []
    # Common locations
    for root in ["/tmp", Path.home() / ".cache", "/var/tmp"]:
        for d in Path(root).glob("torchinductor*"):
            if d.is_dir():
                cache_dirs.append(str(d))
    return cache_dirs


def analyze_kernel_file(filepath):
    """Analyze a generated kernel file for fusion patterns."""
    content = Path(filepath).read_text()
    
    # Look for fused kernel patterns
    fused_patterns = {
        "bmm_mul_add": bool(re.search(r'bmm.*mul.*add|add.*mul.*bmm', content, re.DOTALL)),
        "gemm_epilogue": bool(re.search(r'epilogue|gemm.*add|gemm.*mul', content, re.IGNORECASE)),
        "pointwise_fusion": bool(re.search(r'pointwise.*fusion|fuse.*kernel', content, re.IGNORECASE)),
        "matmul_only": bool(re.search(r'cblas.*gemm|sgemm|dgemm', content)),
        "einsum_einsum": bool(re.search(r'einsum|einsum_impl', content)),
        "elementwise_ops": bool(re.search(r'\*.*\+|\+.*\*|mul.*add|add.*mul', content)),
    }
    
    # Count kernel launches (kernel calls)
    kernel_calls = len(re.findall(r'launch_kernel|kernel_launch|run_kernel', content))
    
    # Count tensor operations
    tensor_ops = {
        'matmul': len(re.findall(r'matmul|gemm', content, re.IGNORECASE)),
        'mul': len(re.findall(r'\*[^=]', content)),
        'add': len(re.findall(r'\+[^=]', content)),
        'softmax': len(re.findall(r'softmax', content, re.IGNORECASE)),
        'cumsum': len(re.findall(r'cumsum', content, re.IGNORECASE)),
    }
    
    return {
        "fused_patterns": fused_patterns,
        "kernel_calls": kernel_calls,
        "tensor_ops": tensor_ops,
        "size_bytes": len(content),
    }


print("Finding Inductor cache directories...")
cache_dirs = find_inductor_cache()
if cache_dirs:
    print(f"Found {len(cache_dirs)} cache dirs:")
    for d in cache_dirs[:5]:
        print(f"  {d}")
else:
    print("No cache dirs found (code may not have been cached yet)")

# Build and compile to generate kernels
print("\nBuilding compiled model to generate kernels...")
config = Config()
object.__setattr__(config.model, "type", "composition")
object.__setattr__(config.model, "d_model", 256)
object.__setattr__(config.model, "n_layers", 3)
object.__setattr__(config.model, "window", 128)
object.__setattr__(config.model, "d_head", 64)
object.__setattr__(config.model, "q_heads", 2)
object.__setattr__(config.model, "kv_heads", 1)
object.__setattr__(config.model, "d_ff", 256)
object.__setattr__(config.model, "act", "relu2")
object.__setattr__(config.model, "vocab_size", 256)
object.__setattr__(config.model, "rms_eps", 1e-6)
object.__setattr__(config.model, "logo", True)
object.__setattr__(config.model, "logo_local_mode", "ssd")
object.__setattr__(config.model, "logo_window", 32)
object.__setattr__(config.model, "chunk_size", 512)
object.__setattr__(config.model, "n_rounds", 3)
object.__setattr__(config.model, "n_experts", 3)
object.__setattr__(config.model, "rope_base", 262144.0)
object.__setattr__(config.model, "logit_bias", "none")

model = build_model(config, "composition", n_rounds=3, n_experts=3,
                    logo=True, logo_local_mode="ssd")
model = model.eval()
model.enable_compile(mode="max-autotune")

# Trigger compilation
x = torch.randint(0, 256, (4, 16384))
t = torch.randint(0, 256, (4, 16384))
loss = model.compiled_loss(x, t, None)
loss.backward()
del loss, x, t

# Now find generated kernels
print("\nSearching for generated kernels...")
cache_dirs = find_inductor_cache()
kernel_files = []
for d in cache_dirs:
    for ext in ["*.cpp", "*.h", "*.py", "*.cu"]:
        kernel_files.extend(glob.glob(os.path.join(d, "**", ext), recursive=True))

print(f"Found {len(kernel_files)} generated files")

# Analyze top-level .cpp files for fusion
cpp_files = [f for f in kernel_files if f.endswith(".cpp")]
print(f"\n{len(cpp_files)} C++ kernel files")

for cf in sorted(cpp_files)[:10]:
    analysis = analyze_kernel_file(cf)
    size_kb = analysis["size_bytes"] / 1024
    print(f"\n  {os.path.basename(cf)} ({size_kb:.0f} KB)")
    for pattern, found in analysis["fused_patterns"].items():
        if found:
            print(f"    ✓ {pattern}")
    if analysis["kernel_calls"] > 0:
        print(f"    kernel_calls: {analysis['kernel_calls']}")
    if analysis["tensor_ops"]["matmul"] > 0:
        print(f"    matmul refs: {analysis['tensor_ops']['matmul']}")
    if analysis["tensor_ops"]["mul"] > 5 or analysis["tensor_ops"]["add"] > 5:
        print(f"    elementwise: mul={analysis['tensor_ops']['mul']}, add={analysis['tensor_ops']['add']}")

# Also check for the compiled graph export
print("\n--- Checking for FX graph export ---")
# Inductor can export the compiled graph as Python code
# Check the cache for .py files
py_files = [f for f in kernel_files if f.endswith(".py") and "fused" in f.lower()]
for pf in sorted(py_files)[:5]:
    print(f"  {pf}")
    # Show first few lines
    lines = Path(pf).read_text().split("\n")[:20]
    for line in lines:
        if line.strip() and not line.strip().startswith("#"):
            print(f"    {line[:120]}")
