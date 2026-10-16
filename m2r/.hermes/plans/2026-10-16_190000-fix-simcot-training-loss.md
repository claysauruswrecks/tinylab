---
title: Fix loss_mask and use_checkpointing across all last-position models
date: 2026-10-16
author: couchetard
status: review
---

## Goal

Fix the `loss_mask` and `use_checkpointing` handling across all six last-position models (SimCoT, Coconut, Lotus, Codi, Composition, RLT) so they train correctly with the next-token training loop.

## Problem

All six "last-position" models in `LAST_POSITION_MODELS` (`next_token.py:20-27`) score only `tgt[:, -1]`. This is by design. But five of the six models ignore the `loss_mask` parameter entirely. Only RLTModel handles it.

The training loop in `train.py` calls `model.loss(idx, tgt, mask, loss_mask=graded, use_checkpointing=...)` at lines 824, 838, 1387, 2276, 2290, 2302, 2404, 2413. For v0/v1 `core.py`, `full_loss()` correctly applies weighted loss (`core.py:420-423`). The 2D-body models do not.

**Impact of missing `loss_mask`:**
- SimCoT: `loss_mask` accepted but ignored (lines 174-187, always `F.cross_entropy(logits, t)`)
- Coconut: `loss_mask` accepted but ignored (lines 134-152, always `F.cross_entropy(logits, t)`)
- Lotus: `loss_mask` accepted but ignored (lines 187-200, always `F.cross_entropy(logits, t)`)
- Composition: `loss_mask` accepted but ignored (lines 164-192, always `F.cross_entropy(logits, t)`)
- Codi: `loss_mask` accepted but ignored (lines 135-189, both latent and discovery losses unweighted)
- RLT: `loss_mask` handled with `loss_mask[:, -1].bool()` (lines 255-257)

**Impact of missing `use_checkpointing`:**
All six models accept `use_checkpointing` in `full_loss()` signature but none of their `body()`/`encode()`/`generate_latents()`/`decode()` methods accept it. If the training loop passes `use_checkpointing=True` (which it does at reasoning-mode lines 2276, 2290, 2302, 2314), Python raises `TypeError`.

## Root Cause

The 2D-body models were implemented with a `loss_mask` parameter in the signature for API compatibility with `core.py`, but the parameter was never wired into the loss computation. RLT is the only one that does it right (with `loss_mask[:, -1].bool()`).

## Proposed Approach

Fix each last-position model's `full_loss()` to handle `loss_mask` correctly. Since these models score only `tgt[:, -1]`, the mask should be extracted as `loss_mask[:, -1]` (matching RLT's pattern). Wire `use_checkpointing` through to all internal methods with `False` default.

## Files to Change

- `m2r/model/simcot_model.py` — Fix `full_loss()` + add `use_checkpointing` to `body()`
- `m2r/model/coconut_model.py` — Fix `full_loss()` + add `use_checkpointing` to `body()`
- `m2r/model/lotus_model.py` — Fix `full_loss()` + add `use_checkpointing` to `body()`
- `m2r/model/codi_model.py` — Fix `full_loss()` (two-part loss) + add `use_checkpointing` to `body()`
- `m2r/model/composition_model.py` — Fix `full_loss()` + add `use_checkpointing` to `body()`
- `m2r/model/rlt_model.py` — Add `w.sum().clamp(min=1.0)` guard to `loss_mask` path (missing crash guard)
- `m2r/tests/test_last_position_loss_mask.py` — Create: one test per model, four checks each
- `m2r/train.py` — Fix snapshot generation for 2D-body models (lower priority)

## Tasks

### Task 1: Fix SimCoTModel full_loss() to use loss_mask and use_checkpointing

**Objective:** Make SimCoT's `full_loss()` weight by `loss_mask[:, -1]` and pass `use_checkpointing` to `body()`.

**Files:**
- Modify: `m2r/model/simcot_model.py` lines 174-187

**Step 1: Fix the loss**

Replace lines 174-187:

