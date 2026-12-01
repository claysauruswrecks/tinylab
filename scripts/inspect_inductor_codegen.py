#!/usr/bin/env python3
"""Inspect what Inductor actually generates for our model.

Sets TORCHINDUCTOR_DUMP_KERNEL=1 to print each generated kernel to stdout,
and TORCHINDUCTOR_CODEGEN_DEBUG=1 to see the kernel source.

This tells us whether bmm+mul+add are fused into one kernel or separate.
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"
os.environ["TORCHINDUCTOR_VECTORIZE"] = "1"
os.environ["TORCHINDUCTOR_FREEZING"] = "1"
os.environ["TORCHINDUCTOR_MAX_AUTOTUNE_GEMM_BACKENDS"] = "CPP"
os.environ["TORCHINDUCTOR_DUMP_KERNEL"] = "1"
os.environ["TORCHINDUCTOR_FX_GRAPH_DEBUG"] = "1"

import torch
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
    model.enable_compile(mode="max-autotune")
    return model


print("Building compiled model...")
model = make_compiled_model()

print("\nFirst forward+backward (triggers compilation)...\n")
x = torch.randint(0, 256, (4, 16384))
t = torch.randint(0, 256, (4, 16384))
loss = model.compiled_loss(x, t, None)
loss.backward()

print("\nDone. Check stdout above for generated kernels.")
print("Each 'KERNEL:' line shows a generated kernel with its source.")
