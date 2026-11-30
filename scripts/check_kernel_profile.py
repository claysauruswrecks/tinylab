#!/usr/bin/env python3
"""Check what Inductor is fusing.

Two methods:
1. Hook into torch._inductor.compile_fx to capture the FX graph
2. Run the compiled model with TORCHINDUCTOR_CPP_ENABLE_KERNEL_PROFILE=1
   and check the profiler output

The key question: is Inductor fusing bmm/mm matmuls, or are they still
separate aten::bmm / aten::mm kernel launches?
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"
os.environ["TORCHINDUCTOR_CPP_ENABLE_KERNEL_PROFILE"] = "1"

import torch
import torch.nn.functional as F
from torch.profiler import profile, ProfilerActivity
from torch._inductor import config
config.cpp.enable_kernel_profile = True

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
model.enable_compile(mode="max-autotune")

# Warmup
BS, T = 2, 1024
x = torch.randint(0, 256, (BS, T))
t = torch.randint(0, 256, (BS, T))
loss = model.compiled_loss(x, t, None)
loss.backward()
del loss, x, t
print("Warmup done")

# Now profile with kernel_profile enabled
print("\nProfiling with enable_kernel_profile=True...")
x = torch.randint(0, 256, (BS, T))
t = torch.randint(0, 256, (BS, T))

with profile(activities=[ProfilerActivity.CPU], record_shapes=True) as prof:
    h = model.body(x, None)
    logits = model.tied_logits(h[:, -1, :])
    loss = F.cross_entropy(logits, t[:, -1])
    loss.backward()

print("\n=== Profiler Events (all) ===")
events = list(prof.key_averages())
print(f"Total events: {len(events)}")

# Look for graph_0_cpp_fused_* entries
fused_events = [e for e in events if 'cpp_fused' in e.key]
print(f"\nFused kernel events (cpp_fused): {len(fused_events)}")
for e in fused_events:
    print(f"  {e.key}: {e.self_cpu_time_total/1e6:.3f} ms ({e.self_cpu_time_total/e.total_cpu_time*100:.0f}% of total)")

# Look for CompiledFunction/CompiledFunctionBackward
compiled_events = [e for e in events if 'CompiledFunction' in e.key]
print(f"\nCompiledFunction events: {len(compiled_events)}")
for e in compiled_events:
    print(f"  {e.key}: {e.self_cpu_time_total/1e6:.3f} ms")

# Show all events with significant time (>0.1ms)
print(f"\n=== Events > 0.1ms ===")
for e in sorted(events, key=lambda x: -x.self_cpu_time_total):
    ms = e.self_cpu_time_total / 1e6
    if ms > 0.1:
        print(f"  {e.key:60s} {ms:10.3f} ms")

# ATen kernel breakdown
aten_events = [e for e in events if e.key.startswith('aten::')]
aten_total = sum(e.self_cpu_time_total for e in aten_events)
print(f"\n=== ATen Kernels (sorted by time) ===")
for e in sorted(aten_events, key=lambda x: -x.self_cpu_time_total):
    ms = e.self_cpu_time_total / 1e6
    pct = ms / aten_total * 100 if aten_total > 0 else 0
    print(f"  {e.key:55s} {ms:10.3f} ms  {pct:5.1f}%")

# Save trace
prof.export_chrome_trace("/Users/couchetard/.hermes/cache/scratch/trace_kernel_profile.json")
print("\nTrace saved: trace_kernel_profile.json")
