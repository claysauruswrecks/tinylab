#!/usr/bin/env python3
"""Benchmark SSD optimizations: RoPE fusion + MIMO BMM."""
import torch
import torch.nn as nn
import sys
import os

# Add tinylab to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tinylab.config import ModelConfig
from tinylab.model.composition_model import CompositionModel

def benchmark_seq_lengths(model, seq_lengths, batch_size=1, n_steps=5, device=None):
    """Benchmark throughput at different sequence lengths."""
    if device is None:
        device = torch.device("cpu")
    
    results = {}
    for sl in seq_lengths:
        x = torch.randint(0, 1000, (batch_size, sl), device=device)
        # Attention mask: all ones (causal)
        mask = torch.ones((batch_size, 1, 1, sl), dtype=torch.float32, device=device)
        
        # Warmup
        for _ in range(2):
            with torch.no_grad():
                model(x, mask)
        
        # Benchmark forward
        torch.cuda.synchronize() if device.type == 'cuda' else None
        start = torch.cuda.Event(enable_timing=True) if device.type == 'cuda' else None
        end = torch.cuda.Event(enable_timing=True) if device.type == 'cuda' else None
        
        if device.type == 'cpu':
            import time
            times = []
            for _ in range(n_steps):
                t0 = time.perf_counter()
                with torch.no_grad():
                    model(x, mask)
                t1 = time.perf_counter()
                times.append((t1 - t0) * 1000)
            avg_ms = sum(times) / len(times)
        else:
            start.record()
            for _ in range(n_steps):
                with torch.no_grad():
                    model(x, mask)
            end.record()
            torch.cuda.synchronize()
            avg_ms = start.elapsed_time(end) / n_steps
        
        tok_per_sec = (sl * batch_size) / (avg_ms / 1000)
        results[sl] = {"avg_ms": avg_ms, "tok_per_sec": tok_per_sec}
        print(f"  seq_len={sl:>6d}: {avg_ms:>8.1f} ms, {tok_per_sec:>10.1f} tok/s")
    
    return results

def main():
    config_path = sys.argv[1] if len(sys.argv) > 1 else \
        "experiments/composition-d256-l3-r3-w128-optimized-smoketest-light.yaml"
    
    print(f"Loading config from: {config_path}")
    config = ModelConfig.from_yaml(config_path)
    print(f"Config: d_model={config.d_model}, n_layers={config.n_layers}, "
          f"logo={config.logo}, mamba3_mimo_rank={config.mamba3_mimo_rank}")
    
    # Build model
    model = CompositionModel(config)
    model.eval()
    
    # Compile with reduce-overhead
    model = torch.compile(model, mode="reduce-overhead")
    
    seq_lengths = [4096, 8192, 16384, 32768, 65536]
    
    print("\n=== Forward Pass Benchmark (torch.compile, reduce-overhead) ===\n")
    results = benchmark_seq_lengths(model, seq_lengths, batch_size=1, n_steps=5)
    
    print("\n=== Results Summary ===")
    for sl, r in results.items():
        print(f"  {sl:>6d}: {r['tok_per_sec']:>10.1f} tok/s ({r['avg_ms']:>8.1f} ms)")

if __name__ == "__main__":
    main()
