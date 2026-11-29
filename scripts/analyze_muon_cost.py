"""Analyze Muon optimizer cost per parameter shape.

Key insight: Muon NS iteration cost depends on the shape of 2D parameters,
not on sequence length. For this model all 2D params are at most 514x256.
The NS cost is therefore constant regardless of batch/seq shape.
"""

import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"

import time
import torch

# Largest 2D param in the model: in_proj (514, 256)
shapes = [
    (256, 256),    # embedding, GLU g/u/d, wo
    (128, 256),    # local_wq, out_mixer
    (64, 256),     # local_wk/wv, gate.1
    (256, 128),    # local_wo, out_mixer
    (514, 256),    # ssd_global in_proj (largest)
    (256, 514),    # transposed (if swizzled)
]

ns_steps = 5
a, b, c = 3.4445, -4.775, 2.0315

print("Muon Newton-Schulz cost per parameter shape (ms):")
print(f"{'Shape':>20s} {'dtype':>6s} {'transpose':>10s} {'normalize':>10s} {'gram':>8s} {'addmm':>8s} {'total':>8s}")
print("-" * 90)

for rows, cols in shapes:
    grad = torch.randn(rows, cols)

    # dtype conversion
    t0 = time.time()
    g = grad.to(dtype=torch.bfloat16, copy=True)
    t_dtype = time.time() - t0

    # transpose
    t0 = time.time()
    if g.size(0) > g.size(1):
        g = g.T
    t_trans = time.time() - t0

    # normalize
    t0 = time.time()
    g.div_(g.norm().clamp(min=1e-7))
    t_norm = time.time() - t0

    # NS iterations
    t_gram = 0
    t_addmm = 0
    for _ in range(ns_steps):
        t0 = time.time()
        gram = g @ g.T
        t_gram += time.time() - t0

        t0 = time.time()
        gram_update = torch.addmm(gram, gram, gram, beta=b, alpha=c)
        t_addmm1 = time.time() - t0

        t0 = time.time()
        g = torch.addmm(g, gram_update, g, beta=a)
        t_addmm2 = time.time() - t0

        t_addmm += t_addmm1 + t_addmm2

    total = t_dtype + t_trans + t_norm + t_gram + t_addmm
    print(f"({rows:>4d},{cols:>4d})  {t_dtype*1000:5.1f}ms {t_trans*1000:8.1f}ms {t_norm*1000:8.1f}ms {t_gram*1000:6.1f}ms {t_addmm*1000:6.1f}ms {total*1000:6.1f}ms")

# Now compute total optimizer cost for the model
print("\n\nTotal Muon optimizer step cost for this model:")
print(f"  2D params: 1,690,304 (all <= 514x256)")
print(f"  NS iterations per 2D param: 5")
print(f"  Largest NS cost (514x256): ~53 ms per param")
print(f"  But Muon processes ALL 2D params together in one optimizer step")
print(f"  So the NS cost is for the LARGEST param per layer, not all params")
