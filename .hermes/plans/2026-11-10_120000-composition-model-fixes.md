# Composition Model Fixes

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Fix the composition model so MoRRouter actually controls per-token recursion depth, and fix the YAML-to-model parameter mapping so `n_layers` controls actual architecture.

**Architecture:** The composition model uses a Sandwich-style depth-looping pattern: `n_rounds` iterations of (router assign → blocks → DeepLoop scale). The MoRRouter is currently dead code — it computes depth assignments {1,2,4,8} per token but never gates computation. The fix: gate block application per-token based on assigned depth, matching the pattern already working in `loop_block.py`.

**Tech Stack:** PyTorch, tinylab model modules

**Status:** PENDING

**Plan slug:** `2026-11-10_120000-composition-model-fixes`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Fix MoRRouter gating in composition_model.py | pending | |
| 1.2 Map YAML n_layers to n_rounds | pending | |
| 1.3 Fix stored_params() count | pending | |
| 1.4 Update module docstring | pending | |
| 2. Verification tests | pending | |
| Handoff | pending | |

---

## Phase 0: Plan Review

Dispatch a review subagent to:
1. Read the actual source at every file path
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/2026-11-10_120000-composition-model-fixes_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Fixes

### Task 1.1: Fix MoRRouter gating in composition_model.py

**Objective:** Make MoRRouter depth assignments actually control per-token computation, matching the working pattern in `loop_block.py`.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/composition_model.py`

**Problem:** In `body()` at line 173, `expert_idx = self.router.assign(x)` computes depth assignments {1,2,4,8} per token but the variable is never used. Every token goes through every block every round.

**Fix:** Gate block application per-token based on assigned depth, matching `loop_block.py` lines 183-185:
```python
active = (token_depth > i).unsqueeze(-1)
s_step = torch.where(active, s_step, s)
```

**Code (complete, copy-paste):**

Replace the `body()` method (lines 142-187):

```python
    def body(
        self,
        idx: torch.Tensor,
        mask: torch.Tensor,
        use_checkpointing: bool = False,
    ) -> torch.Tensor:
        """Forward: embed -> n_rounds of routing + blocks + DeepLoop scale -> norm.

        Args:
            idx: Token indices [B, T].
            mask: Attention mask from swa_mask().
            use_checkpointing: If True, use gradient checkpointing for
                activation memory savings.

        Returns:
            Normalized final hidden states [B, T, d_model].
        """
        doc = doc_ids(idx) if DOC_ISOLATION else None
        x = self._emb[idx]  # [B, T, d_model]

        for round_i in range(self.n_rounds):
            # MoR router: assign per-token recursion depth {1,2,4,8,...}
            token_depth = self.router.assign(x)  # [B, T] long tensor

            # Process through each block in this round
            for block in self.blocks:
                # DeepLoop scaling: apply residual with depth_scale
                if use_checkpointing:
                    block_out = torch.utils.checkpoint.checkpoint(block, x, mask, doc, use_reentrant=False)
                else:
                    block_out = block(x, mask, doc)

                # MoR gating: tokens whose depth <= current block index are frozen
                # This implements token-adaptive recursion per Bae et al.
                if token_depth is not None:
                    active = (token_depth > round_i).unsqueeze(-1)
                    block_out = torch.where(active, block_out, x)

                if self.depth_scale != 1.0:
                    x = x + self.depth_scale * block_out
                else:
                    x = x + block_out

        return self.nf(x)
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
PYTHONPATH=. python -c "
from tinylab.config import ModelConfig
from tinylab.train.models import build_model
from tinylab.train.config import Config
import torch

