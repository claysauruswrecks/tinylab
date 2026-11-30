#!/usr/bin/env python3
"""Check Inductor fusion using TORCH_LOGS.

TORCH_LOGS=+output_code,+recompile will print the generated code and
graph structure to stdout, showing whether matmuls are fused.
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

print("Compiling with TORCH_LOGS enabled...")
compiled_loss = torch.compile(loss_fn, mode="max-autotune")

# Run once to trigger compilation
result = compiled_loss(x, t)
result.backward()
del result

print("\n=== Analysis ===")
print("Check the output above for:")
print("1. 'graph_break' lines — show where Dynamo broke the graph")
print("2. Generated code — look for 'aten::bmm' calls (unfused) vs 'mm' with concatenated weights (fused)")
print("3. AUTOTUNE entries — show which ops are compiled separately")
