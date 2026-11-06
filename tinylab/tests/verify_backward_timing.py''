#!/usr/bin/env python3
"""Quick verify for bench_all_families backward timing."""
from tinylab.bench.suites.bench_all_families import run

r = run({"seq_lens": [64], "d_model": 64, "n_layers": 1, "n_steps": 3})
v = list(r["v0"].seq_results.values())[0]
print(f"fwd={v.forward_ms}ms bwd={v.backward_ms}ms tok_s={v.tok_s} bwd_tok_s={v.backward_tok_s}")
print(f"fields: forward_ms={v.forward_ms}, backward_ms={v.backward_ms}")
print(f"ALL FAMILIES: {list(r.keys())}")