```python
def full_loss(
    self,
    idx: torch.Tensor,
    tgt: torch.Tensor,
    mask: torch.Tensor,
    loss_mask: Optional[torch.Tensor] = None,
    use_checkpointing: bool = False,
) -> torch.Tensor:
    """Exact softmax loss over vocabulary."""
    h = self.body(idx, mask, use_checkpointing=use_checkpointing)
    t = tgt[:, -1].reshape(-1)
    logits = self.tied_logits(h)
    if loss_mask is None:
        return F.cross_entropy(logits, t)
    w = loss_mask[:, -1].to(h.dtype)  # [B]
    nll = F.cross_entropy(logits, t, reduction="none")  # [B]
    return (nll * w).sum() / w.sum().clamp(min=1.0)
```

**Step 2: Add use_checkpointing to body() and chain through**

Replace `body()` (line 158) and `generate_latents()` (line 99) signatures to accept `use_checkpointing=False`. Thread it through to encoder/decoder block loops. Add wiki comment explaining it is disabled by default.

**Step 3: Verify**

```bash
cd m2r && PYTHONPATH=.. uv run python3 -c "from m2r.model.simcot_model import SimCoTModel; print('OK')"
```

Expected: `OK`

---

### Task 2: Fix CoconutModel full_loss() to use loss_mask and use_checkpointing

**Objective:** Make Coconut's `full_loss()` weight by `loss_mask[:, -1]` and pass `use_checkpointing` through.

**Files:**
- Modify: `m2r/model/coconut_model.py` lines 134-152

**Fix the loss — replace lines 134-152:**

```python
def full_loss(
    self,
    idx: torch.Tensor,
    tgt: torch.Tensor,
    mask: torch.Tensor,
    loss_mask: Optional[torch.Tensor] = None,
    use_checkpointing: bool = False,
) -> torch.Tensor:
    """Exact softmax loss over vocabulary.

    The target is the last token of the input (next-token prediction).
    The model produces [B, d_model] from the latent loop,
    then computes loss against tgt[:, -1] (last position target).
    """
    h = self.body(idx, mask, use_checkpointing=use_checkpointing)  # [B, d_model]
    t = tgt[:, -1].reshape(-1)  # [B]
    logits = self.tied_logits(h)  # [B, vocab]
    if loss_mask is None:
        return torch.nn.functional.cross_entropy(logits, t)
    w = loss_mask[:, -1].to(h.dtype)
    nll = torch.nn.functional.cross_entropy(logits, t, reduction="none")
    return (nll * w).sum() / w.sum().clamp(min=1.0)
```

**Add use_checkpointing to body() and generate_latents()** — same pattern as Task 1 Step 2.

---

### Task 3: Fix LotusModel full_loss() to use loss_mask and use_checkpointing

**Objective:** Make Lotus's `full_loss()` weight by `loss_mask[:, -1]` and pass `use_checkpointing` through.

**Files:**
- Modify: `m2r/model/lotus_model.py` lines 187-200

**Fix the loss — replace lines 187-200:**

```python
def full_loss(
    self,
    idx: torch.Tensor,
    tgt: torch.Tensor,
    mask: torch.Tensor,
    loss_mask: Optional[torch.Tensor] = None,
    use_checkpointing: bool = False,
) -> torch.Tensor:
    """Exact softmax loss over vocabulary."""
    h = self.body(idx, mask, use_checkpointing=use_checkpointing)
    t = tgt[:, -1].reshape(-1)
    logits = self.tied_logits(h)
    if loss_mask is None:
        return F.cross_entropy(logits, t)
    w = loss_mask[:, -1].to(h.dtype)
    nll = F.cross_entropy(logits, t, reduction="none")
    return (nll * w).sum() / w.sum().clamp(min=1.0)
```

**Add use_checkpointing to body(), encode(), and generate_latents()** — same pattern as Task 1 Step 2.

---

### Task 4: Fix CodiModel full_loss() to use loss_mask and use_checkpointing

**Objective:** Make Codi's `full_loss()` weight both the latent loss and the discovery loss by `loss_mask[:, -1]`. Wire `use_checkpointing` through.

**Files:**
- Modify: `m2r/model/codi_model.py` lines 135-189

**IMPORTANT:** Codi's `full_loss()` calls `self.encode(idx, mask)` and `self.generate_latents(h, mask)` directly — it does NOT call `self.body()`. The `use_checkpointing` parameter must be threaded from `full_loss()` into these two direct calls.