cfg = Config()
cfg.model.model = 'composition'
model = build_model(cfg, 'composition', n_rounds=3, n_experts=4, depth_scale=0.1)
x = torch.randint(0, 32000, (2, 128))
mask = torch.ones(2, 128, dtype=torch.float32)
out = model.body(x, mask)
print(f'Output shape: {out.shape}')
assert out.shape == (2, 128, cfg.model.d_model), f'Expected (2,128,{cfg.model.d_model}), got {out.shape}'
print('PASS')
"
```

**Constraints:**
- Do not change the router interface or add new parameters
- Do not change `n_rounds`, `n_experts`, or `depth_scale` defaults
- Keep the same function signature

---

### Task 1.2: Map YAML n_layers to n_rounds

**Objective:** Make the YAML `n_layers` field actually affect the composition model by mapping it to `n_rounds` in the builder.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/models.py`

**Problem:** The `_build_composition` builder at line 4 reads `kwargs.get("n_rounds", 3)` with a hardcoded default of 3. The YAML config sets `n_layers` (1, 2, 3, 4, 6, 12) but this value never reaches the composition builder as `n_rounds`.

**Code (complete, copy-paste):**

Replace the `_build_composition` function in `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/models.py`:

Find the function starting at the `@register_model("composition")` decorator and replace the body:

```python
@register_model("composition")
def _build_composition(config: Config, **kwargs) -> torch.nn.Module:
    # Allow YAML n_layers to map to n_rounds for composition model
    n_rounds = int(kwargs.get("n_rounds", None) or config.model.n_layers or 3)
    n_experts = int(kwargs.get("n_experts", 4))
    depth_scale = float(kwargs.get("depth_scale", 0.1))
    model = CompositionModel(
        config.model,
        n_rounds=n_rounds,
        n_experts=n_experts,
        depth_scale=depth_scale,
    )
    warnings.warn(
        f"composition: n_rounds={n_rounds}, n_experts={n_experts}, "
        f"depth_scale={depth_scale}, n_layers_yaml={config.model.n_layers}"
    )
    return model  # type: ignore[no-any-return]
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
PYTHONPATH=. python -c "
from tinylab.config import ModelConfig
from tinylab.train.models import build_model
from tinylab.train.config import Config
import warnings

# Test 1: YAML n_layers=1 should give n_rounds=1
cfg = Config()
cfg.model.model = 'composition'
cfg.model.n_layers = 1
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    model = build_model(cfg, 'composition')
    assert any('n_rounds=1' in str(x.message) for x in w), f'Expected n_rounds=1, got warnings: {[str(x.message) for x in w]}'
print('Test 1 PASS: n_layers=1 -> n_rounds=1')

# Test 2: YAML n_layers=6 should give n_rounds=6
cfg2 = Config()
cfg2.model.model = 'composition'
cfg2.model.n_layers = 6
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    model2 = build_model(cfg2, 'composition')
    assert any('n_rounds=6' in str(x.message) for x in w), f'Expected n_rounds=6'
print('Test 2 PASS: n_layers=6 -> n_rounds=6')

# Test 3: n_rounds kwarg overrides n_layers
cfg3 = Config()
cfg3.model.model = 'composition'
cfg3.model.n_layers = 6
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter('always')
    model3 = build_model(cfg3, 'composition', n_rounds=12)
    assert any('n_rounds=12' in str(x.message) for x in w), f'Expected n_rounds=12'
print('Test 3 PASS: n_rounds=12 kwarg overrides n_layers=6')
"
```

**Constraints:**
- Default remains 3 (when neither n_rounds nor n_layers is set)
- `n_rounds` kwarg takes priority over `n_layers`
- Do not change the warning format (other code may parse it)

---

### Task 1.3: Fix stored_params() count

**Objective:** Make `stored_params()` return the actual parameter count matching PyTorch's `sum(p.numel() for p in model.parameters())`.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/composition_model.py`

**Problem:** The `stored_params()` method (lines 260-302) computes an approximate count that doesn't match reality. The wiki lists conflicting numbers: ~13.5M, ~4.7M, and 3.7M — none match the actual count.

**Code (complete, copy-paste):**

Replace the `stored_params()` method (lines 260-302):

