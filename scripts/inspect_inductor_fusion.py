#!/usr/bin/env python3
"""Analyze what Inductor fuses by inspecting the Dynamo graph and compile output.

Uses TORCHDYNAMO_VERBOSE=1 and torch._dynamo.utils.compile_times() to understand
the compilation pipeline and graph structure.
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"
os.environ["TORCHINDUCTOR_FREEZING"] = "1"
os.environ["TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS"] = "CPP"
os.environ["TORCHDYNAMO_VERBOSE"] = "1"

import torch
import torch._dynamo as dynamo
from tinylab.config import Config
from tinylab.train.models import build_model


def make_compiled_model():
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
    return model


# Patch compiled_loss to capture the graph
original_compiled_loss = None

def patched_compiled_loss(self, x, t, doc, use_checkpointing=False):
    """Wrapper to capture the compiled graph."""
    # Get the underlying forward + loss function
    from tinylab.model.composition_model import CompositionModel
    
    # Call the original compiled_loss
    return original_compiled_loss(self, x, t, doc, use_checkpointing)


print("=" * 80)
print("Inductor Fusion Analysis")
print("=" * 80)

model = make_compiled_model()
model = model.eval()

# First, compile without max-autotune to get faster compilation
print("\nCompiling with max-autotune...")
model.enable_compile(mode="max-autotune")

# Capture compile times
compile_start = torch._dynamo.utils.compile_times()

# Trigger compilation
x = torch.randint(0, 256, (4, 16384))
t = torch.randint(0, 256, (4, 16384))

print("\nRunning forward+backward to trigger compilation...")
loss = model.compiled_loss(x, t, None)
loss.backward()

# Get compile times
print("\n--- Compile Times ---")
# torch._dynamo.utils.compile_times() returns cumulative stats
# but we need to access it differently
print(f"  Compiled loss function warmup complete")

# Now run a second time (should be fast, no recompilation)
import time
t0 = time.perf_counter()
loss2 = model.compiled_loss(x, t, None)
loss2.backward()
t1 = time.perf_counter()
print(f"  Second step (compiled): {(t1-t0)*1000:.1f} ms")

# Count graph breaks by checking how many CompiledFunction events we see
# Use the profiler to see if we get one or multiple compiled regions
import torch.profiler as profiler

with profiler.profile(activities=[profiler.ProfilerActivity.CPU]) as prof:
    loss3 = model.compiled_loss(x, t, None)
    loss3.backward()

compiled_events = [e for e in prof.key_averages() if "CompiledFunction" in e.key]
print(f"\n  CompiledFunction events: {len(compiled_events)}")
if len(compiled_events) > 1:
    print(f"  WARNING: Multiple compiled regions suggest graph breaks!")
    for e in compiled_events:
        print(f"    {e.key}: {e.self_cpu_time_total/1e6:.1f} ms")
else:
    print(f"  GOOD: Single compiled region (no graph breaks in loss path)")

# Now let's check what ops are in the compiled graph
# by looking at the graph cache
print("\n--- Graph Analysis ---")
# Check if torch.compile cached the graph
if hasattr(model, 'compiled_loss') and hasattr(model.compiled_loss, '__wrapped__'):
    print(f"  compiled_loss is wrapped: True")

# Check the actual compiled code object
import inspect
try:
    src = inspect.getsource(model.compiled_loss)
    print(f"  compiled_loss source type: {type(src)}")
except:
    print(f"  compiled_loss source: <compiled, no source available>")

# Check torch._dynamo.graph_breaks if available
print(f"\n--- TorchDynamo Info ---")
print(f"  torch._dynamo version: {dynamo.__version__ if hasattr(dynamo, '__version__') else 'N/A'}")

# Check if we can get the compiled graph
try:
    # Get the underlying function that torch.compile wrapped
    inner = model.compiled_loss
    print(f"  Type: {type(inner)}")
    print(f"  Module: {getattr(inner, '__module__', 'N/A')}")
except Exception as e:
    print(f"  Error: {e}")

# Check Inductor config
print(f"\n--- Inductor Config ---")
print(f"  cpp.enable_kernel_profile: {torch._inductor.config.cpp.enable_kernel_profile}")
print(f"  cpp.max_autotune: {torch._inductor.config.cpp.max_autotune}")
print(f"  cpp.freezing: {torch._inductor.config.cpp.freezing}")
print(f"  cpu.enable_tracing: {torch._inductor.config.cpu.enable_tracing if hasattr(torch._inductor.config.cpu, 'enable_tracing') else 'N/A'}")

# Try to get the actual Triton/C++ kernels that were generated
# by checking the inductor cache
print(f"\n--- Cache Inspection ---")
cache_dir = os.environ.get("TORCHINDUCTOR_CACHE_DIR", "not set")
print(f"  TORCHINDUCTOR_CACHE_DIR: {cache_dir}")

# Check common cache paths
for cache_path in ["/tmp/torchinductor", f"{os.path.expanduser('~')}/.cache/torchinductor"]:
    if os.path.exists(cache_path):
        files = os.listdir(cache_path)
        print(f"  {cache_path}: {len(files)} entries")
        for f in sorted(files)[:5]:
            fp = os.path.join(cache_path, f)
            if os.path.isdir(fp):
                sub = os.listdir(fp)
                print(f"    {f}/: {len(sub)} entries")

print("\nDone.")
