# Model Interface Unification Plan

**Goal:** Make all 16 model types work the same way so the grid bench can test them all.

**Architecture:** Add a `forward(x)` method to every model. Set default constructor values to minimal sizes. Create a shared `_min_cfg()` factory that works for every model type.

**Tech Stack:** PyTorch, Python 3.10+, no new libraries.

**Status:** PENDING

**Plan slug:** `model-interface-unification`

**Repo root:** `/home/hermes/workspace/private/littlemachines`

**Code root:** `/home/hermes/workspace/private/littlemachines/m2r`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.1 Config defaults | pending | |
| 1.2 `forward()` on 7 models | pending | |
| 1.3 `_min_cfg()` factory | pending | |
| 1.4 Grid bench fixes | pending | |
| N Refactor review | pending | |
| N+1 Refactor impl | pending | |
| Handoff | pending | |

Update this table after every parent verify and commit. Do not skip rows.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:

1. Read the actual source at every file path in this plan.
2. Verify line numbers.
3. Confirm constraints are feasible.
4. Write `.hermes/plans/model-interface-unification_review_notes.md`.

**Review criteria:**

- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Config Defaults

### Task 1.1: Set default `__init__` values to minimal sizes

**Objective:** Change default constructor values so every model works with minimal configs.

**Files:**

- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/best_block_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/chain_pool_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/spec_router_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/ultra_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/sandwich_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/composition_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/coconut_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/lotus_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/rlt_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/codi_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/simcot_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/fprm_model.py`

**Current defaults (from AST scan):**

| File | Class | Current default | New default |
|------|-------|----------------|-------------|
| best_block_model.py | BestBlockModel | n_layers=12, n_experts=8 | n_layers=1, n_experts=2 |
| chain_pool_model.py | ChainPoolModel | n_layers=12, n_stages=2 | n_layers=1, n_stages=1 |
| spec_router_model.py | SpecRouterModel | n_layers=12, n_experts=4 | n_layers=1, n_experts=2 |
| ultra_model.py | UltraModel | n_layers=12, n_experts=16 | n_layers=1, n_experts=2 |
| sandwich_model.py | SandwichModel | prelude_layers=2, core_blocks=4, R=4, coda_layers=2 | prelude_layers=1, core_blocks=1, R=1, coda_layers=1 |
| composition_model.py | CompositionModel | n_rounds=3, n_experts=4, n_blocks=2 | n_rounds=1, n_experts=2, n_blocks=1 |
| coconut_model.py | CoconutModel | n_layers=6, latent_tokens=4 | n_layers=1, latent_tokens=2 |
| lotus_model.py | LotusModel | n_layers=6, n_chains=4 | n_layers=1, n_chains=1 |
| rlt_model.py | RLTModel | encoder_layers=3, decoder_layers=3, sliding_window=256 | encoder_layers=1, decoder_layers=1, sliding_window=32 |
| codi_model.py | CodiModel | n_layers=6, latent_tokens=4, discovery_lambda=0.1 | n_layers=1, latent_tokens=2, discovery_lambda=1.0 |
| simcot_model.py | SimCoTModel | n_layers=6, d_mem=None | n_layers=1, d_mem=16 |
| fprm_model.py | FPRMModel | fp_thresh=0.1, stepsize=1.0 | Keep current defaults (already minimal) |

**Code (complete, copy-paste):**

Read the `__init__` method in each file. Change the default values in the function signature. Example for best_block_model.py:

```python
# Before (line ~138 in best_block_model.py):
def __init__(
    self,
    c: ModelConfig,
    n_layers: int = 12,
    n_experts: int = 8,
    ...
)

# After:
def __init__(
    self,
    c: ModelConfig,
    n_layers: int = 1,
    n_experts: int = 2,
    ...
)
```

Do the same for all 12 files. Keep all other parameters unchanged. Keep all docstrings unchanged.

**Verification:**

```bash
cd /home/hermes/workspace/private/littlemachines/m2r
python3 -c "
from m2r.config import ModelConfig
from m2r.model.v1.config import V1Config

