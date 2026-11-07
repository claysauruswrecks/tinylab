# Production Reasoning Benchmark at 131k Context with Global Mixing

> **For Hermes:** Execute this plan task-by-task. Read source before every edit.

**Goal:** Create a `production_reasoning_131k` tier in `bench_all_families.py` that benchmarks all model families with global token mixing at 131,072 context. The Makefile target `bench-grid-production-reasoning` must use this tier. Results must enable selection of the fastest 131k model per family with ≥6 layers, ≥50k tok/s training, ≥50 tok/s inference.

**Current gap:**
- `production_reasoning` tier maxes at 32k seq, not 131k
- `bench-grid-production-reasoning` Makefile target runs `--tier all_families` (wrong tier)
- `all_families` tier only runs d=512, l=6, seq=8192 — single config
- No tier includes v2, hybrid, chain_pool (global mixing families)
- No tier runs at 131,072 context

**Tech Stack:** Python 3, PyTorch, no new dependencies.

**Status:** PENDING

**Plan slug:** `production-reasoning-131k`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

---

## Phase 0: Verification

Read these files and confirm the analysis:
1. `tinylab/bench/suites/bench_all_families.py` — current TIERS dict (lines 43-127)
2. `Makefile` — `bench-grid-production-reasoning` target (line 467)
3. `tinylab/model/lin_attn.py` — LinearAttention has no hard seq limit
4. `tinylab/model/core.py` — LinearAttentionBlock with max_seq_len=None

**Verification criteria:**
- [ ] LinearAttentionChunk size (64) divides 131,072 evenly (131072/64 = 2048 chunks — OK)
- [ ] V2Model accepts max_seq_len=None (line 681 in core.py — OK)
- [ ] HybridModel uses max_seq_len=None for LinearAttentionBlock (line 833 in core.py — OK)
- [ ] ChainPoolModel does not have a hard seq limit

---

## Task 2.1: Add `production_reasoning_131k` tier to `bench_all_families.py`

**Objective:** Add a new `production_reasoning_131k` tier that benchmarks all families with global token mixing at 131,072 context.

**File:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/bench_all_families.py`

**Current state:** TIERS dict has 7 tiers (lines 43-127). `production_reasoning` is at lines 92-110, `all_families` at lines 111-126.

**New tier to add after `all_families` (after line 126):**

```python
    "production_reasoning_131k": {
        # 131k context: all families with global token mixing at production dimensions.
        # Global mixing = LinearAttention, ChainPool, HybridModel (pure or partial).
        # Selection criteria: fastest model with global effects, >=6 layers,
        # >=50k tok/s training, >=50 tok/s inference.
        "d_models": [512, 1024, 2048],
        "n_layers": [6, 8, 12],
        "seq_lens": [131072],
        "windows": [512],
        "n_steps": 3,
        "families": None,  # all families — filter for global mixing in run()
        "nope_layers": [0],
        "n_experts": [0],
        "rope_base": [10000.0],
        "act": ["relu2"],
        "yarn_mode": ["baseline"],
        # Families with global token mixing (LinearAttention or ChainPool).
        # SWA-only families excluded — they cannot sustain 131k context.
        "global_mixing_only": True,
    },
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=. uv run python -c "
import ast
with open('tinylab/bench/suites/bench_all_families.py') as f:
    ast.parse(f.read())
print('PASS: bench_all_families.py syntax OK')
"
```

**Constraints:**
- The `global_mixing_only` flag is metadata for downstream filtering
- Seq len 131,072 = 131072 (exact power-of-2 boundary)
- Windows set to 512 (SWA window is unused by global mixing families but kept for consistency)

---

## Task 2.2: Filter for global mixing families in the `run()` function

**Objective:** When `production_reasoning_131k` tier is selected, filter families to only those with global token mixing.

**File:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/bench_all_families.py`

**Analysis:** The `run()` function (line 579) receives a config dict. The `_build_family_config()` function (line 479) resolves the tier. We need to filter families after `families = ALL_FAMILIES` when `global_mixing_only` is True.

**Add after line 548 (where families is resolved from tier):**

```python
    # Filter for global mixing families if requested (production_reasoning_131k tier)
    if config.get("global_mixing_only", False):
        # Families that use LinearAttention or ChainPool (global token mixing).
        # SWA-only families cannot sustain 131k context efficiently.
        GLOBAL_MIXING_FAMILIES = [
            "v0",          # lin, swa, swa, lin, swa, lin — has LinearAttention
            "v0-allswa-1l", # lin + swa — has LinearAttention
            "v0-allswa-2l", # lin, lin + swa — has LinearAttention
            "v0-allswa-3l", # lin, lin, lin + swa — has LinearAttention
            "v0-allswa-4l", # lin*4 + swa — has LinearAttention
            "v0-d192",      # lin, swa, swa, lin, swa, lin — has LinearAttention
            "v2",           # V2Model — ALL LinearAttentionBlock (pure global)
            "hybrid",       # swa, lin, swa, lin... — has LinearAttention
            "chain_pool",   # ChainPoolModel — Stage 1 is LinearAttention
            "chain-pool",   # alias
        ]
        families = [f for f in families if f in GLOBAL_MIXING_FAMILIES]
```

