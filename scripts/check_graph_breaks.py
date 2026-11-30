#!/usr/bin/env python3
"""Check Inductor fusion by capturing the FX graph directly.

Hooks into torch._dynamo to capture the graph before it's compiled.
This shows us exactly which aten ops are in the graph and whether
there are graph breaks (which would mean ops are NOT fused together).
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

# Hook to capture FX graphs
captured_graphs = []

def hook_compile_fx(gm, example_inputs):
    """Called by torch._dynamo for each compiled graph."""
    nodes = list(gm.graph.nodes)
    aten_ops = []
    for node in nodes:
        if node.op == 'call_function':
            name = node.target.__name__ if hasattr(node.target, '__name__') else str(node.target)
            aten_ops.append(name)
    captured_graphs.append({
        'num_nodes': len(nodes),
        'aten_ops': aten_ops,
        'op_counts': {},
    })
    # Count ops
    gc = captured_graphs[-1]
    for op in aten_ops:
        gc['op_counts'][op] = gc['op_counts'].get(op, 0) + 1
    return gm

# Patch torch._dynamo.optimize to capture graphs
import torch._dynamo as dynamo
orig_optimize = dynamo.optimize

def tracing_optimize(gm, example_inputs):
    return hook_compile_fx(gm, example_inputs)

dynamo.optimize = tracing_optimize

print("Building model with tracing...")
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

# Warmup compilation (smaller)
BS, T = 2, 1024
x = torch.randint(0, 256, (BS, T))
t = torch.randint(0, 256, (BS, T))
loss = model.compiled_loss(x, t, None)
loss.backward()
del loss, x, t

print(f"\nCaptured {len(captured_graphs)} graphs during compilation.")

# Now compile a larger graph to see the steady-state
print("\nCompiling steady-state graph (BS=4, seq=16K)...")
BS, T = 4, 16384
x = torch.randint(0, 256, (BS, T))
t = torch.randint(0, 256, (BS, T))
loss = model.compiled_loss(x, t, None)
loss.backward()
del loss, x, t

print(f"\nTotal graphs captured: {len(captured_graphs)}")

# Analyze each graph
for i, g in enumerate(captured_graphs):
    print(f"\n--- Graph {i}: {g['num_nodes']} nodes ---")
    # Show top ops
    ops = sorted(g['op_counts'].items(), key=lambda x: -x[1])
    for op, count in ops[:20]:
        print(f"  {op}: {count}")

# Check for graph breaks by looking at the number of graphs
# Each compiled region = 1 graph. If we see multiple graphs for what
# should be one forward+backward pass, there are graph breaks.
print(f"\n=== Graph Break Analysis ===")
print(f"Total graphs compiled: {len(captured_graphs)}")
print(f"Graph sizes: {[g['num_nodes'] for g in captured_graphs]}")

# The compiled_loss function should produce ONE compiled graph for the
# forward+backward. If we see more than 2-3 graphs, there are graph breaks.
# Graph breaks happen when Dynamo can't trace through the code (e.g.,
# Python control flow, unsupported ops, etc.)