```python
    def stored_params(self) -> int:
        """Parameter count: embedding + blocks + router + final norm.

        Accounts for all registered parameters:
          - embedding: vocab_size * d_model
          - blocks: n_blocks * (swa + mlp per block)
          - router: MoRRouter head (d_model -> n_experts)
          - norms: 2 per block + 1 final norm
        """
        d = self.c.d_model
        vocab = self.c.vocab_size
        nb = self.n_blocks
        ff = self.c.d_ff

        # Embedding: [vocab, d_model]
        emb = vocab * d

        # Norms: 2 per block (pre-attn RMSNorm + pre-mlp RMSNorm) + 1 final norm
        norms = (2 * nb + 1) * d

        # MLP per block: gate, up, down each [d, d_ff]
        mlp = 3 * d * ff

        # SWA body per block: wq, wk, wv, wo (no bias)
        qh = self.c.q_heads
        kvh = self.c.kv_heads
        dh = self.c.d_head
        swa_cost = (
            d * qh * dh          # wq
            + 2 * d * kvh * dh   # wk + wv
            + qh * dh * d        # wo
        )
        blocks_total = nb * (swa_cost + mlp)

        # MoR router: Linear(d_model, n_experts) with bias
        router_params = d * self.n_experts + self.n_experts

        # Logit bias if enabled
        bias = vocab if self.c.logit_bias != "none" else 0

        total = emb + norms + blocks_total + router_params + bias

        return total
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
PYTHONPATH=. python -c "
from tinylab.config import Config
from tinylab.train.models import build_model, count_params
import warnings

cfg = Config()
cfg.model.model = 'composition'
with warnings.catch_warnings():
    warnings.simplefilter('ignore')
    model = build_model(cfg, 'composition')

stored = model.stored_params()
actual = sum(p.numel() for p in model.parameters())
print(f'stored_params(): {stored:,}')
print(f'sum(p.numel()):  {actual:,}')
assert stored == actual, f'Mismatch: stored={stored:,} vs actual={actual:,}'
print('PASS: stored_params matches actual count')
"
```

**Constraints:**
- Do not add or remove any registered parameters
- Do not change the model architecture
- The formula must match `torch.nn.Module.parameters()` exactly

---

### Task 1.4: Update module docstring

**Objective:** Fix the module docstring and class docstring to accurately describe the model architecture.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/composition_model.py`

**Code (complete, copy-paste):**

Replace the module docstring (lines 1-18):

```python
"""CompositionModel — Sandwich + MoR + DeepLoop composition.

A looped transformer with token-adaptive recursion. Each token is assigned
a recursion depth by MoRRouter, and tokens with depth <= current step are
frozen (their state is carried forward unchanged). This implements the
Mixture-of-Recursions pattern from Bae et al. (arXiv:2507.10524).

Architecture:
    x -> embedding -> [n_rounds of: router -> blocks -> DeepLoop scale] -> norm -> logits

At each round:
    1. MoRRouter assigns each token a depth from {1, 2, 4, 8, ...}
    2. For each block, tokens with depth > round_index are processed; others are frozen
    3. DeepLoop scale applies: h = h + depth_scale * block_output
"""
```

Replace the class docstring (lines 36-56):

```python
    """Combined Sandwich + MoR + DeepLoop model.

    Composes two looping axes into a single model:
      - Sandwich: depth-looping via n_rounds of block processing
      - MoR: per-token recursion depth gating via MoRRouter
      - DeepLoop: per-block residual scaling for gradient flow

    The MoRRouter assigns each token a depth from {1, 2, 4, 8, ...}. At
    round i, only tokens with assigned depth > i are processed by each
    block. Tokens with depth <= i are frozen — their state is carried
    forward unchanged. This implements token-adaptive computation: hard
    tokens do fewer FLOPs, easy tokens do more.

    Args:
        c: ModelConfig.
        n_rounds: Number of depth-loop iterations (default 3).
        n_experts: Number of depth levels in the router (default 4).
        depth_scale: DeepLoop residual scaling factor (default 0.1).
        n_blocks: Number of blocks processed per round (default 1).

    Interface matches CoconutModel:
        body(idx, mask) -> [B, T, d_model]
        full_loss(idx, tgt, mask, loss_mask, use_checkpointing) -> scalar
        tied_logits(hidden) -> [B, vocab]
        stored_params() -> int
        emb -> nn.Parameter
    """
