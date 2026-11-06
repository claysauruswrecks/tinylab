# Training Instrumentation Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Add comprehensive instrumentation to the training loop to track time and memory spent on any arbitrary training run.

**Architecture:** A lightweight `TrainingProfiler` class that hooks into the training loop to record timing and memory usage per step, per component (data_prep, forward, backward, grad_clip, optimizer, validation), and per epoch. Uses only Python stdlib + torch — no psutil, no tracemalloc.

**Tech Stack:** Python `time`, `resource` (cross-platform RSS), `torch.cuda.memory_allocated()` (GPU). No external dependencies.

---

## Phase 0: Plan Review

### Review Instructions
Dispatch a review subagent to verify the plan against actual source code before any implementation. The subagent should:

1. Read `tinylab/train/loop.py` to understand the training loop structure.
2. Read `tinylab/train/main.py` to understand how training is orchestrated.
3. Read `tinylab/model/core.py` to understand the model structure.
4. Verify that the proposed instrumentation points are correct and complete.
5. Check that the proposed `TrainingProfiler` class fits cleanly into the existing codebase.
6. Write findings to `.hermes/plans/training-instrumentation_review_notes.md`.
7. If review finds issues, revise the plan (Phase 1).

### Review Checklist
- [x] All instrumentation points are covered (data_prep, forward, backward, grad_clip, optimizer, validation).
- [x] The `TrainingProfiler` class is lightweight and doesn't add significant overhead.
- [x] Memory tracking works for both CPU and GPU.
- [x] Bandwidth tracking removed — not applicable for CPU-only training.
- [x] The profiler integrates cleanly with the existing training loop.
- [x] The profiler can be enabled/disabled via CLI argument.
- [x] All file paths and line numbers are accurate.

---

## Phase 1: Add TrainingProfiler Class

### Task 1.1: Create TrainingProfiler Class
**Objective:** Create a lightweight `TrainingProfiler` class that tracks timing and memory per step and per component. No external dependencies beyond the Python stdlib and torch.

**Files:** Create `tinylab/train/profiler.py`

**Code:**
```python
"""TrainingProfiler — Lightweight instrumentation for training runs.

Tracks time and memory per step, per component (data_prep, forward, backward,
optimizer, validation), and per epoch. Uses only Python stdlib + torch — no
psutil, no tracemalloc.

Can be enabled/disabled via CLI argument ``--profile``.
"""

from __future__ import annotations

import resource
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

import torch


@dataclass
class ComponentMetrics:
    """Metrics for a single training component."""
    name: str
    duration_ms: float = 0.0
    memory_delta_mb: float = 0.0  # RSS change during this component
    # Snapshot fields — set by start_component, consumed by end_component.
    _start_time: float = 0.0
    _start_rss_mb: float = 0.0


@dataclass
class StepMetrics:
    """Metrics for a single training step."""
    step: int
    components: List[ComponentMetrics] = field(default_factory=list)
    total_duration_ms: float = 0.0
    peak_memory_mb: float = 0.0


@dataclass
class TrainingProfiler:
    """Lightweight profiler for training runs.

    Tracks time and memory per step, per component, and per epoch.
    Can be enabled/disabled via CLI argument.
    """
    enabled: bool = False
    step_metrics: List[StepMetrics] = field(default_factory=list)
    epoch_metrics: Dict[int, Dict[str, float]] = field(default_factory=dict)
    current_step: int = 0
    current_epoch: int = 0
    _component_stack: List[ComponentMetrics] = field(default_factory=list)
    _step_start_time: float = 0.0
    _step_start_memory: float = 0.0
    _current_step_metrics: Optional[StepMetrics] = None

    def start_step(self, step: int, epoch: int = 0) -> None:
        """Start tracking a new training step."""
        if not self.enabled:
            return
        self.current_step = step
        self.current_epoch = epoch
        self._step_start_time = time.time()
        self._step_start_memory = self._get_memory_usage()
        self._component_stack = []
        # Create placeholder so end_component has somewhere to append.
        self._current_step_metrics = StepMetrics(step=step)

    def start_component(self, name: str) -> None:
        """Start tracking a component (data_prep, forward, backward, optimizer)."""
        if not self.enabled:
            return
        comp = ComponentMetrics(name=name)
        comp._start_time = time.time()
        comp._start_rss_mb = self._get_memory_usage()
        self._component_stack.append(comp)

    def end_component(self, name: str) -> None:
        """End tracking a component."""
        if not self.enabled or not self._component_stack:
            return

        comp = self._component_stack.pop()
        if comp.name != name:
            return  # Mismatch, skip

        comp.duration_ms = (time.time() - comp._start_time) * 1000
        comp.memory_delta_mb = self._get_memory_usage() - comp._start_rss_mb

        # Append to the current step's component list.
        if self._current_step_metrics is not None:
            self._current_step_metrics.components.append(comp)

    def end_step(self) -> None:
        """End tracking the current step and finalize metrics."""
        if not self.enabled:
            return

        duration = (time.time() - self._step_start_time) * 1000
        peak_mem = self._get_memory_usage() - self._step_start_memory

        if self._current_step_metrics is not None:
            self._current_step_metrics.total_duration_ms = duration
            self._current_step_metrics.peak_memory_mb = peak_mem
            self.step_metrics.append(self._current_step_metrics)
            self._current_step_metrics = None

    def log_step(self) -> None:
        """Log the current step metrics to stdout."""
        if not self.enabled or not self.step_metrics:
            return

        step = self.step_metrics[-1]
        print(f"\n=== Step {step.step} Profiling ===")
        print(f"Total Duration: {step.total_duration_ms:.2f}ms")
        print(f"Peak Memory: {step.peak_memory_mb:.2f}MB")
        for comp in step.components:
            print(f"  {comp.name}: {comp.duration_ms:.2f}ms, "
                  f"{comp.memory_delta_mb:.2f}MB")

    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of all step metrics."""
        if not self.step_metrics:
            return {}

        avg_duration = sum(s.total_duration_ms for s in self.step_metrics) / len(self.step_metrics)
        avg_memory = sum(s.peak_memory_mb for s in self.step_metrics) / len(self.step_metrics)

        return {
            "total_steps": len(self.step_metrics),
            "avg_duration_ms": avg_duration,
            "avg_memory_mb": avg_memory,
        }

    def _get_memory_usage(self) -> float:
        """Get current RSS memory usage in MB (cross-platform, no deps)."""
        if torch.cuda.is_available():
            gpu_mb = torch.cuda.memory_allocated() / 1024 / 1024
        else:
            gpu_mb = 0.0
        # macOS: ru_maxrss is in KB; Linux: in KB.
        rss_kb = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return rss_kb / 1024.0 + gpu_mb

    def stop(self) -> None:
        """Stop the profiler (no-op for this implementation)."""
        pass
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && python -c "from tinylab.train.profiler import TrainingProfiler; p = TrainingProfiler(enabled=True); p.start_step(1); p.start_component('forward'); p.end_component('forward'); p.end_step(); print('OK:', p.get_summary())"
```

