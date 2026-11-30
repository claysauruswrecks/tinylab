#!/usr/bin/env python3
"""Check Inductor fusion by compiling loss_fn directly and inspecting.

Uses torch.compile with mode='max-autotune' on a raw loss function,
then inspects the compiled graph using torch._dynamo's internal APIs.
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"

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

BS, T = 4, 16384
x = torch.randint(0, 256, (BS, T))
t = torch.randint(0, 256, (BS, T))

# Define a raw loss function that takes model + inputs
def loss_fn():
    h = model.body(x, None)
    logits = model.tied_logits(h[:, -1, :])
    loss = F.cross_entropy(logits, t[:, -1])
    return loss

# Compile it
print("Compiling loss_fn with max-autotune...")
compiled_loss = torch.compile(loss_fn, mode="max-autotune")

# Warmup
result = compiled_loss()
result.backward()
del result

# Now inspect the compiled function
print("\n=== Inspecting compiled function ===")
print(f"Type: {type(compiled_loss)}")

# Try to get the underlying graph
# torch.compile returns a CompiledFunction or similar
# We need to find the FX graph that was captured

# Method: use torch._dynamo.explain
import torch._dynamo as dynamo
from functools import wraps

# Hook into the compilation process by patching _export_to_torch_fx
original_export = None
graphs_captured = []

def capture_export(gm, example_inputs):
    """Capture the FX graph before compilation."""
    graphs_captured.append({
        'gm': gm,
        'nodes': list(gm.graph.nodes),
        'aten_ops': [],
    })
    g = graphs_captured[-1]
    for node in g['nodes']:
        if node.op == 'call_function':
            name = node.target.__name__ if hasattr(node.target, '__name__') else str(node.target)
            g['aten_ops'].append(name)
    print(f"\nCaptured graph: {len(g['nodes'])} nodes, {len(g['aten_ops'])} aten ops")
    return gm

# Patch torch._dynamo.export
if hasattr(dynamo, 'export'):
    original_export = dynamo.export
    dynamo.export = capture_export
    print("Patched dynamo.export")

# Recompile
print("\nRecompiling to capture graph...")
compiled_loss2 = torch.compile(loss_fn, mode="max-autotune")
result = compiled_loss2()
result.backward()
del result

# Restore
if original_export is not None:
    dynamo.export = original_export

print(f"\n=== Graphs captured: {len(graphs_captured)} ===")

for i, g in enumerate(graphs_captured):
    print(f"\n--- Graph {i}: {len(g['nodes'])} nodes ---")
    # Count ops by type
    op_counts = {}
    for op in g['aten_ops']:
        op_counts[op] = op_counts.get(op, 0) + 1
    ops_sorted = sorted(op_counts.items(), key=lambda x: -x[1])
    for op, count in ops_sorted[:20]:
        print(f"  {op}: {count}")

# If no graphs captured, try a different approach
if not graphs_captured:
    print("\n=== No graphs captured. Trying torch._dynamo.explain ===")
    from torch._dynamo.explain import explain
    
    # Need to wrap in a function that takes tensors as args
    def loss_fn_args(x, t):
        h = model.body(x, None)
        logits = model.tied_logits(h[:, -1, :])
        loss = F.cross_entropy(logits, t[:, -1])
        return loss
    
    try:
        result = explain(loss_fn_args, x, t)
        print(f"explain result type: {type(result)}")
        print(f"explain result: {result}")
    except Exception as e:
        print(f"explain() failed: {type(e).__name__}: {e}")