**Fix the loss — replace lines 135-189:**

```python
def full_loss(
    self,
    idx: torch.Tensor,
    tgt: torch.Tensor,
    mask: torch.Tensor,
    loss_mask: Optional[torch.Tensor] = None,
    use_checkpointing: bool = False,
) -> torch.Tensor:
    """Loss = CE(latent) + lambda * CE(discovery).

    The target is the last token of the input. Discovery tokens
    are supervised against the same target (vocab prediction).

    Args:
        idx: Token indices [B, T].
        tgt: Target indices [B, T].
        mask: Attention mask.
        loss_mask: Optional per-token mask.
        use_checkpointing: Unused (placeholder for interface compatibility).

    Returns:
        Combined loss scalar.
    """
    h = self.encode(idx, mask)
    _, discovery_states = self.generate_latents(h, mask)

    # Latent loss: cross-entropy on final latent state
    h_final = self.nf(h)
    t = tgt[:, -1].reshape(-1)  # [B]
    logits = self.tied_logits(h_final)  # [B, vocab]

    if loss_mask is None:
        latent_loss = F.cross_entropy(logits, t)
    else:
        w = loss_mask[:, -1].to(h.dtype)  # [B]
        nll = F.cross_entropy(logits, t, reduction="none")  # [B]
        latent_loss = (nll * w).sum() / w.sum().clamp(min=1.0)

    # Discovery loss: average CE over all discovery steps
    if discovery_states:
        disc_logits_list = []
        for ds in discovery_states:
            dl = self.discovery_head(ds)  # [B, vocab]
            disc_logits_list.append(dl)

        # Stack: [n_disc_steps, B, vocab]
        disc_logits_stack = torch.stack(disc_logits_list)

        # Repeat target: [n_disc_steps, B]
        t_expanded = t.unsqueeze(0).expand(disc_logits_stack.shape[0], -1)

        if loss_mask is None:
            disc_loss = F.cross_entropy(
                disc_logits_stack.reshape(-1, self.c.vocab_size),
                t_expanded.reshape(-1),
                ignore_index=-100,
            )
        else:
            # Repeat mask across discovery steps: [n_disc_steps, B]
            w = loss_mask[:, -1].to(h.dtype)  # [B]
            w_expanded = w.unsqueeze(0).expand(disc_logits_stack.shape[0], -1)  # [n_disc_steps, B]
            nll_disc = F.cross_entropy(
                disc_logits_stack.reshape(-1, self.c.vocab_size),
                t_expanded.reshape(-1),
                reduction="none",
                ignore_index=-100,
            )
            # nll_disc is [n_disc_steps * B]; reshape and weight
            nll_disc = nll_disc.reshape(disc_logits_stack.shape[0], -1)  # [n_disc_steps, B]
            w_expanded_2d = w.unsqueeze(0).expand(nll_disc.shape[0], -1)  # [n_disc_steps, B]
            disc_loss = (nll_disc * w_expanded_2d).sum() / w_expanded_2d.sum().clamp(min=1.0)

        loss = latent_loss + self.discovery_lambda * disc_loss
    else:
        loss = latent_loss

    return loss
```

**Add use_checkpointing to body() and generate_latents()** — same pattern as Task 1 Step 2.

---

### Task 5: Fix CompositionModel full_loss() to use loss_mask and use_checkpointing

**Objective:** Make Composition's `full_loss()` weight by `loss_mask[:, -1]` and pass `use_checkpointing` through.

**Files:**
- Modify: `m2r/model/composition_model.py` lines 164-192

**Fix the loss — replace lines 164-192:**