**Constraints:**
- The profiler must be lightweight and add < 1% overhead to training.
- Memory tracking uses `resource.getrusage()` (stdlib) + `torch.cuda.memory_allocated()` (GPU). No psutil, no tracemalloc.
- No bandwidth tracking — the codebase runs on CPU only; network I/O is irrelevant for training.
- All fields are properly declared in dataclasses; no dynamic attribute assignment.

---

## Phase 2: Integrate Profiler into Training Loop

### Task 2.1: Add Profiler to Training Loop
**Objective:** Integrate the `TrainingProfiler` into the training loop in `loop.py`.

**Architecture:** The profiler is created in `main.py` (where `args` is available) and passed to `training_loop()` as an optional keyword argument. This avoids modifying the `TrainingSession` dataclass.

**Files:** Modify `tinylab/train/main.py`, `tinylab/train/loop.py`

**Step A — `main.py`:**
Create the profiler before the training loop call and log summary after training. The exact line depends on the current `main.py` structure (around line 303 where `training_loop(TrainingSession(...))` is called).

```python
# Create profiler if enabled
from .profiler import TrainingProfiler
profiler = TrainingProfiler(enabled=getattr(args, "profile", False))

training_loop(
    TrainingSession(...),
    profiler=profiler,
)

# After training completes, log summary
if profiler.enabled and profiler.step_metrics:
    print(f"\n=== Training Profiler Summary ===")
    for s in profiler.step_metrics:
        print(f"  Step {s.step}: {s.total_duration_ms:.1f}ms, "
              f"{s.peak_memory_mb:.1f}MB, "
              f"{len(s.components)} components")
    summary = profiler.get_summary()
    print(f"  Average: {summary.get('avg_duration_ms', 0):.1f}ms, "
          f"{summary.get('avg_memory_mb', 0):.1f}MB")
    profiler.stop()
```

**Step B — `loop.py` imports (top of file):**
```python
from .profiler import TrainingProfiler
```

**Step C — `training_loop()` signature (line 94):**
```python
def training_loop(session: TrainingSession, profiler: TrainingProfiler | None = None) -> None:
```

**Step D — Instrument the main loop body (loop.py:154-329, inside the `for batch in batch_iter:` loop):**

