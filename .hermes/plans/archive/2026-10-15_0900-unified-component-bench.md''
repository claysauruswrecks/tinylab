# Unified Component Bench Suite Implementation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Build a single `bench_all_families.py` script that measures all 4 axes (tok/s, loss/step, L3 cache, inference speed) for every model family at production seq lengths, wired into a new `make bench-all` Makefile target.

**Architecture:** A new CLI bench script that reads `catalog.py` for model families and `ARCH_BUILDERS`, builds each model at configurable dims, measures all 4 axes, and writes JSONL output. Existing `bench_layers.py` and `bench_v1.py` are extended (not replaced) for seq-len sweep coverage. The Makefile gains a `bench-all` target that chains the new script plus the existing benches.

**Tech Stack:** Python 3.14, PyTorch CPU, `time.perf_counter`, `m2r.catalog`, existing `bench/suites/` patterns.

**Status:** IN PROGRESS (Phases 0-2 complete, tasks 3.1-3.2 pending)

**Plan slug:** `2026-10-15_0900-unified-component-bench`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

**Code root:** `/Users/couchetard/openagent-workspace/private/tinylab/m2r`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
|| 0 Plan review | complete (PROCEED) | |
|| 1.1 Create bench_all_families.py skeleton | complete | |
|| 1.2 Build factory for all model families | complete | |
|| 1.3 Implement 4-axis measurement (tok/s, loss, L3, tps/lps) | complete | |
|| 1.4 Implement inference speed measurement | complete | |
|| 1.5 JSONL output + CLI args | complete | |
|| 1.6 Extend four_axis_component.py for seq-len override | deferred | |
|| 2.1 Add bench-all Makefile target | complete | |
|| 2.2 Add bench-smoke-all variant (tiny dims) | complete | |
| 3.1 Write tests for bench_all_families.py | pending | |
| 3.2 Verify end-to-end: make bench-all | pending | |
| Refactor Review | pending | |
| Refactor Implementation | pending | |
| Handoff | pending | |

Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/[PLAN_SLUG]_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Build `bench_all_families.py`

### Task 1.1: Create `bench_all_families.py` skeleton

**Objective:** Create the file with imports, CLI args, and the `run()` function stub.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/bench_all_families.py`

**Code (complete, copy-paste):**

```python
#!/usr/bin/env python3
"""Benchmark all model families: tok/s, loss/step, L3 cache, inference speed.

Reads model families from tinylab.catalog and measures all 4 axes
for each family at configurable sequence lengths.

Usage:
    uv run -m m2r.bench.suites.bench_all_families --seq-len 512 1024 2048
    uv run -m m2r.bench.suites.bench_all_families --seq-len 512 --smoke
"""
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

import torch


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Benchmark all model families across all 4 axes"
    )
    parser.add_argument(
        "--seq-len", nargs="+", type=int, default=[512, 1024, 2048],
        help="Sequence lengths to benchmark"
    )
    parser.add_argument("--d-model", type=int, default=64, help="Model hidden dim")
    parser.add_argument("--n-layers", type=int, default=2, help="Number of layers")
    parser.add_argument("--smoke", action="store_true",
                        help="Use tiny dims (d=32, layers=1, seq=128)")
    parser.add_argument("--steps", type=int, default=5, help="Training steps per model")
    parser.add_argument("--output-dir", default="m2r/bench", help="Output directory")
    return parser.parse_args()