```python
def full_loss(
    self,
    idx: torch.Tensor,
    tgt: torch.Tensor,
    mask: torch.Tensor,
    loss_mask: Optional[torch.Tensor] = None,
    use_checkpointing: bool = False,
) -> torch.Tensor:
    """Exact softmax loss over vocabulary.

    The target is the last token of the input (next-token prediction).
    The model produces [B, T, d_model] from the body,
    then computes loss against tgt[:, -1] (last position target).

    Args:
        idx: Token indices [B, T].
        tgt: Target indices [B, T].
        mask: Attention mask from swa_mask().
        loss_mask: Optional per-token mask for selective loss.
        use_checkpointing: Reserved for future gradient checkpointing.

    Returns:
        Scalar loss tensor.
    """
    h = self.body(idx, mask, use_checkpointing=use_checkpointing)  # [B, T, d_model]
    t = tgt[:, -1].reshape(-1)  # [B] last-token target
    logits = self.tied_logits(h[:, -1, :])  # [B, vocab]
    if loss_mask is None:
        return F.cross_entropy(logits, t)
    w = loss_mask[:, -1].to(h.dtype)  # [B]
    nll = F.cross_entropy(logits, t, reduction="none")  # [B]
    return (nll * w).sum() / w.sum().clamp(min=1.0)
```

**Add use_checkpointing to body()** — same pattern as Task 1 Step 2. Composition's `body()` loops through `self.blocks` which are `Block` instances from `core.py`. The `Block` class already accepts `use_checkpointing` (see `core.py:552-573`).

---

### Task 6: Fix RLTModel loss_mask crash guard

**Objective:** RLT's `loss_mask` handling (lines 255-257) filters logits/target to only masked positions using `loss_mask[:, -1].bool()`. If all mask values are zero, this produces an empty tensor and `F.cross_entropy([], [])` crashes. Add the `w.sum().clamp(min=1.0)` guard that `core.py:423` uses.

**Files:**
- Modify: `m2r/model/rlt_model.py` lines 255-259

**Replace lines 255-259:**

```python
        if loss_mask is not None:
            w = loss_mask[:, -1].to(h.dtype)  # [B]
            nll = F.cross_entropy(logits, target, reduction="none")  # [B]
            return (nll * w).sum() / w.sum().clamp(min=1.0)
```

**NOTE on RLT use_checkpointing:** RLT's `full_loss()` at lines 247-248 directly iterates `self.decoder_blocks` without calling `body()` or `decode()`. The `use_checkpointing` parameter must be threaded into this loop as well. Add `use_checkpointing=False` to `full_loss()` signature (already present) and pass it to each `block(x_t, mask, doc=None)` call. Task 7 wires `encode()` and `decode()` but `full_loss()` bypasses both — the direct block loop in `full_loss()` also needs the parameter.

**Note:** This changes the semantics slightly from filtering to weighted averaging. The filtering approach (`logits[m]`) discards zero-masked positions entirely. The weighted approach keeps all positions but gives zero weight to masked ones. Both produce the same gradient for non-masked positions. The weighted approach is safer (no crash on all-zero mask) and matches `core.py:420-423` exactly.

---

### Task 7: Wire use_checkpointing through all 2D-body models with wiki comments

**Objective:** Add `use_checkpointing=False` parameter to each 2D-body model's `body()`/`encode()`/`generate_latents()`/`decode()` methods. Thread it through to block calls. Add wiki comments explaining why it is disabled by default.

**Files:**
- `m2r/model/simcot_model.py` — `body()`, `generate_latents()`, `encode()`
- `m2r/model/coconut_model.py` — `body()`, `generate_latents()`, `encode()`
- `m2r/model/lotus_model.py` — `body()`, `generate_latents()`, `encode()`
- `m2r/model/codi_model.py` — `body()`, `generate_latents()`, `encode()`
- `m2r/model/composition_model.py` — `body()`
- `m2r/model/rlt_model.py` — `encode()`, `decode()`

**Comment pattern for each model (add to the method docstring or body):**

```python
# Gradient checkpointing (activation checkpointing) is currently disabled.
# Per [[l3-cache-optimization]]: saves ~6x activation memory but costs ~2x
# compute. At seq_len=4096 (default grid config) memory is already fine
# (~127MB activations vs ~2GB at seq_len=16384). Enable when seq_len >= 8192
# or when OOM is observed on limited-memory machines.
# To enable: pass use_checkpointing=True from full_loss() and thread through
# to each block call (see core.py for the pattern).
```

**Implementation detail for each model:**

