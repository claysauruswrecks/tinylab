"""Profile re_inject path to find the 10x slowdown source."""
import torch
import time
from tinylab.config import Config
from tinylab.train.models import build_model

B, T = 4, 16384
repeats = 5

def make_config(re_inject):
    return Config(
        model={
            "d_model": 256, "n_layers": 5, "q_heads": 2, "d_head": 64,
            "logo": True, "logo_local_mode": "ssd",
            "re_inject": re_inject, "chunk_size": 64,
            "n_rounds": 2, "window": 64, "vocab_size": 256,
            "rms_eps": 1e-6, "rope_base": 262144,
            "mamba3_mimo_rank": 2, "mamba3_trapezoidal": True, "mamba3_bc_norm": True,
        },
        data={"sequence_length": T, "batch_size": B},
    )

# Build with re_inject=True
model = build_model(make_config(True), "composition", sample_softmax=0, n_negatives=0)
model.eval()

x = torch.randint(0, 256, (B, T))
mask = torch.zeros(B, 1, T, T)

# Warmup
_ = model(x, mask)

# Profile with re_inject=True
times_reinject = []
for _ in range(repeats):
    t0 = time.perf_counter()
    _ = model(x, mask)
    t1 = time.perf_counter()
    times_reinject.append(t1 - t0)

# Build with re_inject=False
model2 = build_model(make_config(False), "composition", sample_softmax=0, n_negatives=0)
model2.eval()

# Warmup
_ = model2(x, mask)

# Profile with re_inject=False
times_no_reinject = []
for _ in range(repeats):
    t0 = time.perf_counter()
    _ = model2(x, mask)
    t1 = time.perf_counter()
    times_no_reinject.append(t1 - t0)

print(f"=== Timing ({repeats} iterations, B={B}, T={T}) ===")
print(f"re_inject=True:  mean={sum(times_reinject)/len(times_reinject):.4f}s  std={torch.tensor(times_reinject).std().item():.4f}s")
print(f"re_inject=False: mean={sum(times_no_reinject)/len(times_no_reinject):.4f}s  std={torch.tensor(times_no_reinject).std().item():.4f}s")
print(f"Ratio: {(sum(times_reinject)/len(times_reinject)) / (sum(times_no_reinject)/len(times_no_reinject)):.1f}x")

# Now profile the reinject step in isolation
print(f"\n=== Isolated reinject step profiling ===")

comp = model
with torch.no_grad():
    # Forward through layer0
    layer0_out = comp.blocks[0](x, mask, None)
    if isinstance(layer0_out, tuple):
        layer0_out = layer0_out[0]

    # Forward through looped blocks (round 1)
    x_round1 = x
    for block in comp.blocks[1:]:
        block_out = block(x_round1, mask, None)
        if isinstance(block_out, tuple):
            block_out = block_out[0]
        x_round1 = x_round1 * comp.alpha + block_out
        x_round1 = x_round1 / (x_round1.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()

    # Time reinject step
    reinject_start = time.perf_counter()
    reinject_out = comp._global_ssd._chunkwise_cross_forward(layer0_out, x_round1)
    reinject_time = time.perf_counter() - reinject_start

    # Time the full forward
    full_start = time.perf_counter()
    out_full = model(x)
    full_time = time.perf_counter() - full_start

    print(f"Full forward:     {full_time:.4f}s")
    print(f"Reinject step:    {reinject_time:.4f}s")
    print(f"Reinject is {reinject_time/full_time*100:.1f}% of total forward")

# Profile _chunkwise_cross_forward at different sequence lengths
print(f"\n=== _chunkwise_cross_forward scaling with T ===")
for test_T in [1024, 2048, 4096, 8192, 16384]:
    x_t = torch.randn(4, test_T, 256)
    y_t = torch.randn(4, test_T, 256)
    
    # Warmup
    _ = comp._global_ssd._chunkwise_cross_forward(x_t, y_t)
    
    times = []
    for _ in range(10):
        t0 = time.perf_counter()
        _ = comp._global_ssd._chunkwise_cross_forward(x_t, y_t)
        t1 = time.perf_counter()
        times.append(t1 - t0)
    
    print(f"  T={test_T:6d}: mean={sum(times)/len(times)*1000:.1f}ms  std={torch.tensor(times).std().item()*1000:.1f}ms")