# Test each model with minimal config
from m2r.model.best_block_model import BestBlockModel
from m2r.model.chain_pool_model import ChainPoolModel
from m2r.model.spec_router_model import SpecRouterModel
from m2r.model.ultra_model import UltraModel
from m2r.model.sandwich_model import SandwichModel
from m2r.model.composition_model import CompositionModel
from m2r.model.coconut_model import CoconutModel
from m2r.model.lotus_model import LotusModel
from m2r.model.rlt_model import RLTModel
from m2r.model.codi_model import CodiModel
from m2r.model.simcot_model import SimCoTModel
from m2r.model.fprm_model import FPRMModel

cfg = ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64)

# All must return without error
BestBlockModel(cfg)
ChainPoolModel(cfg)
SpecRouterModel(cfg)
UltraModel(cfg)
SandwichModel(cfg)
CompositionModel(cfg)
CoconutModel(cfg)
LotusModel(cfg)
RTModel(cfg)
CodiModel(cfg)
SimCoTModel(cfg)
FPRMModel(cfg)

print('ALL 12 MODELS INSTANTIATED OK')
"
```

Expected output: `ALL 12 MODELS INSTANTIATED OK`

**Constraints:**

- Do not change parameter names. Only change default values.
- Do not change any method bodies.
- Do not touch test files.
- One file per patch call.

---

## Phase 1: Add `forward()` Methods

### Task 1.2: Add `forward(x)` to models that lack it

**Objective:** Every model needs a `forward(x)` method. Models that only have `full_loss()` or `loss()` cannot run in the grid bench forward-only mode.

**Files:**

- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/core.py` (V2Model, HybridModel, Model)
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/coconut_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/lotus_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/rlt_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/codi_model.py`
- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/simcot_model.py`

**Code (complete, copy-paste):**

Read each file. Find the class that lacks `forward`. Add this method:

```python
def forward(self, x: torch.LongTensor) -> torch.Tensor:
    """Forward pass: return logits for a sequence of token indices.

    Args:
        x: Token indices of shape [batch, seq_len].

    Returns:
        Logits of shape [batch, seq_len, vocab_size].
    """
    out = self.full_loss(x)
    # full_loss may return a scalar loss or a tuple.
    # If it returns a tuple, the first element is usually the output.
    if isinstance(out, tuple):
        return out[0]
    return out
```

Some models already compute logits internally. If the class has a `self.head` or projection layer, call that directly:

```python
def forward(self, x: torch.LongTensor) -> torch.Tensor:
    """Forward pass: return logits for a sequence of token indices."""
    h = self.backbone(x)
    return self.head(h)
```

If the class already has a method that returns logits (like `Model.forward` in core.py line 343), verify it handles all input types and delegate to it.

**Verification:**

```bash
cd /home/hermes/workspace/private/littlemachines/m2r
python3 -c "
import torch
from m2r.config import ModelConfig
from m2r.model.v1.config import V1Config

# Test forward on all models
models = []

from m2r.model.core import Model, V2Model, HybridModel
models.append(('Model', Model(ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64))))
models.append(('V2Model', V2Model(ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64))))
models.append(('HybridModel', HybridModel(ModelConfig(d_model=16, n_layers=2, layer_types=('swa', 'swa'), vocab_size=64))))

from m2r.model.coconut_model import CoconutModel
models.append(('CoconutModel', CoconutModel(ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64))))

from m2r.model.lotus_model import LotusModel
models.append(('LotusModel', LotusModel(ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64))))

from m2r.model.rlt_model import RLTModel
models.append(('RLTModel', RLTModel(ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64))))

from m2r.model.codi_model import CodiModel
models.append(('CodiModel', CodiModel(ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64))))

from m2r.model.simcot_model import SimCoTModel
models.append(('SimCoTModel', SimCoTModel(ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64))))

from m2r.model.best_block_model import BestBlockModel
models.append(('BestBlockModel', BestBlockModel(ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64))))

from m2r.model.ultra_model import UltraModel
models.append(('UltraModel', UltraModel(ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64))))

x = torch.randint(0, 64, (2, 8))
for name, model in models:
    model.eval()
    with torch.no_grad():
        out = model(x)
    assert out.ndim == 3, f'{name}: expected 3D output, got {out.shape}'
    print(f'{name}: {out.shape} OK')

print('ALL MODEL FORWARD METHODS OK')
"
```