- **SimCoT:** `body(idx, mask, use_checkpointing=False)` → calls `generate_latents(h=self.encode(idx, mask, use_checkpointing=use_checkpointing), mask=mask)` → `generate_latents` passes `use_checkpointing` to each `decoder_blocks[i](x, mask, doc)` call
- **Coconut:** `body(idx, mask, use_checkpointing=False)` → calls `encode()` and `generate_latents()` with `use_checkpointing` threaded through
- **Lotus:** Same as Coconut
- **Codi:** `full_loss()` calls `encode(idx, mask, use_checkpointing=use_checkpointing)` and `generate_latents(h, mask, use_checkpointing=use_checkpointing)` directly (does not go through `body()`). `body()` also needs the parameter for forward() callers.
- **Composition:** `body(idx, mask, use_checkpointing=False)` → passes `use_checkpointing` to each `block(x, mask, doc)` call (Block class from core.py already accepts it)
|- **RLT:** `full_loss()` directly iterates `self.decoder_blocks` (bypasses body/decode) — pass `use_checkpointing` to each `block(x_t, mask, doc=None)` call in the loop. `encode(idx, mask, use_checkpointing=False)` → passes to `encoder_blocks[i]`; `decode(targets, mask, teacher_forcing=True, use_checkpointing=False)` → passes to `decoder_blocks[i]`.

---

### Task 8: Write tests for all last-position models

**Objective:** Verify `loss_mask` handling for all six models.

**Files:**
- Create: `m2r/tests/test_last_position_loss_mask.py`

**Pattern:** One test per model. Each test checks:

1. **Unweighted CE:** Loss without `loss_mask` is a valid finite loss. For models where `body()` path matches `full_loss()` path (simcot, coconut, lotus, composition), verify against manual CE. For RLT (where `full_loss()` bypasses `body()`), verify the loss is finite and less than any reasonable upper bound.

2. **Weighted CE:** Loss with partial `loss_mask` is less than or equal to loss without mask (masked positions contribute zero). This is the universal invariant that holds for all models regardless of internal architecture.

3. **All-zero mask:** Loss with `loss_mask` of all zeros returns `0.0` — the `clamp(min=1.0)` guard prevents division by zero; `(nll * 0).sum() / 1.0 = 0.0`.

4. **Valid gradients:** `loss.backward()` produces non-NaN gradients for all parameters.

**NOTE on RLT verification:** RLT's `full_loss()` does NOT call `body()`. It calls `encode()` directly, then manually loops `decoder_blocks` once. The `body()` method calls `decode()` which loops over all T tokens. For RLT, the test cannot verify expected logits via `body()` — it must verify loss behavior indirectly (e.g., that loss with mask < loss without mask when some positions are masked out, and that gradients are valid). The three universal tests (all-zero mask → 0.0, valid gradients, loss decreases with mask) still apply.

**Test scaffold:**

```python
import pytest
import torch
import torch.nn.functional as F
from m2r.config import ModelConfig
from m2r.model.simcot_model import SimCoTModel
from m2r.model.coconut_model import CoconutModel
from m2r.model.lotus_model import LotusModel
from m2r.model.codi_model import CodiModel
from m2r.model.composition_model import CompositionModel
from m2r.model.rlt_model import RLTModel

MODELS = [
    ("simcot", lambda c: SimCoTModel(c)),
    ("coconut", lambda c: CoconutModel(c)),
    ("lotus", lambda c: LotusModel(c)),
    ("codi", lambda c: CodiModel(c)),
    ("composition", lambda c: CompositionModel(c)),
    ("rlt", lambda c: RLTModel(c)),
]

BASE_CONFIG = ModelConfig(
    vocab_size=256, d_model=64, d_ff=128, q_heads=4, kv_heads=4,
    d_head=16, n_layers=2, window=32, logit_bias="none",
    readout="tied", adaptive_softmax=False, rms_eps=1e-5,
)


@pytest.fixture
def swa_mask():
    from m2r.model.swa import swa_mask
    return swa_mask
```

---

### Task 9: Fix snapshot generation for 2D-body models (lower priority)

**Objective:** Make snapshot generation produce meaningful output for last-position models.

**Files:**
- Modify: `m2r/train.py` — 2D-body generation path in `full_io_snapshot()`

**Step 1:** When `is_2d_body` is True, skip the generation loop and set `gen_text = "[2D-body: no autoregressive generation]"`.