def run(config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Run all-family benchmarks and return results dict."""
    if config is None:
        config = {}
    # Delegates to main() when run as CLI.
    return {}


if __name__ == "__main__":
    args = parse_args()
    run(vars(args))
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python tinylab/bench/suites/bench_all_families.py --help
```
Expected: prints help text with --seq-len, --d-model, --smoke, --steps, --output-dir.

**Constraints:** No model building yet. Just the CLI skeleton with proper docstring and argparse.

---

### Task 1.2: Build factory for all model families

**Objective:** Implement `build_model()` that constructs each model family from catalog config.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/bench_all_families.py`

**Code (complete, copy-paste):**

```python
def build_model(
    family_name: str,
    d_model: int,
    n_layers: int,
    cfg_overrides: dict | None = None,
) -> tuple[Any, str | None]:
    """Build a model instance for the given family.

    Returns (model, mask_or_none). Mask is None for v1+ models that
    compute their own mask internally.
    """
    from tinylab.catalog import MODEL_FIELDS

    cfg_overrides = cfg_overrides or {}

    # --- v0 family (ModelConfig + swa_mask) ---
    if family_name in ("v0", "v0-allswa", "v0-allswa-1l", "v0-allswa-2l",
                       "v0-allswa-2l-d128", "v0-allswa-2l-d192",
                       "v0-allswa-2l-f1024", "v0-allswa-2l-w128",
                       "v0-allswa-2l-w128-f1024", "v0-allswa-2l-w64",
                       "v0-allswa-3l", "v0-allswa-3l-w128",
                       "v0-allswa-4l", "v0-allswa-6l-d192",
                       "v0-d192", "v0-coconut", "v0-fprm",
                       "v0-looped-sandwich", "v0-rlt"):
        from tinylab.config import ModelConfig
        from tinylab.model.core import Model
        from tinylab.model.swa import swa_mask

        layer_types = ("lin", "swa", "swa", "lin", "swa", "lin")[:n_layers]
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=layer_types,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        mask = swa_mask(cfg, dtype=torch.float32)
        model = Model(cfg)
        return model, mask

    # --- v1 family (V1Config + V1Model) ---
    if family_name == "v1":
        from tinylab.model.v1.config import V1Config
        from tinylab.model.v1.core import V1Model

        layer_types = ("vectorized_lin", "banded_swa") * (n_layers // 2 + 1)
        cfg = V1Config(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=layer_types[:n_layers],
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = V1Model(cfg)
        return model, None

    # --- v2 family ---
    if family_name == "v2":
        from tinylab.model.core import V2Model
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("banded_swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = V2Model(cfg)
        return model, None

    # --- hybrid family ---
    if family_name == "hybrid":
        from tinylab.model.core import HybridModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("banded_swa", "vectorized_lin") * (n_layers // 2 + 1),
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = HybridModel(cfg)
        return model, None

    # --- sandwich (looped) family ---
    if family_name in ("sandwich", "v0-looped-sandwich"):
        from tinylab.model.sandwich_model import SandwichModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = SandwichModel(cfg)
        return model, None

    # --- composition family ---
    if family_name == "composition":
        from tinylab.model.composition_model import CompositionModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = CompositionModel(cfg)
        return model, None

    # --- rlt family ---
    if family_name in ("rlt", "v0-rlt"):
        from tinylab.model.rlt_model import RLTModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = RLTModel(cfg)
        return model, None

    # --- coconut family ---
    if family_name in ("coconut", "v0-coconut"):
        from tinylab.model.coconut_model import CoconutModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = CoconutModel(cfg)
        return model, None

    # --- lotus family ---
    if family_name == "lotus":
        from tinylab.model.lotus_model import LotusModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = LotusModel(cfg)
        return model, None

    # --- codi family ---
    if family_name == "codi":
        from tinylab.model.codi_model import CodiModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = CodiModel(cfg)
        return model, None

    # --- simcot family ---
    if family_name == "simcot":
        from tinylab.model.simcot_model import SimCoTModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = SimCoTModel(cfg)
        return model, None

    # --- fprm family ---
    if family_name in ("fprm", "v0-fprm"):
        from tinylab.model.fprm_model import FPRMModel
        from tinylab.config import ModelConfig

        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
        )
        model = FPRMModel(cfg, **cfg_overrides)
        return model, None

    # --- composed models (best_block, chain_pool, spec_router, ultra) ---
    if family_name in ("best_block", "best-block"):
        from tinylab.model.best_block_model import BestBlockModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = BestBlockModel(cfg)
        return model, None

    if family_name in ("chain_pool", "chain-pool"):
        from tinylab.model.chain_pool_model import ChainPoolModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = ChainPoolModel(cfg)
        return model, None

    if family_name in ("spec_router", "spec-router"):
        from tinylab.model.spec_router_model import SpecRouterModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = SpecRouterModel(cfg)
        return model, None

    if family_name == "ultra":
        from tinylab.model.ultra_model import UltraModel
        cfg = ModelConfig(
            d_model=d_model,
            n_layers=n_layers,
            d_ff=max(d_model * 4, 256),
            layer_types=("swa",) * n_layers,
            q_heads=max(1, d_model // 64),
            kv_heads=1,
            vocab_size=512,
            readout="tied",
            act="relu2",
            **cfg_overrides,
        )
        model = UltraModel(cfg)
        return model, None

    raise ValueError(f"Unknown family: {family_name}")
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python -c "
from tinylab.bench.suites.bench_all_families import build_model
m, mask = build_model('v0', d_model=32, n_layers=2)
print('v0 built:', type(m).__name__, 'mask:', type(mask).__name__)
m, mask = build_model('v1', d_model=32, n_layers=2)
print('v1 built:', type(m).__name__, 'mask:', mask)
m, mask = build_model('v2', d_model=32, n_layers=2)
print('v2 built:', type(m).__name__, 'mask:', mask)
"
```
Expected: prints v0 built Model mask, v1 built V1Model mask None, v2 built V2Model mask None.

**Constraints:** Do not add any new dependencies. Import lazily per branch to avoid circular imports. Handle both catalog names (e.g., "best_block" and "best-block").

**SAFETY:** This benchmark script runs on CPU only. It does NOT interact with `logs/`, `wandb-data/`, or `bench/experiments_grid_all.yaml`. It creates its own `tinylab/bench/all_families.jsonl` output. The script is completely isolated from the active `make train-all` and `m2r.train` processes running in the same directory.

---

### Task 1.3: Implement 4-axis measurement (tok/s, loss, L3, tps/lps)

**Objective:** Add `measure_4_axes()` that runs a training step and measures throughput, loss, and L3 cache.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/bench_all_families.py`

**Code (complete, copy-paste):**

```python
def measure_4_axes(
    model: Any,
    mask: Any | None,
    seq_len: int,
    vocab_size: int = 512,
    batch_size: int = 4,
    steps: int = 5,
) -> dict[str, float]:
    """Run training steps and measure all 4 axes.

    Returns dict with keys: tok_s, loss_per_step, l3_cache_mb, tps_lps.
    """
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)

    # Generate dummy input
    x = torch.randint(0, vocab_size, (batch_size, seq_len))
    if mask is not None:
        # v0 mask: [batch, seq]
        if mask.dim() == 2:
            mask_input = mask[:, :seq_len]
        else:
            mask_input = mask[:, :, :seq_len, :seq_len]
    else:
        mask_input = None

    # Warmup
    for _ in range(2):
        with torch.no_grad():
            _ = model.body(x, mask_input)

    # Benchmark steps
    t_start = time.perf_counter()
    losses = []
    for _ in range(steps):
        # Forward
        hidden = model.body(x, mask_input)
        logits = model.tied_logits(hidden)
        loss = torch.nn.functional.cross_entropy(
            logits.view(-1, logits.shape[-1]),
            x.view(-1),
            ignore_index=0,
        )
        losses.append(loss.item())

        # Backward
        optimizer.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

    elapsed = time.perf_counter() - t_start

    # Calculate metrics
    total_tokens = batch_size * seq_len * steps
    tok_s = total_tokens / elapsed
    avg_loss = sum(losses) / len(losses) if losses else float("nan")

    # L3 cache estimate: param bytes + activation bytes
    param_bytes = sum(p.numel() * 2 for p in model.parameters())  # bf16
    # Activation estimate: hidden state + attention outputs
    # Rough: batch * seq * d_model * 2 (bf16) * 2 (hidden + attn)
    act_bytes = batch_size * seq_len * model.c.d_model * 4
    l3_cache_mb = (param_bytes + act_bytes) / (1024 * 1024)

    # TPS/LPS ratio
    tps_lps = tok_s / avg_loss if avg_loss > 0 else float("nan")

    return {
        "tok_s": round(tok_s, 2),
        "loss_per_step": round(avg_loss, 6),
        "l3_cache_mb": round(l3_cache_mb, 2),
        "tps_lps": round(tps_lps, 2),
    }
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python -c "
from tinylab.bench.suites.bench_all_families import build_model, measure_4_axes
m, mask = build_model('v0', d_model=32, n_layers=2)
r = measure_4_axes(m, mask, seq_len=128, steps=3)
print(r)
assert 'tok_s' in r and 'loss_per_step' in r
assert r['tok_s'] > 0 and r['loss_per_step'] > 0
print('PASS')
"
```
Expected: prints dict with tok_s, loss_per_step, l3_cache_mb, tps_lps — all finite positive numbers.

**Constraints:** Use `torch.no_grad()` for warmup only. The benchmark loop must include optimizer.step() to measure real training throughput. Handle mask dimension differences between v0 (2D) and v1 (4D).

---

### Task 1.4: Implement inference speed measurement

**Objective:** Add `measure_inference()` that measures body() + tied_logits() forward latency.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/bench_all_families.py`

**Code (complete, copy-paste):**

```python
def measure_inference(
    model: Any,
    mask: Any | None,
    seq_len: int,
    vocab_size: int = 512,
    iters: int = 50,
) -> dict[str, float]:
    """Measure body() + tied_logits() forward latency.

    All model families accept (idx, mask) and return either:
      - [B, T, d_model] (v0, v1, v2, hybrid) — all-token predictions
      - [B, d_model] (RLT, Coconut, Lotus, Codi, SimCoT, FPRM) — single state

    For both cases, inference speed = body() + tied_logits() in one pass.
    This matches how train.py measures inference_tok_s.

    Returns dict with keys: infer_tok_s, infer_latency_s.
    """
    model.eval()

    prompt_len = min(8, seq_len)
    x = torch.randint(0, vocab_size, (1, prompt_len))
    if mask is not None:
        if mask.dim() == 2:
            mask_input = mask[:, :seq_len]
        else:
            mask_input = mask[:, :, :seq_len, :seq_len]
    else:
        mask_input = None

    # Warmup
    with torch.no_grad():
        _ = model.body(x, mask_input)

    # Measure forward + logits over multiple iterations
    times = []
    for _ in range(iters):
        t0 = time.perf_counter()
        with torch.no_grad():
            out = model.body(x, mask_input)
            _ = model.tied_logits(out)
        t1 = time.perf_counter()
        times.append((t1 - t0) * 1000)  # ms

    mean_ms = sum(times) / len(times)
    # tok/s: prompt_len tokens processed per forward pass
    infer_tok_s = prompt_len / (mean_ms / 1000)
    infer_latency_s = mean_ms / 1000

    return {
        "infer_tok_s": round(infer_tok_s, 2),
        "infer_latency_s": round(infer_latency_s, 4),
    }
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python -c "
from tinylab.bench.suites.bench_all_families import build_model, measure_inference
m, mask = build_model('v0', d_model=32, n_layers=2)
r = measure_inference(m, mask, seq_len=128)
print('v0 inference:', r)
assert r['infer_tok_s'] > 0
m2, mask2 = build_model('rlt', d_model=32, n_layers=2)
r2 = measure_inference(m2, mask2, seq_len=128)
print('rlt inference:', r2)
assert r2['infer_tok_s'] > 0
print('PASS')
"
```
Expected: prints inference dicts for both v0 and rlt with infer_tok_s > 0.

**Constraints:** Both 1D-body and 2D-body families share the same measurement pattern: one `body()` + one `tied_logits()`. Do not attempt autoregressive generation — that is a separate concern. The `infer_tok_s` metric reflects how many input tokens are processed per forward pass.

---

### Task 1.5: JSONL output + CLI main loop

**Objective:** Wire everything together: iterate over all families × seq lengths, collect results, write JSONL.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/bench/suites/bench_all_families.py`

**Code (complete, copy-paste):**

```python
def main():
    args = parse_args()

    if args.smoke:
        d_model = 32
        n_layers = 1
        seq_lens = [128]
        steps = 2
    else:
        d_model = args.d_model
        n_layers = args.n_layers
        seq_lens = args.seq_len
        steps = args.steps

    from tinylab.catalog import FAMILIES, MODEL_FIELDS

    output_path = Path(args.output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    jsonl_path = output_path / "all_families.jsonl"

    results = []
    families_to_bench = [f.name for f in FAMILIES if f.trainable]

    print("=" * 70)
    print(f"Unified Component Bench: {len(families_to_bench)} families × {len(seq_lens)} seq lengths")
    print(f"d_model={d_model}, n_layers={n_layers}, steps={steps}")
    print(f"Output: {jsonl_path}")
    print("=" * 70)

    for family_name in families_to_bench:
        overrides = MODEL_FIELDS.get(family_name, {})
        print(f"\n[{family_name}]")

        for seq_len in seq_lens:
            print(f"  seq_len={seq_len}...", end=" ", flush=True)
            try:
                model, mask = build_model(family_name, d_model, n_layers, overrides)
                param_count = sum(p.numel() for p in model.parameters())

                axes = measure_4_axes(model, mask, seq_len, steps=steps)
                infer = measure_inference(model, mask, seq_len)

                row = {
                    "family": family_name,
                    "seq_len": seq_len,
                    "d_model": d_model,
                    "n_layers": n_layers,
                    "param_count": param_count,
                    "tok_s": axes["tok_s"],
                    "loss_per_step": axes["loss_per_step"],
                    "l3_cache_mb": axes["l3_cache_mb"],
                    "tps_lps": axes["tps_lps"],
                    "infer_tok_s": infer["infer_tok_s"],
                    "infer_latency_s": infer["infer_latency_s"],
                }
                results.append(row)

                # Geometric mean of training and inference speed
                five_axis = (axes["tok_s"] * infer["infer_tok_s"]) ** 0.5
                print(f"tok_s={axes['tok_s']:>8.1f}  loss={axes['loss_per_step']:.4f}  "
                      f"l3={axes['l3_cache_mb']:>6.1f}MB  "
                      f"infer={infer['infer_tok_s']:>8.1f}  "
                      f"5axis={five_axis:>.1f}")

            except Exception as e:
                print(f"FAILED: {e}")
                results.append({
                    "family": family_name,
                    "seq_len": seq_len,
                    "d_model": d_model,
                    "n_layers": n_layers,
                    "status": "FAIL",
                    "error": str(e),
                })

    # Write JSONL
    with open(jsonl_path, "w") as f:
        for row in results:
            f.write(json.dumps(row) + "\n")

    print(f"\n{'=' * 70}")
    print(f"Wrote {len(results)} rows to {jsonl_path}")
    print(f"{'=' * 70}")
    return results


if __name__ == "__main__":
    main()
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python tinylab/bench/suites/bench_all_families.py --smoke
```
Expected: prints bench results for each trainable family at d=32, layers=1, seq=128, exits with 0. All families should print tok_s, loss, and inference numbers.

**Constraints:** Catch exceptions per-family so one failure doesn't stop the whole run. Write JSONL (one JSON object per line) for downstream consumption by `select_fastest.py`.

---

## Phase 2: Makefile Integration

### Task 2.1: Add `bench-all` Makefile target

**Objective:** Add `bench-all` target that runs the new unified bench plus existing component benches.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/m2r/Makefile`

**Code (patch):**

Add to `.PHONY` line (add `bench-all bench-smoke-all`):

```makefile
# Old .PHONY line:
.PHONY: train train-all train-all-smoke bench bench-quick bench-smoke bench-speed bench-layers bench-v1 dry-run rlt-grid rlt-grid-1m rlt-grid-smoke train-full train-fast clean

# New .PHONY line:
.PHONY: train train-all train-all-smoke bench bench-quick bench-smoke bench-speed bench-layers bench-v1 bench-all bench-smoke-all dry-run rlt-grid rlt-grid-1m rlt-grid-smoke train-full train-fast clean
```

Add new targets after `bench-v1:` block (after line 129):

```makefile
bench-all:
	@echo ""
	@echo "=== Unified bench: all families × all seq lengths ==="
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --seq-len 512 1024 2048 --d-model 64 --n-layers 2
	@echo ""
	@echo "=== Component bench: v0 layers ==="
	$(UV_RUN) -m m2r.bench.suites.bench_layers --seq-len 512 1024 2048
	@echo ""
	@echo "=== Component bench: v1 layers ==="
	$(UV_RUN) -m m2r.bench.suites.bench_v1 --seq-len 512 1024 2048
	@echo ""
	@echo "=== 4-axis component bench ==="
	$(UV_RUN) -m m2r.bench.suites.four_axis_component
	@echo ""
	@echo "=== All benchmarks complete ==="
	@echo "Results: tinylab/bench/all_families.jsonl"

bench-smoke-all:
	@echo ""
	@echo "=== Smoke bench: all families (tiny dims) ==="
	$(UV_RUN) -m m2r.bench.suites.bench_all_families --smoke
	@echo ""
	@echo "=== Smoke: v0 layers ==="
	$(UV_RUN) -m m2r.bench.suites.bench_layers --seq-len 64 128
	@echo ""
	@echo "=== Smoke: v1 layers ==="
	$(UV_RUN) -m m2r.bench.suites.bench_v1 --seq-len 64 128
	@echo ""
	@echo "=== All smoke benchmarks complete ==="
	@echo "Results: tinylab/bench/all_families.jsonl"
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
make bench-smoke-all
```
Expected: runs all smoke benches, exits 0, writes JSONL.

**Constraints:** Do not change existing targets. `bench-all` is additive. The `bench-smoke-all` target uses `--smoke` flag for tiny dims (d=32, layers=1, seq=128).

**SAFETY:** These Makefile targets do NOT touch `logs/`, `wandb-data/`, or `bench/experiments_grid_all.yaml`. They are fully isolated from the active `make train-all` and `m2r.train` processes. The new benches run in parallel with training — no file conflicts, no shared state.

---

### Task 2.2: Update `bench-smoke` to include new benches

**Objective:** Add `bench_all_families` and `four_axis_component` to the existing `bench-smoke` target.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/m2r/Makefile`

**Code (patch):**

Change the `bench-smoke` target (around line 74-80):

```makefile
# Old:
bench-smoke: bench-speed bench-layers bench-v1
	@echo ""
	@echo "=== Benchmark smoke complete ==="
	@echo "NOTE: BBH, MuSR, ARC-Challenge require lm-eval-harness integration."
	@echo "      Current benches are speed/throughput only."

# New:
bench-smoke: bench-speed bench-layers bench-v1
	@echo ""
	@echo "=== Benchmark smoke complete ==="
	@echo "NOTE: BBH, MuSR, ARC-Challenge require lm-eval-harness integration."
	@echo "      Current benches are speed/throughput only."
	@echo "      For all families: make bench-smoke-all"
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
make bench-smoke
```
Expected: same output as before, plus "For all families: make bench-smoke-all" message.

**Constraints:** Minimal change. Only update the help message, do not restructure existing targets.

---

## Phase 3: Tests

### Task 3.1: Write tests for `bench_all_families.py`

**Objective:** Write pytest tests that verify the bench script runs, outputs valid JSONL, and produces finite numbers.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/m2r/tests/test_bench_all_families.py`

**Code (complete, copy-paste):**

```python
"""Tests for bench_all_families.py — smoke tests, not performance assertions."""
from __future__ import annotations

import json
import tempfile
from pathlib import Path

import pytest
import torch


class TestBuildModel:
    """Test that build_model() constructs each family."""

    @pytest.mark.parametrize("family_name", [
        "v0", "v1", "v2", "hybrid",
        "sandwich", "composition", "rlt", "coconut",
        "lotus", "codi", "simcot", "fprm",
        "best_block", "chain_pool", "spec_router", "ultra",
    ])
    def test_build_model_exists(self, family_name: str):
        from tinylab.bench.suites.bench_all_families import build_model
        model, mask = build_model(family_name, d_model=32, n_layers=2)
        assert model is not None
        assert hasattr(model, "body")
        assert hasattr(model, "tied_logits")

    def test_build_model_v0_has_mask(self):
        from tinylab.bench.suites.bench_all_families import build_model
        model, mask = build_model("v0", d_model=32, n_layers=2)
        assert mask is not None

    def test_build_model_v1_no_mask(self):
        from tinylab.bench.suites.bench_all_families import build_model
        model, mask = build_model("v1", d_model=32, n_layers=2)
        assert mask is None

    def test_build_model_unknown_raises(self):
        from tinylab.bench.suites.bench_all_families import build_model
        with pytest.raises(ValueError, match="Unknown family"):
            build_model("nonexistent", d_model=32, n_layers=2)


class TestMeasure4Axes:
    """Test 4-axis measurement produces valid numbers."""

    def test_4_axes_v0(self):
        from tinylab.bench.suites.bench_all_families import build_model, measure_4_axes
        model, mask = build_model("v0", d_model=32, n_layers=2)
        result = measure_4_axes(model, mask, seq_len=128, steps=3)
        assert result["tok_s"] > 0
        assert result["loss_per_step"] > 0
        assert result["l3_cache_mb"] >= 0
        assert result["tps_lps"] > 0

    def test_4_axes_v1(self):
        from tinylab.bench.suites.bench_all_families import build_model, measure_4_axes
        model, mask = build_model("v1", d_model=32, n_layers=2)
        result = measure_4_axes(model, mask, seq_len=128, steps=3)
        assert result["tok_s"] > 0
        assert result["loss_per_step"] > 0


class TestMeasureInference:
    """Test inference measurement."""

    def test_inference_v0(self):
        """v0 body() returns [B, T, d] — all-token predictions."""
        from tinylab.bench.suites.bench_all_families import build_model, measure_inference
        model, mask = build_model("v0", d_model=32, n_layers=2)
        result = measure_inference(model, mask, seq_len=128)
        assert result["infer_tok_s"] > 0
        assert result["infer_latency_s"] > 0

    def test_inference_rlt(self):
        """RLT body() returns [B, d] — single hidden state."""
        from tinylab.bench.suites.bench_all_families import build_model, measure_inference
        model, mask = build_model("rlt", d_model=32, n_layers=2)
        result = measure_inference(model, mask, seq_len=128)
        assert result["infer_tok_s"] > 0
        assert result["infer_latency_s"] > 0

    def test_inference_lotus(self):
        """Lotus multi-chain latent model."""
        from tinylab.bench.suites.bench_all_families import build_model, measure_inference
        model, mask = build_model("lotus", d_model=32, n_layers=2)
        result = measure_inference(model, mask, seq_len=128)
        assert result["infer_tok_s"] > 0


class TestEndToEnd:
    """Test full run with --smoke flag."""

    def test_run_smoke(self):
        from tinylab.bench.suites.bench_all_families import main
        import sys
        from io import StringIO

        old_argv = sys.argv
        old_stdout = sys.stdout
        try:
            sys.argv = ["bench_all_families", "--smoke"]
            sys.stdout = StringIO()
            results = main()
            assert len(results) > 0
        finally:
            sys.argv = old_argv
            sys.stdout = old_stdout

    def test_jsonl_output(self):
        from tinylab.bench.suites.bench_all_families import main
        import sys
        import tempfile

        old_argv = sys.argv
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                sys.argv = ["bench_all_families", "--smoke", "--output-dir", tmpdir]
                results = main()
                jsonl_path = Path(tmpdir) / "all_families.jsonl"
                assert jsonl_path.exists()
                # Read and validate each line
                with open(jsonl_path) as f:
                    lines = f.readlines()
                assert len(lines) > 0
                for line in lines:
                    row = json.loads(line)
                    assert "family" in row
                    assert "tok_s" in row
                    assert "loss_per_step" in row
        finally:
            sys.argv = old_argv
```

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run pytest m2r/tests/test_bench_all_families.py -v
```
Expected: all tests pass (20+ tests across build, 4-axis, inference, and end-to-end).

**Constraints:** Use `--smoke` flag in all tests to keep runtime fast. Do not assert specific throughput values — only that numbers are finite and positive.

---

### Task 3.2: Verify end-to-end

**Objective:** Run `make bench-smoke-all` and verify JSONL output.

**Files:**
- No code changes. Verify existing targets.

**Verification:** Run:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
make bench-smoke-all
cat tinylab/bench/all_families.jsonl | head -5
```
Expected: bench-smoke-all completes, JSONL file exists with valid JSON lines containing family, tok_s, loss_per_step, l3_cache_mb, tps_lps, infer_tok_s, infer_latency_s.

**Constraints:** This is a smoke test only. Full `bench-all` with production seq lengths is too slow for CI.

---

## Phase N: Refactor Review

Dispatch a refactor review subagent. Re-read every modified file, check for:
- DRY violations (repeated config building per family)
- Naming consistency with existing bench scripts
- Error handling completeness
- Documentation clarity
- Write `.hermes/plans/[PLAN_SLUG]_refactor_plan.md`

---

## Phase N+1: Refactor Implementation

Apply refactor findings: fix nits, improve error messages, consolidate repeated config building into a helper if needed. Re-verify all tests pass. Write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.

**Final deliverables:**
- `tinylab/bench/suites/bench_all_families.py` — unified bench script
- `tinylab/bench/suites/four_axis_component.py` — extended with `--seq-len` override
- `m2r/Makefile` — new `bench-all` and `bench-smoke-all` targets
- `m2r/tests/test_bench_all_families.py` — full test coverage
- `tinylab/bench/all_families.jsonl` — output from `make bench-smoke-all`