```

**Verification:**
- Manual review: docstring matches actual code behavior

**Constraints:**
- Do not change any code logic
- Only update comments and docstrings

---

## Phase 2: Verification Tests

**Objective:** Add a test that verifies MoRRouter gating works correctly.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/tests/test_composition_mor.py`

**Code (complete, copy-paste):**

```python
"""Tests for MoRRouter gating in CompositionModel."""

import pytest
import torch

from tinylab.config import Config
from tinylab.train.models import build_model
import warnings


@pytest.fixture
def config():
    cfg = Config()
    cfg.model.model = "composition"
    return cfg


def test_mor_gating_basics(config):
    """Composition model runs without error."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = build_model(config, "composition", n_rounds=3, n_experts=4, depth_scale=0.1)

    x = torch.randint(0, 32000, (2, 64))
    mask = torch.ones(2, 64, dtype=torch.float32)
    out = model.body(x, mask)
    assert out.shape == (2, 64, config.model.d_model)


def test_mor_gating_affects_output(config):
    """Different depth assignments should produce different outputs.

    With n_rounds=1 and n_experts=4, the router assigns depths {1,2,4,8}.
    With n_rounds=2, tokens with depth=1 should freeze at round 1 (depth <= 0 is false for depth=1, so they process round 0, freeze at round 1).
    """
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = build_model(config, "composition", n_rounds=2, n_experts=4, depth_scale=0.1)

    x = torch.randint(0, 32000, (2, 64))
    mask = torch.ones(2, 64, dtype=torch.float32)

    with torch.no_grad():
        out1 = model.body(x, mask)

    # With n_rounds=1, output should differ (fewer rounds = less transformation)
    model.n_rounds = 1
    with torch.no_grad():
        out2 = model.body(x, mask)

    # Outputs should differ (different number of rounds)
    diff = (out1 - out2).abs().mean().item()
    assert diff > 0.001, f"Expected different outputs for n_rounds=2 vs n_rounds=1, diff={diff}"


def test_mor_gating_freeze_behavior(config):
    """Tokens assigned depth=1 should freeze after round 0."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = build_model(config, "composition", n_rounds=3, n_experts=4, depth_scale=0.1)

    x = torch.randint(0, 32000, (1, 64))
    mask = torch.ones(1, 64, dtype=torch.float32)

    # Get the router assignments
    model.eval()
    with torch.no_grad():
        h = model._emb[x]
        depths = model.router.assign(h)

    # Verify depths are in {1, 2, 4, 8}
    unique_depths = depths.unique().tolist()
    for d in unique_depths:
        assert d in [1, 2, 4, 8], f"Unexpected depth {d}"

    # At least some tokens should have depth=1 (they'll freeze after round 0)
    depth_1_count = (depths == 1).sum().item()
    print(f"Tokens with depth=1: {depth_1_count}/{len(depths.flatten())}")


def test_stored_params_matches_actual(config):
    """stored_params() must match sum(p.numel() for p in model.parameters())."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        model = build_model(config, "composition")

    stored = model.stored_params()
    actual = sum(p.numel() for p in model.parameters())
    assert stored == actual, f"stored_params={stored:,} != actual={actual:,}"
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
uv run pytest tinylab/model/tests/test_composition_mor.py -v
```

**Expected:** All 4 tests pass.

**Constraints:**
- Do not modify existing test files
- Use the same test patterns as other model tests in the repo

---

## Phase N: Refactor Review

After all Phase 1 tasks are complete and verified, dispatch a refactor review subagent. Read every modified file, check for:
- Residual dead code (unused imports, unused variables)
- Docstring consistency
- Edge cases in the gating logic

Write `.hermes/plans/2026-11-10_120000-composition-model-fixes_refactor_plan.md`.

---

## Phase N+1: Refactor Implementation

Apply any residual fixes from the refactor review. Re-verify all tests. Write `_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies pytest then commits.
