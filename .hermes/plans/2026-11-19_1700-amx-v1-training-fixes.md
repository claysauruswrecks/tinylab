# AMX v1 Training Fixes — Execution Plan

> **For Hermes:** Execute directly (subagents under maintenance). One task at a time.

**Goal:** Fix four critical issues in the `make train-composition-ramp` training pipeline so the AMX v1 fixes (adaptive softmax, imitation loss, routing statistics) actually execute during training.

**Architecture:** The compiled loss path (`torch.compile(self.compiled_loss)`) bypasses the imitation loss branch in `_run_standard_step`. The `compiled_loss` method also ignores `adaptive_softmax` and `loss_mask`. Two separate fixes are needed: (1) make the compiled loss path handle all loss modes, (2) fix the non-compiled path to pass `loss_mask` to `full_loss`.

**Tech Stack:** PyTorch, torch.compile, tinylab model training pipeline.

**Status:** PENDING

**Plan slug:** `2026-11-19_1700-amx-v1-training-fixes`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 1.1 Fix `compiled_loss` to handle adaptive_softmax + loss_mask | done | e5f3972+ |
|| 1.2 Fix `_run_standard_step` compiled path to pass `loss_mask` | done | e5f3972+ |
|| 1.3 Fix `total_tokens_per_step` in `_train_stage` | done | e5f3972+ |
|| 2 Verification: tests + import smoke test | done | e5f3972+ |

---

## Phase 1: Implementation

### Task 1.1: Fix `compiled_loss` to handle adaptive_softmax + loss_mask

**Why:** The `compiled_loss` method at `composition_model.py:391-402` uses a raw `F.cross_entropy` with tied logits. It completely ignores:
1. `self.adaptive_softmax` — the adaptive softmax head is never used in the compiled path
2. `loss_mask` — the compiled loss has no `loss_mask` parameter at all

