#!/usr/bin/env python3
"""Quick profiler for BS=4, seq=16K only — tests record_function labels."""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"

import time
import torch
import torch.nn.functional as F
from torch.profiler import profile, record_function, ProfilerActivity
from tinylab.config import Config
from tinylab.train.models import build_model

config = Config()
cfg = {"type":"composition","d_model":256,"n_layers":5,"window":128,"d_head":64,
       "q_heads":2,"kv_heads":1,"d_ff":256,"act":"relu2","vocab_size":256,
       "rms_eps":1e-6,"logo":True,"logo_local_mode":"ssd","logo_window":32,
       "chunk_size":512,"n_rounds":2,"n_experts":2,"rope_base":262144.0,
       "logit_bias":"none"}
for attr, val in cfg.items():
    object.__setattr__(config.model, attr, val)

device = torch.device("cpu")
model = build_model(config, "composition", n_rounds=2, n_experts=2, logo=True, logo_local_mode="ssd")
model = model.to(device)
for p in model.parameters():
    p.requires_grad = True
model.enable_compile(mode="max-autotune")
print(f"Params: {sum(p.numel() for p in model.parameters()):,}")

BS, T = 4, 16384
wi = torch.randint(0, 256, (BS, T), device=device)
wt = torch.randint(0, 256, (BS, T), device=device)
loss = model.compiled_loss(wi, wt, None)
loss.backward()
del loss, wi, wt
print("Warmup done")

# Patch for record_function
from tinylab.model.logo_attention import LoGoAttention

orig_block = model.blocks[0].__class__.forward
def rec_block(self, x, mask, doc=None, aux=None, nope_log_a=362.0):
    with record_function("Block.norm1"):
        h = self.n1(x)
    with record_function("Block.mixer"):
        mx = self.mixer(h, mask, doc)
        x = x + mx
    with record_function("Block.norm2"):
        h2 = self.n2(x)
    with record_function("Block.mlp"):
        if self.mlp is not None:
            out = self.mlp(h2)
        elif self.g is not None and hasattr(self.g, "w_gu"):
            out = self.g(h2)
        else:
            out = self.d(F.silu(self.g(h2)) * self.u(h2))
    return out
for b in model.blocks:
    b.__class__.forward = rec_block

orig_attn = LoGoAttention.forward
def rec_attn(self, x, mask, doc=None):
    with record_function("LoGo.local"):
        if self.logo_local_mode == "ssd":
            local_out = self._ssd_local_forward(x)
        else:
            local_out = self._swa_forward(x, mask, x)
    with record_function("LoGo.global"):
        global_out = self._ssd_forward(x)
    with record_function("LoGo.context_norm"):
        B, T_, _ = local_out.shape
        if self.d_model == self.q_heads * self.d_head:
            ln = local_out.view(B, T_, self.q_heads, self.d_head)
            gn = global_out.view(B, T_, self.q_heads, self.d_head)
            lr = ln.pow(2).mean(-1, keepdim=True).add(self.ctx_norm_eps).rsqrt()
            ln = ln * lr * self.ctx_norm_local[None, None, :, None]
            gr = gn.pow(2).mean(-1, keepdim=True).add(self.ctx_norm_eps).rsqrt()
            gn = gn * gr * self.ctx_norm_global[None, None, :, None]
            local_out = ln.view(B, T_, self.q_heads * self.d_head)
            global_out = gn.view(B, T_, self.q_heads * self.d_head)
    with record_function("LoGo.gate"):
        gate_val = torch.sigmoid(self.gate(x))
    with record_function("LoGo.blend"):
        out = (1.0 - gate_val) * local_out + gate_val * global_out
    with record_function("LoGo.residual"):
        return x + out
LoGoAttention.forward = rec_attn

orig_body = model.__class__.body
def rec_body(self, x, kv_caches):
    with record_function("CompositionModel.body"):
        return orig_body(self, x, kv_caches)
model.__class__.body = rec_body

orig_logits = model.__class__.tied_logits
def rec_logits(self, h):
    with record_function("CompositionModel.tied_logits"):
        return orig_logits(self, h)
model.__class__.tied_logits = rec_logits

x = torch.randint(0, 256, (BS, T), device=device)
t = torch.randint(0, 256, (BS, T), device=device)

t0 = time.time()
with profile(activities=[ProfilerActivity.CPU], record_shapes=True, with_stack=True) as prof:
    h = model.body(x, None)
    logits = model.tied_logits(h[:, -1, :])
    loss = F.cross_entropy(logits, t[:, -1])
    loss.backward()
elapsed = time.time() - t0
print(f"Profiled step: {elapsed*1000:.0f} ms")

label_times = {}
aten_times = {}
for event in prof.key_averages(group_by_input_shape=True):
    key = event.key
    if ":" not in key and not key.startswith("aten::"):
        label_times[key] = label_times.get(key, 0) + event.self_cpu_time_total
    else:
        aten_times[key] = aten_times.get(key, 0) + event.self_cpu_time_total

total_events = len(list(prof.key_averages()))
print(f"\nEvents: {total_events}")

print("\n--- Record Function Labels ---")
total_labels = sum(label_times.values())
for label, ms in sorted(label_times.items(), key=lambda x: -x[1]):
    pct = ms / total_labels * 100
    print(f"  {label:40s} {ms/1e6:10.3f} ms  {pct:5.1f}%")

print("\n--- ATen Kernels (top 15) ---")
total_aten = sum(aten_times.values())
for key, ms in sorted(aten_times.items(), key=lambda x: -x[1])[:15]:
    pct = ms / total_aten * 100
    print(f"  {key:55s} {ms/1e6:10.3f} ms  {pct:5.1f}%")

prof.export_chrome_trace("/Users/couchetard/.hermes/cache/scratch/trace_bs4_seq16k.json")
print("\nTrace saved: trace_bs4_seq16k.json")

# Restore
LoGoAttention.forward = orig_attn
model.__class__.body = orig_body
model.__class__.tied_logits = orig_logits
for b in model.blocks:
    b.__class__.forward = orig_block