**Step 2:** Update the snapshot display to note that 2D-body models don't support generation.

**Note:** Per the wiki log (Oct 17), 2D-body models currently produce garbled repeated tokens (`"vasvasvas"`, `"ributionribution"`) because they collapse to degenerate state. This is a UX fix, not a correctness fix.

---

## Risks and Tradeoffs

1. **`loss_mask[:, -1]` is the right pattern.** RLT already does `loss_mask[:, -1].bool()`. All other last-position models should follow this same pattern since they only score `tgt[:, -1]`.

2. **Architecture mismatch is by design.** All six models in `LAST_POSITION_MODELS` are intentionally sequence-to-one. The `loss_mask` fix makes them trainable with proper grading, but they will always have weaker gradient signal than v0/v1 because the gradient only flows through one position.

3. **`use_checkpointing` is disabled by default.** All six 2D-body models wire the parameter through but default to `False`. The parameter is accepted in the signature for API compatibility but not activated. Comments point to `l3-cache-optimization` for the trade-off: ~6x activation memory saved vs ~2x compute cost. Enable when `seq_len >= 8192` or when OOM is observed. See `core.py` for the Block-level checkpointing pattern.

4. **CompositionModel is the odd one out.** It returns `[B, T, d_model]` from `body()` but only scores `h[:, -1]`. This means the body produces full-sequence hidden states but discards all but the last. The `loss_mask[:, -1]` fix still applies.

5. **Codi discovery loss mask.** The `loss_mask[:, -1]` mask is repeated across discovery steps to match the `[n_disc_steps * B, vocab]` flattened shape. This is correct because discovery also scores `tgt[:, -1]` at every step.

6. **RLT semantics change.** The RLT fix changes from filtered CE (`logits[m]`) to weighted CE `(nll * w).sum() / w.sum()`. Both produce the same gradient for non-masked positions. The weighted approach is safer (no crash on all-zero mask) and matches `core.py:420-423` exactly.

7. **Snapshot generation for 2D-body models is broken by design.** `full_io_snapshot()` calls `model.body(generated, None)` repeatedly for 2D-body models, which is meaningless. The fix is to skip generation and note it. This is a UX fix, not a correctness fix.

---

## Open Questions

1. **`use_checkpointing` wire-through is complete.** All six models accept it in `full_loss()`, thread it through to `body()`/`encode()`/`generate_latents()`/`decode()`, which thread it to `Block` calls. The `Block` class in `core.py` already handles `use_checkpointing` (lines 552-573). Default is `False` with wiki comments.

2. **Codi discovery loss mask is correctly repeated.** Discovery loss flattens to `[n_disc_steps * B, vocab]`. The mask `[B]` is repeated to `[n_disc_steps, B]` and then flattened to match. This weights each discovery step by the same `loss_mask[:, -1]` since all discovery steps also score `tgt[:, -1]`.

3. **`align_next_token()` needs no changes.** It correctly returns the full `loss_mask` without shifting when `last_position_only=True` (`next_token.py:65-73`). The models are responsible for extracting `[:, -1]`.

4. **Reasoning-mode paths are covered.** Lines 2276, 2290, 2302, 2314 in `train.py` call `model.loss()` with `use_checkpointing=use_cp`. Since `loss = full_loss` alias, these paths exercise the `use_checkpointing` fix. If `use_checkpointing=True` was passed before, these models would crash with `TypeError`.

---

## Verification

After all changes:

1. **Import check:** `cd m2r && PYTHONPATH=.. uv run python3 -c "from m2r.model.simcot_model import SimCoTModel; from m2r.model.coconut_model import CoconutModel; from m2r.model.lotus_model import LotusModel; from m2r.model.codi_model import CodiModel; from m2r.model.composition_model import CompositionModel; from m2r.model.rlt_model import RLTModel; print('All imports OK')"`

2. **Unit tests:** `cd m2r && PYTHONPATH=.. uv run python3 -m pytest tests/test_last_position_loss_mask.py -v`

3. **Smoke training:** `cd m2r && PYTHONPATH=.. uv run python3 -m m2r.train --config bench/experiments.yaml --total-tokens 1000 --model simcot --seq-len 128` — verify loss decreases over 1000 tokens.