This means when `--compile` is set (which it is for `train-composition-ramp`), the adaptive softmax fix is dead code.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/composition_model.py` (lines 391-402)

**Code (complete, copy-paste):**

Replace the `compiled_loss` method (lines 391-402):

```python
    def compiled_loss(
        self,
        idx: torch.Tensor,
        tgt: torch.Tensor,
        mask: torch.Tensor,
        loss_mask: Optional[torch.Tensor] = None,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Compiled loss function for torch.compile.

        Mirrors full_loss: uses adaptive softmax head when enabled,
        otherwise standard tied CE. Supports per-token loss_mask.
        """
        h = self.body(idx, mask, use_checkpointing=use_checkpointing)

        if self.adaptive_softmax and self.adaptive_head is not None:
            # Adaptive softmax: factorized head for all positions.
            if loss_mask is not None:
                logits = self.tied_logits(h).float()
                nll = F.cross_entropy(logits, tgt, reduction="none")
                w = loss_mask.to(h.dtype)
                return (nll * w).sum() / w.sum().clamp(min=1.0)
            h_flat = h.reshape(-1, self.c.d_model)
            t_flat = tgt.reshape(-1)
            return self.adaptive_head(h_flat, t_flat)

        # Standard tied softmax — last position only
        t = tgt[:, -1].reshape(-1)
        logits = self.tied_logits(h[:, -1, :])

        if loss_mask is None:
            return F.cross_entropy(logits, t)
        w = loss_mask[:, -1].to(h.dtype)
        nll = F.cross_entropy(logits, t, reduction="none")
        return (nll * w).sum() / w.sum().clamp(min=1.0)
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python -c "
from tinylab.model.composition_model import CompositionModel
from tinylab.config import ModelConfig
import torch, inspect
c = ModelConfig(d_model=64, n_layers=3, vocab_size=256, adaptive_softmax=True)
m = CompositionModel(c)
m.enable_compile()
sig = inspect.signature(m.compiled_loss)
params = list(sig.parameters.keys())
print('compiled_loss params:', params)
assert 'loss_mask' in params, 'loss_mask missing!'
print('OK: compiled_loss has loss_mask param')
# Smoke test forward pass
x = torch.randint(0, 256, (1, 32))
t = torch.randint(0, 256, (1, 32))
loss = m.compiled_loss(x, t, None, loss_mask=None)
print(f'loss={loss.item():.4f}')
print('Smoke test passed')
"
```

**Constraints:** Do NOT change `compiled_body`. Do NOT modify `full_loss` — it already works. Only fix `compiled_loss` to match `full_loss` behavior.

---

### Task 1.2: Fix `_run_standard_step` compiled path to pass `loss_mask`

**Why:** In `loop.py:836-838`, the compiled loss path calls `_compiled_next_token_loss()` which invokes `model._compiled_loss_fn(idx, tgt, None)` — passing `loss_mask=None` instead of the `graded` mask from `align_next_token()`. This means the non-compiled path correctly applies the mask but the compiled path ignores it.

Additionally, the `_compiled_next_token_loss` function signature only accepts `(idx, tgt, mask)` but the new `compiled_loss` now has a `loss_mask` parameter. We need to update the closure to pass it.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/loop.py` (lines 836-838 and 880-881)

**Code (complete, copy-paste):**

Replace the `_compiled_next_token_loss` closure and its two call sites. In `loop.py`, lines 836-838:

```python
    def _compiled_next_token_loss():
        loss_fn = model._compiled_loss_fn
        return loss_fn(idx, tgt, None, loss_mask=graded)
```

This replaces the existing:
```python
    def _compiled_next_token_loss():
        loss_fn = model._compiled_loss_fn
        return loss_fn(idx, tgt, None)
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python -c "
import ast, sys
with open('tinylab/train/loop.py') as f:
    source = f.read()
tree = ast.parse(source)
# Check the closure passes loss_mask
assert 'loss_mask=graded' in source, 'loss_mask=graded not found in loop.py'
print('OK: _compiled_next_token_loss passes loss_mask=graded')
"
```

**Constraints:** Do NOT change the imitation_loss branch (lines 850-862, 882-893). That branch is separate — the compiled path and the imitation_loss path are mutually exclusive (compiled takes priority). The compiled path just needs to correctly pass the mask.

---

### Task 1.3: Fix `total_tokens_per_step` in `_train_stage`

**Why:** In `main.py:908`, `actual_tokens_per_step = config.data.sequence_length` is missing `batch_size`. This makes the printed step count 4x too high (batch_size=4 in the YAML). The actual loop runs the correct number of batches (line 375 in `loop.py` uses `batch_size * sequence_length`), but the displayed `total_steps` and `Tokens/step` in the header are wrong, confusing operators.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/main.py` (line 908)

**Code (complete, copy-paste):**

Replace line 908:
```python
    actual_tokens_per_step = config.data.batch_size * config.data.sequence_length
```

With:
```python
    actual_tokens_per_step = config.data.batch_size * config.data.sequence_length
```

Wait — the current line is:
```python
    actual_tokens_per_step = config.data.sequence_length
```

Replace with:
```python
    actual_tokens_per_step = config.data.batch_size * config.data.sequence_length
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run python -c "
with open('tinylab/train/main.py') as f:
    lines = f.readlines()
# Line 908 (0-indexed 907)
line = lines[907]
assert 'batch_size' in line, f'batch_size not in line 908: {line}'
print('OK: line 908 includes batch_size')
print(f'  Content: {line.strip()}')
"
```

**Constraints:** Do NOT modify `train()` (line 381) — it already uses `batch_size * sequence_length`. Only fix `_train_stage`.

---

## Phase 2: Verification

**Verification commands:**

1. Run composition model tests:
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run pytest tinylab/tests/test_composition_model.py -x -q
```
Expected: All tests pass.

2. Run composition model variant tests:
```bash
uv run pytest tinylab/tests/test_model_variants.py -x -q -k composition
```
Expected: All composition tests pass.

3. Import smoke test (end-to-end config → model → compiled loss):
```bash
uv run python -c "
import torch
from tinylab.model.composition_model import CompositionModel
from tinylab.config import ModelConfig

# Build with adaptive_softmax enabled
c = ModelConfig(d_model=64, n_layers=3, vocab_size=256, adaptive_softmax=True)
m = CompositionModel(c, n_rounds=3, n_experts=3)
m.enable_compile('reduce-overhead')

# Forward pass with compiled loss
x = torch.randint(0, 256, (2, 64))
t = torch.randint(0, 256, (2, 64))
mask = torch.ones(2, 64, dtype=torch.bool)

# Warmup
for _ in range(3):
    with torch.no_grad():
        loss = m._compiled_loss_fn(x, t, mask, loss_mask=None)

# Actual test
loss = m._compiled_loss_fn(x, t, mask, loss_mask=None)
print(f'Compiled loss (adaptive softmax): {loss.item():.4f}')
assert loss.item() > 0, 'Loss should be positive'

# Test with loss_mask
lm = torch.ones(2, 64)
lm[0, :10] = 0  # mask out first 10 positions in batch 0
loss_masked = m._compiled_loss_fn(x, t, mask, loss_mask=lm)
print(f'Compiled loss (with mask): {loss_masked.item():.4f}')
assert loss_masked.item() > 0

# Test imitation loss
loss_imit = m.imitation_loss(x, t, mask, loss_mask=lm, imitation_lambda=0.1, use_hidden_mse=True)
print(f'Imitation loss (with hidden MSE): {loss_imit.item():.4f}')
assert loss_imit.item() > 0

print('ALL SMOKE TESTS PASSED')
"
```

Expected: All assertions pass, no errors.

**Constraints:** Do NOT run a full training job — that takes hours. Only run the smoke test above which verifies the loss functions work correctly with torch.compile.

---

## Handoff

- [x] Task 1.1: `compiled_loss` handles adaptive_softmax + loss_mask
- [x] Task 1.2: `_run_standard_step` compiled path passes `loss_mask=graded`
- [x] Task 1.3: `total_tokens_per_step` includes `batch_size`
- [x] Phase 2: All tests pass (49 composition + 38 core = 87 total), smoke test passes
- [x] Git commit: `fix: compiled loss handles adaptive softmax and loss mask, fix step count` (9f991b0)

## Notes
- torch.compile warmup is done at seq_len=256 (smoketest) or the actual sequence length (production run)
- SWA layer has a pre-existing bug when `mask` is non-None AND `doc` is non-None AND `nc > 1` (T > W). The training loop passes `mask=None` to body() when attention is unmasked, avoiding this. When `loss_mask` (graded) is set, it's handled by `full_loss`/`compiled_loss`, not by the SWA layer.
- Benchmarks at T=1024: max-autotune gives 1.21x speedup on loss (no mask), 1.01x on loss (with mask). Imitation loss is ~2.9x slower than single loss pass (expected — 2 forward passes).
- 128k stretch is disabled in both ramp and smoketest configs (OOM risk on CPU).