Expected output: `ALL MODEL FORWARD METHODS OK`

**Constraints:**

- Do not change existing `full_loss()` or `loss()` methods.
- Do not change training code.
- One file per patch call.

---

## Phase 1: Create Shared Config Factory

### Task 1.3: Add `_min_cfg()` to grid.py

**Objective:** Create a shared function that returns a minimal config for any model. This replaces the 6+ manual config builders in grid.py.

**Files:**

- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/bench/grid.py`

**Code (complete, copy-paste):**

Read `grid.py` around line 272-328 (the `_v0_cfg`, `_v1_cfg`, and `_make_model` functions). Replace this block with:

```python
def _min_cfg(d_model: int = 16, n_layers: int = 1, layer_types: tuple = ("swa",), vocab_size: int = 64):
    """Minimal config that works for all model types."""
    return ModelConfig(
        d_model=d_model,
        n_layers=n_layers,
        layer_types=layer_types,
        vocab_size=vocab_size,
    )

def _make_model(name, cfg=None):
    """Build a model by name using a minimal config.

    Args:
        name: Model name string.
        cfg: Optional config override. Uses _min_cfg() if None.

    Returns:
        Model instance.
    """
    if cfg is None:
        cfg = _min_cfg()

    model_map = {
        "v0": lambda: Model(cfg),
        "v1": lambda: V1Model(V1Config(**dict(cfg.__dict__) | {"layer_types": ("banded_swa",), "latent_dim": 8})),
        "v2": lambda: V2Model(cfg),
        "hybrid": lambda: HybridModel(_override_layers(cfg, 6, ("swa", "swa", "swa", "lin", "lin", "lin"))),
        "sandwich": lambda: SandwichModel(cfg, prelude_layers=1, core_blocks=1, R=1, coda_layers=1),
        "composition": lambda: CompositionModel(cfg, n_rounds=1, n_experts=2, depth_scale=1.0, n_blocks=1),
        "rlt": lambda: RLTModel(cfg, encoder_layers=1, decoder_layers=1, sliding_window=32),
        "coconut": lambda: CoconutModel(cfg, n_layers=1, latent_tokens=2),
        "lotus": lambda: LotusModel(cfg, n_layers=1, n_chains=1),
        "codi": lambda: CodiModel(cfg, n_layers=1, latent_tokens=2, discovery_lambda=1.0),
        "simcot": lambda: SimCoTModel(cfg, n_layers=1, d_mem=16),
        "fprm": lambda: FPRMModel(cfg),
        "best_block": lambda: BestBlockModel(cfg, n_layers=1, n_experts=2),
        "chain_pool": lambda: ChainPoolModel(cfg, n_layers=1, window_size=1024, n_stages=1),
        "spec_router": lambda: SpecRouterModel(cfg, n_layers=1, n_experts=2),
        "ultra": lambda: UltraModel(cfg, n_layers=1, n_experts=2),
    }

    if name not in model_map:
        raise ValueError(f"Unknown model: {name}. Available: {list(model_map.keys())}")

    return model_map[name]()

def _override_layers(cfg, n_layers, layer_types):
    """Create a copy of cfg with new n_layers and layer_types."""
    new_cfg = ModelConfig(
        d_model=cfg.d_model,
        n_layers=n_layers,
        layer_types=layer_types,
        vocab_size=cfg.vocab_size,
    )
    return new_cfg
