# CPU Benchmark Suite Completeness

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Ensure all model architectures and their building blocks have working, tested CPU benchmarks measuring throughput (tok/s), latency (ms), loss, and L3 cache.

**Architecture:** The m2r repo has 38 benchmark suites but they are fragmented and some have bugs (model API mismatches, missing backward timing, slow full-model tests). This plan fixes bugs, adds missing backward pass timing to `bench_all_families.py`, adds tests for the 3 new scripts, and creates a unified `benchmark_runner.py` that runs all component + family benchmarks.

**Tech Stack:** Python, PyTorch (CPU only), pytest, csv, dataclasses.

**Status:** COMPLETE

**Plan slug:** `2026-11-02_1200-cpu-benchmark-completeness`

**Repo root:** `/Users/couchetard/openagent-workspace/private/littlemachines`

**Code root:** `/Users/couchetard/openagent-workspace/private/littlemachines/m2r`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | complete | — |
| 1.1 Add backward timing to bench_all_families.py | complete | f9fa8bc |
| 1.2 Add tests for bench_all_families.py | complete | 09ebc51 |
| 1.3 Create benchmark_runner.py (unified runner) | complete | 74e1cdb |
| 1.4 Final verification | complete | 74e1cdb |
| Refactor review | complete | — |
| Refactor impl | complete | — |
| Handoff | complete | — |

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/2026-11-02_1200-cpu-benchmark-completeness_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Benchmark Completeness

### Task 1.1: Add backward timing to bench_all_families.py

**Objective:** Add backward pass timing to `bench_all_families.py` so each model family reports forward AND backward latency. Also add `backward_ms` and `backward_tok_s` fields to `BenchSeqResult`.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/suites/bench_all_families_struct.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/suites/bench_all_families.py`

**Step 1 — Update BenchSeqResult struct:**

Add two fields after `inference_tok_s` (around line 32):

```python
    backward_ms: float = 0.0
    backward_tok_s: float = 0.0
```

And add to `to_dict()`:

```python
            "backward_ms": self.backward_ms,
            "backward_tok_s": self.backward_tok_s,
```

**Step 2 — Add _measure_backward function in bench_all_families.py** (after line 116, before `_body_with_mask`):

```python
def _measure_backward(
    model: torch.nn.Module,
    idx: torch.Tensor,
    mask: torch.Tensor | None,
    body_fn: Any,
    steps: int = 5,
) -> float:
    """Measure backward pass latency. Returns avg_ms."""
    model.train()
    t0 = time.perf_counter()
    for _ in range(steps):
        model.zero_grad()
        out = body_fn(model, idx, mask)
        loss = out.sum()
        loss.backward()
    return (time.perf_counter() - t0) / steps * 1000
