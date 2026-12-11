"""Sweep SSD/attention layer params to find fastest config at 16k->128k seq_len.

Sweeps these independent parameters:
  - chunk_size: SSD intra-chunk attention size C. Affects O(T*C*d) compute and O(T*N^2) state.
  - window: SWA sliding window size for mixer blocks. Affects O(T*window*d) compute.
  - n_state: SSM state dimension per head. Affects O(T*n_state^2) inter-chunk scan.
  - logo_local_chunk_size: Chunk size for local SSD branch (LoGoAttention layers 1-4).
  - logo_global_chunk_size: Chunk size for global SSD branch (LoGoAttention layer 0 + re-inject).

Strategy:
  Phase 1: Sweep chunk_size and window independently (keep n_state=32, local/global=128).
  Phase 2: Sweep n_state (keep best chunk_size, window).
  Phase 3: Sweep local/global chunk sizes independently (keep best others).

sequence_length defaults to 16384 but can be overridden.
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

SEQ_LEN = int(os.environ.get("SEQ_LEN", "16384"))
BATCH_SIZE = int(os.environ.get("BATCH_SIZE", "2"))
N_RUNS = int(os.environ.get("N_RUNS", "5"))
WARMUP = int(os.environ.get("WARMUP", "3"))


def build_and_bench(model_cfg, n_rounds=2, re_inject=True, logo=True,
                    logo_pool_ratio=4, logo_local_mode="ssd",
                    logo_local_window=None, logo_local_chunk_size=128,
                    logo_global_window=None, logo_global_chunk_size=128):
    """Build model, compile, warmup, benchmark. Returns (median_ms, tok_s)."""
    cfg = Config(
        model=model_cfg,
        data=DataConfig(batch_size=BATCH_SIZE, sequence_length=SEQ_LEN, tokenizer="unicode"),
        train=TrainConfig(seed=42),
    )
    model = build_model(
        cfg, "composition", n_rounds=n_rounds, re_inject=re_inject, logo=logo,
        logo_pool_ratio=logo_pool_ratio, logo_local_mode=logo_local_mode,
        logo_local_window=logo_local_window, logo_local_chunk_size=logo_local_chunk_size,
        logo_global_window=logo_global_window, logo_global_chunk_size=logo_global_chunk_size,
    )
    model = model.cpu()
    model.train()
    model.enable_compile(mode="default")

    idx = torch.randint(0, 256, (BATCH_SIZE, SEQ_LEN))
    tgt = torch.randint(0, 256, (BATCH_SIZE, SEQ_LEN))
    mask = swa_mask(model_cfg, device="cpu")

    # Warmup
    for _ in range(WARMUP):
        loss = model.full_loss(idx, tgt, mask)
        loss.backward()
        for p in model.parameters():
            if p.grad is not None:
                p.grad.zero_()

    # Benchmark
    times = []
    for _ in range(N_RUNS):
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
    tok_s = BATCH_SIZE * SEQ_LEN / (median / 1000)
    return median, tok_s


def print_results(results):
    """Print results as a sorted table."""
    print(f"\n{'chunk':>6} {'window':>7} {'n_state':>8} {'local_c':>8} {'global_c':>8} {'median_ms':>11} {'tok_s':>9} {'mem':>8}")
    print("-" * 75)
    for r in sorted(results, key=lambda x: x["tok_s"], reverse=True):
        print(f"{r['chunk']:>6} {r['window']:>7} {r['n_state']:>8} {r['local_c']:>8} {r['global_c']:>8} {r['median_ms']:>11.1f} {r['tok_s']:>9.0f} {r['mem_gb']:>8.2f}")


def run_sweep():
    results = []

    # =========================================================
    # Phase 1: Sweep chunk_size and window independently
    # =========================================================
    print("\n=== Phase 1: chunk_size and window sweep ===")
    print(f"seq_len={SEQ_LEN}, batch={BATCH_SIZE}, n_runs={N_RUNS}")
    print(f"Fixed: n_state=32, local_chunk=128, global_chunk=128")

    chunk_sizes = [32, 64, 128, 256]
    windows = [32, 64, 128, 256]

    for cs in chunk_sizes:
        for w in windows:
            if cs > SEQ_LEN // 2 or w > SEQ_LEN // 2:
                continue

            model_cfg = ModelConfig(
                d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
                d_ff=128, window=w, rms_eps=1e-6, rope_base=262144, vocab_size=256,
                logo=True, logo_local_mode="ssd", logo_local_window=None,
                logo_local_chunk_size=128, logo_global_window=None,
                logo_global_chunk_size=128,
                mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
                act="relu2",
            )
            median, tok_s = build_and_bench(model_cfg)

            # Estimate memory: params ~50MB, activations scale with T*C*d
            mem_gb = 0.05 + (BATCH_SIZE * SEQ_LEN * cs * 256 * 4 / 1e9)  # rough estimate

            r = {
                "chunk": cs,
                "window": w,
                "n_state": 32,
                "local_c": 128,
                "global_c": 128,
                "median_ms": round(median, 1),
                "tok_s": round(tok_s, 0),
                "mem_gb": round(mem_gb, 2),
            }
            results.append(r)
            print(f"  chunk={cs:>4}  window={w:>4}  ->  median={median:>7.1f}ms  tok_s={tok_s:>8.0f}")

    # =========================================================
    # Phase 2: Sweep n_state (keep best from Phase 1)
    # =========================================================
    best_phase1 = max(results, key=lambda x: x["tok_s"])
    print(f"\n=== Phase 2: n_state sweep (best from Phase 1: chunk={best_phase1['chunk']}, window={best_phase1['window']}) ===")

    n_states = [16, 32, 64, 128]
    for ns in n_states:
        model_cfg = ModelConfig(
            d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
            d_ff=128, window=best_phase1["window"], rms_eps=1e-6, rope_base=262144, vocab_size=256,
            logo=True, logo_local_mode="ssd", logo_local_window=None,
            logo_local_chunk_size=128, logo_global_window=None,
            logo_global_chunk_size=128,
            mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
            act="relu2",
        )
        median, tok_s = build_and_bench(model_cfg)

        mem_gb = 0.05 + (BATCH_SIZE * SEQ_LEN * ns * 64 * 4 / 1e9)

        r = {
            "chunk": best_phase1["chunk"],
            "window": best_phase1["window"],
            "n_state": ns,
            "local_c": 128,
            "global_c": 128,
            "median_ms": round(median, 1),
            "tok_s": round(tok_s, 0),
            "mem_gb": round(mem_gb, 2),
        }
        results.append(r)
        print(f"  n_state={ns:>3}  ->  median={median:>7.1f}ms  tok_s={tok_s:>8.0f}")

    # =========================================================
    # Phase 3: Sweep local/global chunk sizes independently
    # =========================================================
    best_phase2 = max(results, key=lambda x: x["tok_s"])
    print(f"\n=== Phase 3: local/global chunk sweep (best from Phase 2: n_state={best_phase2['n_state']}, window={best_phase2['window']}) ===")

    local_chunks = [32, 64, 128, 256]
    global_chunks = [32, 64, 128, 256]

    for lc in local_chunks:
        for gc in global_chunks:
            if lc > SEQ_LEN // 2 or gc > SEQ_LEN // 2:
                continue

            model_cfg = ModelConfig(
                d_model=256, n_layers=5, n_rounds=2, d_head=64, kv_heads=1, q_heads=2,
                d_ff=128, window=best_phase2["window"], rms_eps=1e-6, rope_base=262144, vocab_size=256,
                logo=True, logo_local_mode="ssd", logo_local_window=None,
                logo_local_chunk_size=lc, logo_global_window=None,
                logo_global_chunk_size=gc,
                mamba3_mimo_rank=2, mamba3_trapezoidal=True, mamba3_bc_norm=True,
                act="relu2",
            )
            median, tok_s = build_and_bench(
                model_cfg, logo_local_chunk_size=lc, logo_global_chunk_size=gc
            )

            mem_gb = 0.05 + (BATCH_SIZE * SEQ_LEN * max(lc, gc) * 256 * 4 / 1e9)

            r = {
                "chunk": best_phase2["chunk"],
                "window": best_phase2["window"],
                "n_state": best_phase2["n_state"],
                "local_c": lc,
                "global_c": gc,
                "median_ms": round(median, 1),
                "tok_s": round(tok_s, 0),
                "mem_gb": round(mem_gb, 2),
            }
            results.append(r)
            print(f"  local_c={lc:>4}  global_c={gc:>4}  ->  median={median:>7.1f}ms  tok_s={tok_s:>8.0f}")

    # =========================================================
    # Print final results
    # =========================================================
    print_results(results)

    # Save to JSON
    out = {
        "seq_len": SEQ_LEN,
        "batch_size": BATCH_SIZE,
        "n_runs": N_RUNS,
        "results": results,
        "best": max(results, key=lambda x: x["tok_s"]),
    }
    with open("results_ssd_params.json", "w") as f:
        json.dump(out, f, indent=2)
    print(f"\nSaved results to results_ssd_params.json")


if __name__ == "__main__":
    run_sweep()