The key insight: `_run_standard_step` and `_run_reasoning_step` return a `loss` tensor. All remaining work (backward, clipping, optimizer) happens in the main loop body. The profiler should wrap these phases.

```python
# After loss is returned from _run_standard_step or _run_reasoning_step (line ~209/210):

# --- backward ---
if profiler is not None:
    profiler.start_component("backward")
loss.backward()
if profiler is not None:
    profiler.end_component("backward")

# --- gradient clipping ---
if config.optim.grad_clip > 0:
    if profiler is not None:
        profiler.start_component("grad_clip")
    torch.nn.utils.clip_grad_norm_(model.parameters(), config.optim.grad_clip)
    if profiler is not None:
        profiler.end_component("grad_clip")

# --- optimizer ---
if profiler is not None:
    profiler.start_component("optimizer")
lr = scheduler.get_lr(step)
for param_group in optimizer.param_groups:
    param_group["lr"] = lr
optimizer.step()
if profiler is not None:
    profiler.end_component("optimizer")

profiler.end_step()
profiler.log_step()

step += 1
```

**Step E — Instrument validation (loop.py:286-327):**
```python
if step > 0 and step % config.train.val_every == 0:
    if profiler is not None:
        profiler.start_component("validation")
    best_val_loss, snap_latency, snap_tok_s, snap_actual_gen = _run_validation(
        step, model, dataset, config, device, run, best_val_loss, ckpt_slug,
        run_name, args, train_start, loss, model_vocab_entropy,
        tok_per_sec, l3_mb, efficiency_ratio, alpha,
        snap_latency, snap_tok_s, snap_actual_gen, stored,
        optimizer, tokens_seen, input_ids, labels, tk_cache,
    )
    if profiler is not None:
        profiler.end_component("validation")
```

**Step F — Instrument `_run_standard_step` (optional, more invasive):**

If fine-grained component tracking is desired inside `_run_standard_step`, add a `profiler` parameter:

```python
def _run_standard_step(model, optimizer, input_ids, labels, loss_mask, args,
                       config, device, amp_dtype, use_cp, use_amp,
                       profiler: TrainingProfiler | None = None) -> torch.Tensor:
    from ..training.next_token import align_next_token, scores_last_position

    if profiler is not None:
        profiler.start_component("data_prep")
    idx, tgt, graded = align_next_token(
        input_ids, labels, loss_mask,
        last_position_only=scores_last_position(model),
    )
    if profiler is not None:
        profiler.end_component("data_prep")

    if profiler is not None:
        profiler.start_component("forward")
    # ... existing forward/loss code unchanged ...
    if profiler is not None:
        profiler.end_component("forward")

    return loss
```

Then update the call site in `training_loop()` (line 197-209) to pass `profiler`.

**Step G — Instrument `_run_reasoning_step` (similar to Step F):**

Add `profiler` parameter and wrap the reasoning generation and loss phases.

**Constraints:**
- The profiler must not interfere with existing training logic (all profiler calls are `if profiler is not None` guards).
- The profiler must be disabled by default (enabled via `--profile` CLI argument).
- Component names: `data_prep`, `forward`, `backward`, `grad_clip`, `optimizer`, `validation`.
- The minimum viable integration is Steps A-E (main loop body only). Steps F-G are optional for fine-grained tracking.

### Task 2.2: Add `--profile` CLI Argument
**Objective:** Add the `--profile` flag to the CLI.

**File:** `tinylab/train/cli.py`

Add to the argument parser:
```python
parser.add_argument(
    "--profile",
    action="store_true",
    default=False,
    help="Enable training profiler (records per-step timing and memory)",
)
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && python -m m2r train --help | grep profile
```

---

## Phase 3: Add Tests

### Task 3.1: Create Profiler Tests
**Objective:** Create tests for the `TrainingProfiler` class.

**Files:** Create `m2r/tests/test_profiler.py`

