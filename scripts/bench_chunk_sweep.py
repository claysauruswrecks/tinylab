"""Sweep SSD chunk sizes to find compute-bound sweet spot.

Sweeps logo_local_chunk_size and logo_global_chunk_size independently.
Small chunks starve compute with dispatch/memory overhead; large chunks
waste memory and increase O(T*C*d) work.

sequence_length is fixed at 16384 (training target).
"""
import os
os.environ["OMP_NUM_THREADS"] = "12"
os.environ["MKL_NUM_THREADS"] = "12"
os.environ["OPENBLAS_NUM_THREADS"] = "12"

import time
import json
import torch
from tinylab.config import Config, ModelConfig, DataConfig, TrainConfig
from tinylab.train.models import build_model
from tinylab.model.swa import swa_mask

# Diagonal sweep: local == global (common case)
CHUNKS = [32, 64, 128, 256, 512]
SEQ_LEN = 16384

results = []

print("=== Diagonal sweep (local == global) at seq_len=16384 ===")
for c in CHUNKS:
    if c > SEQ_LEN // 2:
        continue

        model_cfg = ModelConfig(
            d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
            d_ff=128, window=128, rms_eps=1e-6, rope_base=262144, vocab_size=256,
            logo=True, logo_local_mode="ssd", logo_local_window=None,
            logo_local_chunk_size=c, logo_global_window=None,
            logo_global_chunk_size=c,
            mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
            act="relu2",
        )
        cfg = Config(
            model=model_cfg,
            data=DataConfig(batch_size=2, sequence_length=SEQ_LEN, tokenizer="unicode"),
            train=TrainConfig(seed=42),
        )
        model = build_model(cfg, "composition", n_rounds=2, re_inject=True, logo=True,
                            logo_pool_ratio=4, logo_local_mode="ssd",
                            logo_local_window=None, logo_local_chunk_size=c,
                            logo_global_window=None, logo_global_chunk_size=c)
        model = model.cpu()
        model.train()
        model.enable_compile(mode="default")

        idx = torch.randint(0, 256, (2, SEQ_LEN))
        tgt = torch.randint(0, 256, (2, SEQ_LEN))
        mask = swa_mask(model_cfg, device="cpu")

        # Warmup
        for _ in range(3):
            loss = model.full_loss(idx, tgt, mask)
            loss.backward()
            for p in model.parameters():
                if p.grad is not None:
                    p.grad.zero_()

        # Benchmark (5 iterations, take median)
        times = []
        for _ in range(5):
            t0 = time.perf_counter()
            loss = model.full_loss(idx, tgt, mask)
            loss.backward()
            for p in model.parameters():
                if p.grad is not None:
                    p.grad.zero_()
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)

        times.sort()
        median = times[len(times) // 2]
        tok_s = 2 * SEQ_LEN / (median / 1000)

        result = {
            "local_chunk": local_c,
            "global_chunk": global_c,
            "seq_len": SEQ_LEN,
            "median_ms": round(median, 1),
            "tok_s": round(tok_s, 0),
            "best_ms": round(times[0], 1),
            "worst_ms": round(times[-1], 1),
        }
        results.append(result)
        print(f"  local={local_c:4d} global={global_c:4d} median={tok_s:8.0f} tok/s "
              f"best={times[0]:7.1f}ms worst={times[-1]:7.1f}ms")

# Save results
with open("scripts/chunk_sweep_results.json", "w") as f:
    json.dump(results, f, indent=2)
print(f"\nSaved {len(results)} results to scripts/chunk_sweep_results.json")

# Print summary: best config
print("\n=== Best configs ===")
# Best overall
best_overall = max(results, key=lambda r: r["tok_s"])
print(f"  Overall best: local={best_overall['local_chunk']} global={best_overall['global_chunk']} "
      f"tok/s={best_overall['tok_s']:,.0f}")

# Best for each local chunk (across global chunks)
by_local = {}
for r in results:
    lc = r["local_chunk"]
    if lc not in by_local or r["tok_s"] > by_local[lc]["tok_s"]:
        by_local[lc] = r
print("\n  Best global chunk per local chunk:")
for lc in sorted(by_local):
    r = by_local[lc]
    print(f"    local={lc}: global={r['global_chunk']} tok/s={r['tok_s']:,.0f}")

# Best for each global chunk (across local chunks)
by_global = {}
for r in results:
    gc = r["global_chunk"]
    if gc not in by_global or r["tok_s"] > by_global[gc]["tok_s"]:
        by_global[gc] = r
print("\n  Best local chunk per global chunk:")
for gc in sorted(by_global):
    r = by_global[gc]
    print(f"    global={gc}: local={r['local_chunk']} tok/s={r['tok_s']:,.0f}")
