#!/usr/bin/env python3
"""Inspect torch.compile fusion directly via API.

Uses torch._dynamo.explain() and inspecting the FX graph to see
what operations are present. Then checks the compiled graph
for graph breaks and individual operations.
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"

import torch
import torch.nn.functional as F
import re
from torch._dynamo.explain import explain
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

# Use a small graph for faster compilation
BS, T = 2, 1024
x = torch.randint(0, 256, (BS, T))
t = torch.randint(0, 256, (BS, T))

# Compile the loss function directly
def compiled_loss_fn(x, t):
    loss = model.compiled_loss(x, t, None)
    return loss

# Get the compiled function
compiled_fn = model.compiled_loss
print(f"compiled_loss type: {type(compiled_fn)}")

# Try to access the underlying compiled graphs
# torch.compile wraps the function; we need to look at the graph
# The CompiledFunction has _compiler_fn which is the actual compiled code

# Method: use torch._dynamo.optimize to get graph info
from torch._dynamo.utils import count_calls

# Check how many graph breaks exist
def count_graph_breaks():
    """Count graph breaks by examining the compiled graph."""
    import torch._dynamo as dynamo
    from torch._dynamo.convert_frame import convert_frame
    
    # Monkey-patch to count graph breaks
    breaks = []
    orig_optimize = dynamo.optimize
    
    def tracing_optimize(gm, example_inputs):
        print(f"\n=== Graph captured ===")
        print(f"Graph nodes: {len(list(gm.graph.nodes))}")
        
        # Count aten ops
        aten_ops = []
        for node in gm.graph.nodes:
            if node.op == 'call_function':
                name = node.target.__name__ if hasattr(node.target, '__name__') else str(node.target)
                aten_ops.append(name)
        
        print(f"\nATen ops in graph:")
        for op in sorted(set(aten_ops)):
            count = aten_ops.count(op)
            print(f"  {op}: {count}")
        
        # Check for graph breaks (these appear as control flow)
        control_flow = [n for n in gm.graph.nodes if n.op in ('call_module', 'call_method')]
        print(f"\nCall modules/methods: {len(control_flow)}")
        
        return gm
    
    return tracing_optimize

# Compile with tracing to see the graph
print("\n=== Compiling with graph inspection ===")

# Use torch._dynamo.explain to see what happens
print("\n--- Using torch._dynamo.explain ---")
try:
    result = explain(compiled_loss_fn, x, t)
    print(f"Explain result: {result}")
except Exception as e:
    print(f"explain() failed: {e}")

# Method 2: Look at the CompiledFunction internals
print("\n--- Inspecting CompiledFunction internals ---")
if hasattr(compiled_fn, '_compiler_fn'):
    cf = compiled_fn._compiler_fn
    print(f"compiler_fn type: {type(cf)}")
    if hasattr(cf, 'graph'):
        print(f"Graph nodes: {len(list(cf.graph.nodes))}")
        for node in cf.graph.nodes:
            if node.op == 'call_function':
                name = node.target.__name__ if hasattr(node.target, '__name__') else str(node.target)
                print(f"  {node.op}: {name} -> {node.target}")
    else:
        print("No .graph attribute")
else:
    print("No _compiler_fn attribute")
    print(f"Available attributes: {[a for a in dir(compiled_fn) if not a.startswith('__')]}")

# Method 3: Warmup and check the graph
print("\n--- Warmup compilation ---")
loss = compiled_loss_fn(x, t)
loss.backward()
del loss

# Check if we can access the compiled graph after warmup
if hasattr(compiled_fn, '_compiler_fn'):
    cf = compiled_fn._compiler_fn
    if hasattr(cf, 'graph'):
        print(f"Post-warmup graph nodes: {len(list(cf.graph.nodes))}")
        aten_ops = []
        for node in cf.graph.nodes:
            if node.op == 'call_function':
                name = node.target.__name__ if hasattr(node.target, '__name__') else str(node.target)
                aten_ops.append(name)
        print(f"\nATen ops (top 15):")
        for op, count in sorted(set([(op, aten_ops.count(op)) for op in aten_ops]), key=lambda x: -x[1])[:15]:
            print(f"  {op}: {count}")
    else:
        # Try to find the graph in other attributes
        for attr in ['fwd_graph', 'bwd_graph', '_graph', '__dict__']:
            val = getattr(cf, attr, None)
            if val is not None:
                print(f"cf.{attr}: {type(val)}")

print("\n--- Checking for graph break markers ---")
# Look for dynamo guards
import torch._dynamo as dynamo
if hasattr(dynamo, 'list_graph_breaks'):
    try:
        breaks = dynamo.list_graph_breaks()
        print(f"Graph breaks: {breaks}")
    except Exception as e:
        print(f"list_graph_breaks failed: {e}")
else:
    print("list_graph_breaks not available")