```

**Step 3 — Add backward measurement in run()** (after line 192, before line 194):

```python
            # Axis 2b: Backward throughput
            bwd_ms = _measure_backward(model, seq_idx, mask, _body_with_mask, steps=max(1, n_steps // 4))
            bwd_tok_s = round((batch_size * seq_len) / (bwd_ms / 1000), 1) if bwd_ms > 0 else 0
```

**Step 4 — Include backward fields in BenchSeqResult constructor** (around line 198):

```python
            seq_results[f"seq_{seq_len}"] = BenchSeqResult(
                forward_ms=round(fwd_ms, 3),
                tok_s=tok_s,
                loss_step=lps,
                l3_cache_mb=round(_estimate_l3_mb(model), 2),
                inference_ms=round(inf_ms, 3),
                inference_tok_s=inference_tok_s,
                backward_ms=round(bwd_ms, 3),
                backward_tok_s=bwd_tok_s,
                tps_lps_ratio=round(tok_s / lps, 2) if lps > 0 else 0,
                seq_len=seq_len,
            )
```

**Verification:** `python -c "from m2r.bench.suites.bench_all_families import run; r = run({'seq_lens': [64], 'd_model': 64, 'n_layers': 1, 'n_steps': 3}); v = list(r['v0'].seq_results.values())[0]; print(f'fwd={v.forward_ms}ms bwd={v.backward_ms}ms tok_s={v.tok_s} bwd_tok_s={v.backward_tok_s}')"` — should output backward timing values

**Constraints:** Do not change the existing forward/inference measurement. Only add backward. Use `max(1, n_steps // 4)` iterations for backward to keep it fast. Keep model.train() context limited to the backward call only.

---

### Task 1.2: Add tests for bench_all_families.py

**Objective:** Create `test_bench_all_families.py` with smoke tests for each model family.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/tests/test_bench_all_families.py`

**Code:**

```python
"""Tests for bench_all_families.py — component and family benchmark correctness."""

from __future__ import annotations

import pytest
import torch

from m2r.bench.suites.bench_all_families import build_model, run, _body_with_mask


class TestBuildModel:
    """Test that each model family builds correctly."""

    @pytest.mark.parametrize("family", [
        "v0", "v1", "v2", "hybrid", "sandwich",
        "composition", "rlt", "coconut", "lotus",
        "codi", "simcot", "fprm", "best_block",
        "chain_pool", "spec_router", "ultra",
    ])
    def test_build_all_families(self, family: str) -> None:
        """Each family should build without error at d=64, 1 layer."""
        model, mask = build_model(family, d_model=64, n_layers=1)
        assert model is not None
        assert isinstance(model, torch.nn.Module)

    def test_v0_returns_mask(self) -> None:
        """v0 family should return a mask tensor."""
        model, mask = build_model("v0", d_model=64, n_layers=1)
        assert mask is not None
        assert isinstance(mask, torch.Tensor)

    def test_v1_returns_no_mask(self) -> None:
        """v1 family should return None mask (computes internally)."""
        model, mask = build_model("v1", d_model=64, n_layers=1)
        assert mask is None


class TestBodyWithMask:
    """Test _body_with_mask helper."""

    def test_body_with_mask_calls_body(self) -> None:
        """Should call model.body(idx, mask)."""
        model, mask = build_model("v0", d_model=64, n_layers=1)
        idx = torch.randint(0, 512, (1, 16))
        result = _body_with_mask(model, idx, mask)
        assert isinstance(result, torch.Tensor)

    def test_body_without_mask(self) -> None:
        """Should call model.body(idx, None) when mask is None."""
        model, _ = build_model("v1", d_model=64, n_layers=1)
        idx = torch.randint(0, 512, (1, 16))
        result = _body_with_mask(model, idx, None)
        assert isinstance(result, torch.Tensor)


class TestRunSmoke:
    """Smoke test: run() with tiny dims should complete."""

    def test_run_smoke(self) -> None:
        """run() with 1 family, 1 seq, 1 step should complete."""
        results = run({
            "seq_lens": [64],
            "d_model": 64,
            "n_layers": 1,
            "n_steps": 1,
        })
        assert len(results) > 0
        # All families should have status "ok" or "error" (not crash)
        for name, res in results.items():
            assert hasattr(res, "status")
            assert res.status in ("ok", "error")
```

**Verification:** `pytest m2r/tests/test_bench_all_families.py -v --tb=short` — expect all tests pass

**Constraints:** Use `d_model=64, n_layers=1, seq_lens=[64], n_steps=1` for smoke tests. Do not benchmark at production sizes in tests.

---

### Task 1.3: Create benchmark_runner.py (unified runner)

**Objective:** Create a CLI tool that runs all component benchmarks + all family benchmarks and writes a single CSV.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/bench/suites/benchmark_runner.py`

**Code:**

```python
#!/usr/bin/env python3
"""Unified CPU benchmark runner.

Runs all component benchmarks + all model family benchmarks.
Outputs a single CSV with all results.

Usage:
    uv run -m m2r.bench.suites.benchmark_runner --smoke
    uv run -m m2r.bench.suites.benchmark_runner --seq-len 64 128 256
    uv run -m m2r.bench.suites.benchmark_runner --components-only
    uv run -m m2r.bench.suites.benchmark_runner --families-only
"""

from __future__ import annotations

import argparse
import csv
import time
from pathlib import Path
from typing import Any

import torch


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Unified CPU benchmark runner")
    parser.add_argument("--seq-len", nargs="+", type=int, default=[64, 128, 256])
    parser.add_argument("--d-model", type=int, default=64)
    parser.add_argument("--n-layers", type=int, default=1)
    parser.add_argument("--smoke", action="store_true", help="Use tiny dims")
    parser.add_argument("--components-only", action="store_true", help="Only component benchmarks")
    parser.add_argument("--families-only", action="store_true", help="Only family benchmarks")
    parser.add_argument("--output-dir", default="m2r/bench/output")
    return parser.parse_args()


def _benchmark_component(component_name: str, config: dict, d_model: int, seq_len: int) -> dict:
    """Benchmark a single component. Returns row dict for CSV."""
    from m2r.config import ModelConfig
    from m2r.model.swa import SlidingWindowAttention, swa_mask
    from m2r.model.lin_attn import LinearAttention
    from m2r.model.mlp import RMSNorm

    cfg = ModelConfig(d_model=d_model, vocab_size=512, n_layers=1, layer_types=("swa",))
    mask = swa_mask(cfg, dtype=torch.float32)
    row = {"component": component_name, "seq_len": seq_len}

    if component_name == "swa_block":
        comp = SlidingWindowAttention(cfg).to("cpu")
        x = torch.randn(1, seq_len, d_model, device="cpu")
        times = []
        for _ in range(50):
            t0 = time.perf_counter()
            _ = comp(x, mask)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)
        row["mean_ms"] = round(sum(times) / len(times), 3)
        row["tok_s"] = round((1 * seq_len) / (row["mean_ms"] / 1000), 1)

    elif component_name == "lin_attn":
        comp = LinearAttention(cfg).to("cpu")
        x = torch.randn(1, seq_len, d_model, device="cpu")
        times = []
        for _ in range(50):
            t0 = time.perf_counter()
            _ = comp(x)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)
        row["mean_ms"] = round(sum(times) / len(times), 3)
        row["tok_s"] = round((1 * seq_len) / (row["mean_ms"] / 1000), 1)

    elif component_name == "rmsnorm":
        comp = RMSNorm(d_model, cfg.rms_eps).to("cpu")
        x = torch.randn(1, seq_len, d_model, device="cpu")
        times = []
        for _ in range(50):
            t0 = time.perf_counter()
            _ = comp(x)
            t1 = time.perf_counter()
            times.append((t1 - t0) * 1000)
        row["mean_ms"] = round(sum(times) / len(times), 3)
        row["tok_s"] = round((1 * seq_len) / (row["mean_ms"] / 1000), 1)

    else:
        row["error"] = f"Unknown component: {component_name}"

    return row


def _benchmark_family(family_name: str, d_model: int, n_layers: int, seq_len: int, n_steps: int) -> dict:
    """Benchmark a single model family. Returns row dict for CSV."""
    from m2r.bench.suites.bench_all_families import build_model, _body_with_mask, _estimate_l3_mb

    try:
        model, mask = build_model(family_name, d_model=d_model, n_layers=n_layers)
    except Exception as e:
        return {"family": family_name, "seq_len": seq_len, "error": str(e)}

    batch_size = 1
    idx = torch.randint(0, 512, (batch_size, seq_len))

    # Forward
    t0 = time.perf_counter()
    for _ in range(n_steps):
        _ = _body_with_mask(model, idx, mask)
    fwd_ms = (time.perf_counter() - t0) / n_steps * 1000
    tok_s = round((batch_size * seq_len) / (fwd_ms / 1000), 1) if fwd_ms > 0 else 0

    # Backward
    model.train()
    t0 = time.perf_counter()
    for _ in range(max(1, n_steps // 4)):
        model.zero_grad()
        out = _body_with_mask(model, idx, mask)
        out.sum().backward()
    bwd_ms = (time.perf_counter() - t0) / max(1, n_steps // 4) * 1000

    return {
        "family": family_name,
        "seq_len": seq_len,
        "forward_ms": round(fwd_ms, 3),
        "backward_ms": round(bwd_ms, 3),
        "tok_s": tok_s,
        "l3_cache_mb": round(_estimate_l3_mb(model), 2),
        "model_type": type(model).__name__,
    }


def run(components_only: bool = False, families_only: bool = False,
        seq_lens: list[int] = None, d_model: int = 64, n_layers: int = 1,
        n_steps: int = 5, output_dir: str = "m2r/bench/output") -> None:
    """Run all benchmarks and write CSV."""
    if seq_lens is None:
        seq_lens = [64, 128, 256]

    Path(output_dir).mkdir(parents=True, exist_ok=True)
    csv_path = Path(output_dir) / "unified_benchmark_results.csv"

    rows = []
    header = ["type", "name", "seq_len", "forward_ms", "backward_ms", "tok_s", "l3_cache_mb", "model_type", "error"]

    print("=" * 60)
    print("CPU Benchmark Runner")
    print("=" * 60)
    print(f"Seq lengths: {seq_lens}")
    print(f"d_model={d_model}, n_layers={n_layers}, n_steps={n_steps}")
    print("=" * 60)

    # Component benchmarks
    if not families_only:
        components = ["swa_block", "lin_attn", "rmsnorm"]
        print(f"\n[Components] {len(components)} components x {len(seq_lens)} seq_lens = {len(components) * len(seq_lens)} runs")
        for comp_name in components:
            for seq_len in seq_lens:
                row = _benchmark_component(comp_name, {}, d_model, seq_len)
                row["type"] = "component"
                row["name"] = comp_name
                rows.append({k: row.get(k, "") for k in header})
                print(f"  {comp_name} seq={seq_len}: {row.get('tok_s', '?')} tok/s")

    # Family benchmarks
    if not components_only:
        families = ["v0", "v1", "v2", "hybrid", "sandwich", "composition",
                     "rlt", "coconut", "lotus", "codi", "simcot", "fprm",
                     "best_block", "chain_pool", "spec_router", "ultra"]
        print(f"\n[Families] {len(families)} families x {len(seq_lens)} seq_lens = {len(families) * len(seq_lens)} runs")
        for family in families:
            for seq_len in seq_lens:
                row = _benchmark_family(family, d_model, n_layers, seq_len, n_steps)
                row["type"] = "family"
                row["name"] = family
                rows.append({k: row.get(k, "") for k in header})
                print(f"  {family} seq={seq_len}: {row.get('tok_s', '?')} tok/s, bwd={row.get('backward_ms', '?')}ms")

    # Write CSV
    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nResults written to {csv_path}")
    print(f"Total rows: {len(rows)}")
    print("=" * 60)


if __name__ == "__main__":
    args = parse_args()

    if args.smoke:
        seq_lens = [64]
        d_model = 64
        n_layers = 1
        n_steps = 3
    else:
        seq_lens = args.seq_len
        d_model = args.d_model
        n_layers = args.n_layers
        n_steps = 5

    run(
        components_only=args.components_only,
        families_only=args.families_only,
        seq_lens=seq_lens,
        d_model=d_model,
        n_layers=n_layers,
        n_steps=n_steps,
        output_dir=args.output_dir,
    )
```

**Verification:** `python -m m2r.bench.suites.benchmark_runner --smoke` — should complete in <30s and write CSV

**Constraints:** Do not import heavy modules at top level. Keep component benchmarks small (d=64). The runner is a convenience tool — individual suites remain independent.

---

### Task 1.4: Final verification

**Objective:** Run all tests and verify the unified runner works.

**Verification commands:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines
python -m pytest m2r/tests/test_bench_compile.py m2r/tests/test_bench_seq_scaling.py m2r/tests/test_bench_window_sweep.py m2r/tests/test_bench_all_families.py -v --tb=short
python -m m2r.bench.suites.benchmark_runner --smoke --families-only
python -m m2r.bench.suites.benchmark_runner --smoke --components-only
```

**Constraints:** All tests must pass. The unified runner must complete in <60s with --smoke.

---

## Phase N: Refactor Review

Dispatch a refactor review subagent. Write `_refactor_plan.md`. No product edits.

---

## Phase N+1: Refactor Implementation

REQUIRED always. Do not skip when CLEAN. Re-read every modified file, apply residual nits, re-verify, write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.
