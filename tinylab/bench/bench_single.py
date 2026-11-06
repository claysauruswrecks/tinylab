#!/usr/bin/env python3
"""Benchmark one family at a time, write results incrementally to JSONL."""
import sys
import json
import time
sys.path.insert(0, 'tinylab')
from tinylab.bench.suites.bench_all_families import run, ALL_FAMILIES
from tinylab.bench.suites.bench_all_families import BenchAllFamilyResult, BenchSeqResult
import dataclasses

OUTPUT = "/Users/couchetard/openagent-workspace/private/tinylab/bench_families_bf16.jsonl"
FAMILY = sys.argv[1]
TIMEOUT = 300

config = {
    "d_models": 512,
    "n_layers": 6,
    "seq_lens": 8192,
    "windows": 512,
    "n_steps": 1,
    "families": [FAMILY],
    "dtype": "bfloat16"
}

result = {
    "family": FAMILY,
    "status": None,
    "elapsed_s": None,
    "fwd_tok_s": None,
    "bwd_tok_s": None,
    "inf_tok_s": None
}

try:
    t0 = time.time()
    all_results = run(config)
    elapsed = time.time() - t0
    result["elapsed_s"] = round(elapsed, 2)

    if FAMILY in all_results:
        res = all_results[FAMILY]
        if res.status == "ok" and res.seq_results:
            result["status"] = "completed"
            # Pick the first seq_result (we have 1 seq_len, 1 d_model, etc.)
            key = list(res.seq_results.keys())[0]
            sr = res.seq_results[key]
            result["fwd_tok_s"] = sr.tok_s
            result["bwd_tok_s"] = sr.backward_tok_s
            result["inf_tok_s"] = sr.inference_tok_s
        else:
            result["status"] = f"error: {res.error if hasattr(res, 'error') and res.error else 'no seq_results'}"
    else:
        result["status"] = "error: family not in results"

except TimeoutError:
    result["status"] = "timeout"
except Exception as e:
    result["status"] = f"error: {e}"

# Write incrementally
with open(OUTPUT, "a") as f:
    f.write(json.dumps(result) + "\n")

print(json.dumps(result, indent=2))
