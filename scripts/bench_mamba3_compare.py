#!/usr/bin/env python3
"""Compare inference throughput: Mamba-3 vs non-Mamba-3 at 16k seq_len."""
import os
os.environ.setdefault("OMP_NUM_THREADS", "12")
os.environ.setdefault("MKL_NUM_THREADS", "12")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "12")

import sys, time, torch

def load_and_build(ckpt_path, extra_kwargs=None):
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    config = ckpt["config"]
    config_model = config["model"]
    config_data = config["data"]
    
    from tinylab.config import Config
    cfg = Config()
    for k, v in config_model.items():
        try:
            object.__setattr__(cfg.model, k, v)
        except Exception:
            pass
    for k, v in config_data.items():
        try:
            object.__setattr__(cfg.data, k, v)
        except Exception:
            pass
    
    from tinylab.train import build_model
    kwargs = dict(extra_kwargs) if extra_kwargs else {}
    # Pass n_rounds from config — build_model defaults to 3 if not specified
    if "n_rounds" in config_model and "n_rounds" not in kwargs:
        kwargs["n_rounds"] = config_model["n_rounds"]
    # Pass logo from config — build_model defaults to False
    if "logo" in config_model and "logo" not in kwargs:
        kwargs["logo"] = config_model["logo"]
    # Apply Mamba-3 overrides to config.model so SSD reads them
    for k, v in kwargs.items():
        if k.startswith("mamba3_"):
            try:
                object.__setattr__(cfg.model, k, v)
            except Exception:
                pass
    model = build_model(cfg, "composition", **kwargs)
    # Load weights — Mamba-3 checkpoints have extra buffers (log_A_continuous, mimo_B_expand, etc.)
    # Non-Mamba-3 checkpoints will be missing these, so use strict=False
    model.load_state_dict(ckpt["model_state"], strict=False)
    model.eval()
    return model, cfg, config_model


def benchmark(model, config_model, seq_len, gen_len, batch_size, compile_model, n_runs):
    model.eval()
    total_tokens = 0
    total_time = 0
    
    # Build causal mask: [B, T] where each position can attend to itself and previous
    mask = torch.ones(batch_size, seq_len, dtype=torch.bool)
    
    for run in range(n_runs):
        x = torch.randint(0, config_model["vocab_size"], (batch_size, seq_len))
        
        start = time.time()
        with torch.no_grad():
            if compile_model:
                compiled = torch.compile(model, mode="reduce-overhead")
                out = compiled(x, mask)
                compiled(x, mask)  # warmup
                start = time.time()
                out = compiled(x, mask)
            else:
                out = model(x, mask)
        elapsed = time.time() - start
        
        n_tokens = batch_size * seq_len
        total_tokens += n_tokens
        total_time += elapsed
    
    tok_s = total_tokens / total_time if total_time > 0 else 0
    return tok_s


def main():
    non_m3_ckpt = sys.argv[1] if len(sys.argv) > 1 else "checkpoints/final_composition__d256__5l256__lr0p01__uni__16384__20261201_1323.pt"
    m3_ckpt = sys.argv[2] if len(sys.argv) > 2 else "checkpoints/final_composition__d256__5l256__lr0p01__uni__16384__20261201_2237.pt"
    seq_len = int(sys.argv[3]) if len(sys.argv) > 3 else 16384
    batch_size = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    n_runs = int(sys.argv[5]) if len(sys.argv) > 5 else 5
    
    # Build kwargs: only pass Mamba-3 overrides, rest comes from config
    m3_kwargs = {
        "mamba3_mimo_rank": 2,
        "mamba3_trapezoidal": True,
        "mamba3_bc_norm": True,
    }
    
    print("=" * 80)
    print(f"INFERENCE THROUGHPUT COMPARISON  (seq_len={seq_len}, bs={batch_size}, runs={n_runs})")
    print("=" * 80)
    
    # Non-Mamba-3: load as-is, no extra kwargs needed
    print(f"\n--- Non-Mamba-3 ({non_m3_ckpt.split('/')[-1]}) ---")
    model_b3, cfg_b3, cm_b3 = load_and_build(non_m3_ckpt)
    print(f"  Params: {sum(p.numel() for p in model_b3.parameters()):,}")
    
    tok_s_uncomp = benchmark(model_b3, cm_b3, seq_len, 0, batch_size, compile_model=False, n_runs=n_runs)
    print(f"  Uncompiled: {tok_s_uncomp:.1f} tok/s")
    
    tok_s_comp = benchmark(model_b3, cm_b3, seq_len, 0, batch_size, compile_model=True, n_runs=n_runs)
    print(f"  Compiled:   {tok_s_comp:.1f} tok/s")
    
    # Mamba-3
    print(f"\n--- Mamba-3 ({m3_ckpt.split('/')[-1]}) ---")
    model_m3, cfg_m3, cm_m3 = load_and_build(m3_ckpt, m3_kwargs)
    print(f"  Params: {sum(p.numel() for p in model_m3.parameters()):,}")
    
    tok_s_uncomp_m3 = benchmark(model_m3, cm_m3, seq_len, 0, batch_size, compile_model=False, n_runs=n_runs)
    print(f"  Uncompiled: {tok_s_uncomp_m3:.1f} tok/s  ({tok_s_uncomp_m3/tok_s_uncomp*100:.0f}% of baseline)")
    
    tok_s_comp_m3 = benchmark(model_m3, cm_m3, seq_len, 0, batch_size, compile_model=True, n_runs=n_runs)
    print(f"  Compiled:   {tok_s_comp_m3:.1f} tok/s  ({tok_s_comp_m3/tok_s_comp*100:.0f}% of baseline)")
    
    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"  Uncompiled overhead: {(1 - tok_s_uncomp_m3/tok_s_uncomp)*100:.1f}%")
    print(f"  Compiled overhead:   {(1 - tok_s_comp_m3/tok_s_comp)*100:.1f}%")
    print(f"  Compiled speedup (baseline): {tok_s_comp/tok_s_uncomp*100:.0f}%")
    print(f"  Compiled speedup (mamba3):   {tok_s_comp_m3/tok_s_uncomp_m3*100:.0f}%")


if __name__ == "__main__":
    main()