**Also add to `_build_family_config()` (line 479) to pass the flag through:**

After line 546 where `families` is resolved, add the same filter logic.

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=. uv run python -c "
import ast
with open('tinylab/bench/suites/bench_all_families.py') as f:
    ast.parse(f.read())
print('PASS: bench_all_families.py syntax OK')
"
```

**Constraints:**
- Keep the filter in both `run()` and `_build_family_config()` for consistency
- The filter is applied AFTER the tier's `families` is resolved, so it works with `--families` override

---

## Task 2.3: Update `Makefile` target `bench-grid-production-reasoning`

**Objective:** Fix the Makefile target to use `--tier production_reasoning_131k` instead of `--tier all_families`.

**File:** `/Users/couchetard/openagent-workspace/private/tinylab/Makefile`

**Current state (line 467-474):**
```makefile
bench-grid-production-reasoning:
	@echo "=== Grid sweep all families at bf16 (d=512, l=6, seq=8192) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier all_families --dtype bfloat16
	@echo ""
	@echo "=== Grid sweep all families at fp8 (d=512, l=6, seq=8192) ==="
	@echo "NOTE: fp8 on CPU fails with 'argmax_cpu not implemented for Float8_e4m3fn'"
	@echo "      torch.compile does not fix this. fp8 requires CUDA/GPU."
	@echo "      Skipping fp8 sweep on CPU-only hardware."
```

**New content:**
```makefile
bench-grid-production-reasoning:
	@echo "=== Grid sweep 131k context: global mixing families (d=512/1024/2048, l=6/8/12, seq=131072) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier production_reasoning_131k
	@echo ""
	@echo "=== Grid sweep production_reasoning (d=512/1024/2048, l=6/8/12, seq=8192/16384/32768) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier production_reasoning
	@echo ""
	@echo "=== Grid sweep all families baseline (d=512, l=6, seq=8192) ==="
	$(UV_RUN) -m tinylab.bench.suites.bench_all_families --tier all_families
```

**Also update the help text (line 122):**
```
@echo "  make bench-grid-production-reasoning Grid sweep 131k context (global mixing, d=512/1024/2048, l=6/8/12, seq=131072)"
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && make -n bench-grid-production-reasoning 2>&1 | head -10
```

---

## Task 2.4: Update Suite 25 (context_window_extension) to run at production numbers

**Objective:** Suite 25 currently runs at d=32, l=2, seq≤4096. Update it to benchmark context extension methods at production dimensions with global mixing families.

**File:** `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/context_window_extension.py`

**Current state:** Lines 45-47 set d_model=32, n_layers=2, seq_lens=[512, 1024, 2048, 4096].

**Change:** Add a `--tier` argument to the suite's CLI entry point. Default to production dimensions:
- d_model=512
- n_layers=6
- seq_lens=[8192, 16384, 32768, 65536, 131072]

This allows Suite 25 to verify YaRN/NoPE/rope_window extension at 131k context.

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=. uv run python -c "
import ast
with open('tinylab/bench/suites/context_window_extension.py') as f:
    ast.parse(f.read())
print('PASS: context_window_extension.py syntax OK')
"
```

---

## Task 2.5: Add result filtering for selection criteria

**Objective:** Create a helper to filter results by the user's selection criteria:
- ≥6 layers
- ≥50k tok/s training throughput
- ≥50 tok/s inference throughput
- 131k context with global token effects

**File:** Create `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/select_fastest_131k.py`

This script reads the JSONL output from `bench_all_families` and filters/selects:
1. Group by family
2. Filter configs where n_layers >= 6
3. Filter configs where backward_tok_s >= 50000 (training)
4. Filter configs where inference_tok_s >= 50 (inference)
5. For each family, select the config with highest tok_s