```

Delete the old `_v0_cfg()`, `_v1_cfg()`, and `_make_model()` functions. Delete the `model_names` list.

**Verification:**

```bash
cd /home/hermes/workspace/private/littlemachines/m2r
python3 -c "
import sys
sys.path.insert(0, '.')
from m2r.config import ModelConfig
from m2r.model.v1.config import V1Config

# Inline the _min_cfg and _make_model functions from the patched grid.py
# and verify they work
exec(open('m2r/bench/grid.py').read().split('def _min_cfg')[0])

# Just verify the patched file imports without syntax errors
exec(open('m2r/bench/grid.py').read())
print('grid.py parses OK')
"
```

**Constraints:**

- Do not change Suite 1 grid benchmark logic (that uses separate configs intentionally).
- Do not change Suite 17 composed model logic.
- Only change Suite 4 model builder.

---

## Phase 1: Fix Grid Bench Suite 4

### Task 1.4: Update Suite 4 to run all 16 models

**Objective:** Remove the dry-run slice that limits Suite 4 to 4 models. All 16 models must run in full mode. Keep the dry-run flag for CI speed.

**Files:**

- Modify `/home/hermes/workspace/private/littlemachines/m2r/m2r/bench/grid.py`

**Code (complete, copy-paste):**

Read `grid.py` around line 330-335. Find the block:

```python
model_names = ["v0", "v1", "v2", "hybrid", "sandwich", "composition", "rlt", "coconut", "lotus", "codi", "simcot", "fprm", "best_block", "chain_pool", "spec_router", "ultra"]
if dry_run:
    models_to_run = model_names[:4]
else:
    models_to_run = model_names
```

Change to:

```python
model_names = ["v0", "v1", "v2", "hybrid", "sandwich", "composition", "rlt", "coconut", "lotus", "codi", "simcot", "fprm", "best_block", "chain_pool", "spec_router", "ultra"]
models_to_run = model_names[:4] if dry_run else model_names
```

**Verification:**

```bash
cd /home/hermes/workspace/private/littlemachines/m2r
TORCH_COMPILE_DISABLE=1 python3 -m m2r.bench.grid --dry-run 2>&1 | grep "Suite 4 complete"
```

Expected output: `Suite 4 complete: 4 models`

```bash
cd /home/hermes/workspace/private/littlemachines/m2r
TORCH_COMPILE_DISABLE=1 python3 -m m2r.bench.grid 2>&1 | grep "Suite 4 complete"
```

Expected output: `Suite 4 complete: 16 models`

**Constraints:**

- Do not change any other suites.
- Keep dry-run behavior (first 4 models).
- Do not change the training loop in `_run_minimal_train`.

---

## Phase N: Refactor Review

Dispatch a refactor review subagent. Read all modified files. Check for:

- [ ] All default values are correct
- [ ] All `forward()` methods return tensor shapes that match expectations
- [ ] `_min_cfg()` and `_make_model()` work for all 16 models
- [ ] No code duplication
- [ ] No dead code from old function removals
- [ ] Grid bench still passes all 17 suites
- [ ] Write `.hermes/plans/model-interface-unification_refactor_plan.md`

Do not edit product code in this phase.

---

## Phase N+1: Refactor Implementation

**Required always.** Do not skip when review says CLEAN.

Re-read every modified file. Apply residual nits. Re-verify grid bench. Write `.hermes/plans/model-interface-unification_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark Status: COMPLETE.

**Final checklist:**

- [ ] All 12 model default values set to minimal
- [ ] All 7 models have `forward()` method
- [ ] `_min_cfg()` factory works for all 16 models
- [ ] Suite 4 runs all 16 models (not just 4)
- [ ] Grid bench dry-run passes (exit 0)
- [ ] Grid bench full-run passes (exit 0)
- [ ] Model bench passes (exit 0)
- [ ] Git commit with all changes