**Code:**
```python
"""Tests for TrainingProfiler."""

import pytest

from tinylab.train.profiler import TrainingProfiler, ComponentMetrics, StepMetrics


class TestTrainingProfiler:
    """Tests for TrainingProfiler."""

    def test_profiler_enabled(self):
        profiler = TrainingProfiler(enabled=True)
        assert profiler.enabled is True

    def test_profiler_disabled(self):
        profiler = TrainingProfiler(enabled=False)
        assert profiler.enabled is False

    def test_start_end_step(self):
        profiler = TrainingProfiler(enabled=True)
        profiler.start_step(1, 0)
        profiler.end_step()
        assert len(profiler.step_metrics) == 1

    def test_start_end_component(self):
        profiler = TrainingProfiler(enabled=True)
        profiler.start_step(1, 0)
        profiler.start_component("forward")
        profiler.end_component("forward")
        assert len(profiler.step_metrics[0].components) == 1

    def test_multiple_components(self):
        profiler = TrainingProfiler(enabled=True)
        profiler.start_step(1, 0)
        for name in ["data_prep", "forward", "backward", "optimizer"]:
            profiler.start_component(name)
            profiler.end_component(name)
        profiler.end_step()
        assert len(profiler.step_metrics[0].components) == 4
        names = [c.name for c in profiler.step_metrics[0].components]
        assert names == ["data_prep", "forward", "backward", "optimizer"]

    def test_log_step_no_crash(self):
        profiler = TrainingProfiler(enabled=True)
        profiler.start_step(1, 0)
        profiler.start_component("forward")
        profiler.end_component("forward")
        profiler.end_step()
        profiler.log_step()  # Should not raise

    def test_get_summary(self):
        profiler = TrainingProfiler(enabled=True)
        for _ in range(3):
            profiler.start_step(1, 0)
            profiler.start_component("forward")
            profiler.end_component("forward")
            profiler.end_step()
        summary = profiler.get_summary()
        assert summary["total_steps"] == 3
        assert "avg_duration_ms" in summary
        assert "avg_memory_mb" in summary

    def test_disabled_profiler_noop(self):
        profiler = TrainingProfiler(enabled=False)
        profiler.start_step(1, 0)
        profiler.start_component("forward")
        profiler.end_component("forward")
        profiler.end_step()
        assert len(profiler.step_metrics) == 0

    def test_summary_empty(self):
        profiler = TrainingProfiler(enabled=True)
        assert profiler.get_summary() == {}

    def test_stop_no_crash(self):
        profiler = TrainingProfiler(enabled=True)
        profiler.start_step(1, 0)
        profiler.stop()  # Should not raise

    def test_component_metrics_dataclass(self):
        comp = ComponentMetrics(name="test")
        assert comp.name == "test"
        assert comp.duration_ms == 0.0
        assert comp.memory_delta_mb == 0.0
        assert comp._start_time == 0.0
        assert comp._start_rss_mb == 0.0

    def test_step_metrics_dataclass(self):
        step = StepMetrics(step=42)
        assert step.step == 42
        assert step.components == []
        assert step.total_duration_ms == 0.0
        assert step.peak_memory_mb == 0.0
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab && python -m pytest m2r/tests/test_profiler.py -v
```

**Constraints:**
- Tests must be fast and not require GPU.
- Tests must verify all public methods of the `TrainingProfiler` class.
- No external dependencies (psutil, tracemalloc) — the profiler uses only stdlib + torch.

---

## Phase 4: Refactor Review

### Refactor Review Instructions
Dispatch a refactor review subagent to read ALL modified files after implementation. Check for:
1. Duplication, dead code, inconsistencies.
2. Unintended side effects.
3. Performance impact (profiler overhead < 1%).
4. Code style and consistency with existing codebase.
5. Test coverage (all public methods tested).

Writes findings to `.hermes/plans/training-instrumentation_refactor_plan.md`.

---

## Phase 5: Refactor Implementation

### Refactor Implementation Instructions
Dispatch a refactor implementation subagent to apply any fixes found in the refactor review. If no issues found, still re-read every modified file, apply residual nits, re-run verification, and write a real handoff.

---

## Handoff

### Final Checklist
- [ ] `TrainingProfiler` class created and tested.
- [ ] Profiler integrated into training loop.
- [ ] `--profile` CLI argument added.
- [ ] All tests pass.
- [ ] Refactor review completed.
- [ ] Handoff document written.

### Key Findings
- The profiler uses only Python stdlib (`resource`, `time`) + `torch` — no psutil, no tracemalloc.
- Memory tracking uses `resource.getrusage().ru_maxrss` (cross-platform) + `torch.cuda.memory_allocated()` (GPU).
- No bandwidth tracking — the codebase runs on CPU only.
- Component names: `data_prep`, `forward`, `backward`, `grad_clip`, `optimizer`, `validation`.
- Profiler is passed as an optional keyword argument to `training_loop()` — no changes to `TrainingSession` dataclass.

### Git History
- Commit: `feat: add training instrumentation profiler`
- Files: `tinylab/train/profiler.py`, `tinylab/train/loop.py`, `tinylab/train/main.py`, `tinylab/train/cli.py`, `m2r/tests/test_profiler.py`

### Next Steps
- Add support for profiling multiple runs in parallel.
- Add support for exporting profiler data to W&B.
- Consider adding reasoning-mode specific profiling (thought generation, answer loss).