**Structure:**
```python
#!/usr/bin/env python3
"""Select fastest 131k context model with global token effects per family.

Reads JSONL output from bench_all_families and filters by:
  - n_layers >= 6
  - backward_tok_s >= 50000 (training throughput)
  - inference_tok_s >= 50 (inference throughput)

Selects the fastest config per family by forward tok_s.
"""

import json
import sys
from pathlib import Path


def select_fastest(run_dir: str) -> dict:
    """Read JSONL results and select fastest per family."""
    latest = Path(run_dir) / "latest"
    jsonl_path = latest if latest.is_symlink() else Path(run_dir) / "all_families.jsonl"
    
    results = {}
    with open(jsonl_path) as f:
        for line in f:
            data = json.loads(line)
            family = data["family"]
            if family not in results:
                results[family] = []
            
            for key, seq_result in data.get("seq_results", {}).items():
                n_layers = seq_result.get("n_layers", 0)
                bwd_tok_s = seq_result.get("backward_tok_s", 0)
                inf_tok_s = seq_result.get("inference_tok_s", 0)
                tok_s = seq_result.get("tok_s", 0)
                
                if n_layers >= 6 and bwd_tok_s >= 50000 and inf_tok_s >= 50:
                    results[family].append({
                        "config": key,
                        "tok_s": tok_s,
                        "backward_tok_s": bwd_tok_s,
                        "inference_tok_s": inf_tok_s,
                        "seq_len": seq_result.get("seq_len"),
                        "d_model": seq_result.get("d_model"),
                        "n_layers": n_layers,
                    })
    
    # Select fastest per family
    selections = {}
    for family, configs in results.items():
        if configs:
            best = max(configs, key=lambda c: c["tok_s"])
            selections[family] = best
    
    return selections


if __name__ == "__main__":
    run_dir = sys.argv[1] if len(sys.argv) > 1 else "bench"
    selections = select_fastest(run_dir)
    
    print(f"\n{'Family':30s} {'tok_s':>10s} {'bwd_tok_s':>12s} {'inf_tok_s':>10s} {'seq':>10s} {'d':>6s} {'l':>4s}")
    print("-" * 90)
    for family, sel in sorted(selections.items()):
        print(f"{family:30s} {sel['tok_s']:10.1f} {sel['backward_tok_s']:12.1f} {sel['inference_tok_s']:10.1f} {sel['seq_len']:10} {sel['d_model']:6} {sel['n_layers']:4}")
    
    total = len(selections)
    print(f"\n{total} families meet criteria (>=6 layers, >=50k tok/s training, >=50 tok/s inference)")
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=. uv run python -c "
import ast
with open('tinylab/bench/select_fastest_131k.py') as f:
    ast.parse(f.read())
print('PASS: select_fastest_131k.py syntax OK')
"
```

---

## Task 2.6: Update wiki documentation

**Objective:** Update wiki pages to reflect the new 131k tier and global mixing families.

**Files:**
- `wiki/concepts/m2r-benchmark-production-reasoning.md` — add production_reasoning_131k tier
- `wiki/concepts/context-window-extension.md` — update seq_lens to include 131k
- `wiki/concepts/grid-bench-suites.md` — note the new tier

**Content changes:**
1. Add `production_reasoning_131k` to the tier table in production reasoning wiki
2. Update seq_lens to include 131072
3. List global mixing families: v0, v0-allswa-1l, v0-allswa-2l, v0-allswa-3l, v0-allswa-4l, v0-d192, v2, hybrid, chain_pool

---

## Verification

After all tasks complete:

```bash
# 1. Syntax check all modified files
cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=. uv run python -c "
import ast, sys
files = [
    'tinylab/bench/suites/bench_all_families.py',
    'tinylab/bench/suites/context_window_extension.py',
    'tinylab/bench/select_fastest_131k.py',
]
for f in files:
    with open(f) as fh:
        ast.parse(fh.read())
    print(f'PASS: {f} syntax OK')
"

# 2. Verify tier is registered
cd /Users/couchetard/openagent-workspace/private/tinylab && PYTHONPATH=. uv run python -c "
from tinylab.bench.suites.bench_all_families import TIERS
print('Tiers:', list(TIERS.keys()))
assert 'production_reasoning_131k' in TIERS, 'production_reasoning_131k tier missing'
t = TIERS['production_reasoning_131k']
print(f'  seq_lens: {t[\"seq_lens\"]}')
print(f'  d_models: {t[\"d_models\"]}')
print(f'  n_layers: {t[\"n_layers\"]}')
print(f'  global_mixing_only: {t.get(\"global_mixing_only\")}')
print('PASS: production_reasoning_131k tier verified')
"

# 3. Verify Makefile target
cd /Users/couchetard/openagent-workspace/private/tinylab && make -n bench-grid-production-reasoning 2>&1 | grep -c production_reasoning_131k
```

---

## Execution order

1. Phase 0 (read source, verify analysis)
2. Task 2.1 (add tier to bench_all_families.py)
3. Task 2.2 (filter global mixing families)
4. Task 2.3 (update Makefile)
5. Task 2.4 (update Suite 25)
6. Task 2.5 (create select_fastest_131k.py)
7. Task 2.6 (update wiki)
8. Verification

---

## Notes

- 131,072 / 64 = 2,048 chunks — LinearAttention handles this fine
- LinearAttentionBlock with max_seq_len=None has no positional embedding limit
- V2Model passes max_seq_len=None to all blocks
- HybridModel uses max_seq_len=None for its LinearAttentionBlock layers
- ChainPoolModel does not set max_seq_len — uses default from config
- The 50k tok/s training threshold is for backward pass (backward_tok_s)
- The 50 tok/s inference threshold is for inference_tok_s (body + tied_logits)
- All families in the global mixing list are in ALL_FAMILIES already
