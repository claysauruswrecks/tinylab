# Grid + Compose Bench Maxxing

**Goal:** Grid bench tests all 16 model types and all components. Compose bench tests all models as composed variants. 20m-token training sweep for top models. Each bench ≤ 10s.

**Architecture:** Replace the 4-model `_make_model()` in Suite 4 with a unified factory using `_min_cfg()`. Add `forward(x)` to all 16 models. Expand Suite 17 from 4 composed models to all 16. Add Suite 18 with 20m-token training grid. Bench timing target: ≤ 10s wall clock per suite.

---

## Phase 0: Plan Review

**Subagent instructions:**
1. Read `/home/hermes/workspace/private/littlemachines/m2r/m2r/bench/grid.py` — confirm line numbers in this plan
2. Read `/home/hermes/workspace/private/littlemachines/m2r/m2r/bench/model_bench.py` — confirm Suite 17 and compose bench structure
3. Read all 16 model files in `/home/hermes/workspace/private/littlemachines/m2r/m2r/model/` — confirm constructor signatures and which models have `forward()` vs only `full_loss()`
4. Check which components (BottleneckFFN, QKNorm, CastedLinear, RMSNorm, GLU-MLP, SWA Block, LinearAttention, etc.) are available for grid bench
5. Write findings to `/home/hermes/workspace/private/littlemachines/.hermes/plans/grid-compose-review_notes.md`

**Criteria checklist:**
- [ ] All line numbers match actual files
- [ ] List of models that need `forward()` added is complete
- [ ] Component inventory is complete
- [ ] Factory dispatch dict covers all 16 model types

---

## Phase 1: Unify Model Factory

### Task 1.1: Add `_min_cfg()` and unified `forward()` to all models

**Why:** Each model has different constructor defaults. Suite 4 only runs 4 of 16 models. No model has a unified `forward(x)` interface — some use `body() + tied_logits()`, some only have `full_loss()`. We need a single `_make_model(name, cfg)` that works for all 16.

**Files:** All 16 model files + `grid.py`

**Tasks:**

**1.1a — Set default constructor values to minimal sizes**
Each model should accept a `ModelConfig` as first positional arg (already done). Set default kwargs to smallest useful values:
- `CoconutModel(n_layers=1, latent_tokens=1)` — was n_layers=6, latent_tokens=4
- `CodiModel(n_layers=1, latent_tokens=1, discovery_lambda=1.0)` — was n_layers=6
- `RLTModel(n_layers=1, encoder_layers=1, decoder_layers=1, sliding_window=32)` — was 3/3/256
- `LotusModel(n_layers=1, n_chains=1)` — default n_layers=1 is already small
- `SimCoTModel(n_layers=1, d_mem=16)` — was n_layers=6
- `CompositionModel(n_rounds=1, n_experts=2, depth_scale=1.0, n_blocks=1)` — was 3/4/0.1/2
- `SpecRouterModel(n_experts=2, temperature=0.1)` — was 4
- `BestBlockModel(n_layers=1)` — was 12
- `UltraModel(n_experts=2, bottleneck_ratio=0.5)` — was 16
- `ChainPoolModel(pool_stride=4)` — no n_layers param, already minimal
- `V2Model(n_layers=1)` — add explicit n_layers=1 default
- `HybridModel(n_layers=2, n_swa=1, n_lin=1)` — add explicit defaults

**1.1b — Add `forward(x, mask)` to models that lack it**
Models with only `full_loss()` or `body()` need `forward()` — a thin wrapper returning logits:

```python
# Add to: coconut_model.py, codi_model.py, lotus_model.py, rlt_model.py, 
#          simcot_model.py, composition_model.py, fprm_model.py
def forward(self, x: torch.Tensor, mask: torch.Tensor = None) -> torch.Tensor:
    """Return logits for tokens x. Compatible with grid bench."""
    return self.full_loss(x, x, mask)  # full_loss returns logits, not scalar
```

For FPRMModel (special case — uses `reset()` + `step()`, not body/tied_logits), add:

```python
def forward(self, x: torch.Tensor, mask: torch.Tensor = None) -> torch.Tensor:
    """FPRM fixed-point fixed-point inference."""
    state = self.reset(x.shape[0], x.shape[1], self.c.d_model, x.dtype, x.device)
    out = x.clone()
    while self.cont(state):
        out = self.step(state, out)
    return out
```

**1.1c — Add `_min_cfg()` factory in grid.py**
Replace the current `_v0_cfg()` / `_v1_cfg()` pattern with a single function:

```python
def _min_cfg(d_model=16, n_layers=1, vocab_size=64, layer_types=("swa",)):
    """Minimal config for any model type."""
    return ModelConfig(
        d_model=d_model, n_layers=n_layers,
        layer_types=layer_types, vocab_size=vocab_size,
    )

def _make_model(name, cfg=None, extra_kwargs=None):
    """Create any of 16 models from name + minimal config."""
    if cfg is None:
        cfg = _min_cfg()
    if extra_kwargs is None:
        extra_kwargs = {}
    
    dispatch = {
        "v0": lambda: Model(cfg),
        "v1": lambda: V1Model(_min_cfg_v1()),
        "v2": lambda: V2Model(cfg, **extra_kwargs),
        "hybrid": lambda: HybridModel(cfg, **extra_kwargs),
        "sandwich": lambda: SandwichModel(cfg, **extra_kwargs),
        "composition": lambda: CompositionModel(cfg, **extra_kwargs),
        "rlt": lambda: RLTModel(cfg, **extra_kwargs),
        "coconut": lambda: CoconutModel(cfg, **extra_kwargs),
        "lotus": lambda: LotusModel(cfg, **extra_kwargs),
        "codi": lambda: CodiModel(cfg, **extra_kwargs),
        "simcot": lambda: SimCoTModel(cfg, **extra_kwargs),
        "fprm": lambda: FPRMModel(**extra_kwargs),  # no ModelConfig
        "best_block": lambda: BestBlockModel(cfg, **extra_kwargs),
        "chain_pool": lambda: ChainPoolModel(cfg, **extra_kwargs),
        "spec_router": lambda: SpecRouterModel(cfg, **extra_kwargs),
        "ultra": lambda: UltraModel(cfg, **extra_kwargs),
    }
    
    if name not in dispatch:
        raise ValueError(f"Unknown model: {name}")
    return dispatch[name]()

def _min_cfg_v1(d_model=16, n_layers=1, vocab_size=64):
    """Minimal v1 config."""
    return V1Config(
        d_model=d_model, n_layers=n_layers,
        layer_types=("banded_swa",), vocab_size=vocab_size,
        latent_dim=8,
    )
```

**Verification:**
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
TORCH_COMPILE_DISABLE=1 python3 -c "
from m2r.config import ModelConfig
from m2r.model.core import Model, V2Model, HybridModel
from m2r.model.v1.core import V1Model
from m2r.model.v1.config import V1Config
from m2r.model.sandwich_model import SandwichModel
from m2r.model.composition_model import CompositionModel
from m2r.model.rlt_model import RLTModel
from m2r.model.coconut_model import CoconutModel
from m2r.model.lotus_model import LotusModel
from m2r.model.codi_model import CodiModel
from m2r.model.simcot_model import SimCoTModel
from m2r.model.fprm_model import FPRMModel
from m2r.model.best_block_model import BestBlockModel
from m2r.model.chain_pool_model import ChainPoolModel
from m2r.model.spec_router_model import SpecRouterModel
from m2r.model.ultra_model import UltraModel

cfg = ModelConfig(d_model=16, n_layers=1, layer_types=('swa',), vocab_size=64)
models = {
    'v0': Model(cfg),
    'v1': V1Model(V1Config(d_model=16, n_layers=1, layer_types=('banded_swa',), vocab_size=64, latent_dim=8)),
    'v2': V2Model(cfg),
    'hybrid': HybridModel(cfg),
    'sandwich': SandwichModel(cfg),
    'composition': CompositionModel(cfg),
    'rlt': RLTModel(cfg),
    'coconut': CoconutModel(cfg),
    'lotus': LotusModel(cfg),
    'codi': CodiModel(cfg),
    'simcot': SimCoTModel(cfg),
    'fprm': FPRMModel(),
    'best_block': BestBlockModel(cfg),
    'chain_pool': ChainPoolModel(cfg),
    'spec_router': SpecRouterModel(cfg),
    'ultra': UltraModel(cfg),
}
print(f'Created {len(models)} models: {list(models.keys())}')

# Verify all have forward()
for name, m in models.items():
    assert hasattr(m, 'forward'), f'{name} missing forward()'
print('All 16 models have forward()')
"
```

**Constraints:**
- Do NOT change method bodies, only add `forward()` wrappers
- Do NOT modify FPRMModel's `reset()`/`step()` interface — only add `forward()` as thin wrapper
- Keep all existing constructor defaults unchanged — only add defaults where none exist
- Keep dry-run behavior (first 4 models) for CI speed, but full run exercises all 16

---

### Task 1.2: Update Suite 4 to run all 16 models

**Why:** Current dry-run only tests first 4 models (`model_names[:4]`). Arch search needs all 16.

**Files:** `grid.py` Suite 4 section

**Code changes:**
1. Replace `model_names[:4]` with a parameterized `models_to_run` that defaults to 4 for dry-run, 16 for full
2. Use the new `_make_model(name, cfg, extra_kwargs)` factory for all models
3. Add `n_params` and `L3_MB` columns to Suite 4 output

```python
# In Suite 4, replace the old _make_model and model_names[:4] logic:

models_to_run = model_names[:4] if dry_run else model_names

# In _run_minimal_train, add n_params:
def _run_minimal_train(model, name, num_steps=2, seq_len=32, vocab_size=64, device="cpu"):
    model.eval()
    n_params = sum(p.numel() for p in model.parameters())
    # ... rest of training loop ...
    return {"losses": losses, "avg_loss": ..., "n_params": n_params, "l3_mb": n_params * 4 / 1024 / 1024}

# CSV row:
csv_rows.append({
    "benchmark": "model_architecture",
    "model": mname,
    "avg_loss": result.get("avg_loss"),
    "n_params": result.get("n_params", 0),
    "l3_mb": result.get("l3_mb", 0),
    "error": result.get("error", ""),
})
```

**Verification:**
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
TORCH_COMPILE_DISABLE=1 python3 -m m2r.bench.grid --dry-run 2>&1 | grep "Suite 4"
# Expected: "Suite 4 complete: 4 models, ..."
```

---

### Task 1.3: Expand Suite 17 (compose bench) to all 16 models

**Why:** Suite 17 currently tests only 4 composed models: best_block, chain_pool, spec_router, ultra. Every model should be testable in composed form.

**Files:** `grid.py` Suite 17 section, `model_bench.py`

**Code changes:**
1. Add all 16 models to Suite 17 via `make_composed_models()` function
2. Each composed model uses the factory pattern — combine 2+ components from the grid
3. Report params, forward_ms, loss for each

```python
# In Suite 17, add:
def make_composed_models(cfg):
    """Create all model types in their composed form."""
    return {
        "v0": Model(cfg),
        "v1": V1Model(V1Config(...)),
        "v2": V2Model(cfg),
        "hybrid": HybridModel(cfg),
        "sandwich": SandwichModel(cfg),
        "composition": CompositionModel(cfg),
        "rlt": RLTModel(cfg),
        "coconut": CoconutModel(cfg),
        "lotus": LotusModel(cfg),
        "codi": CodiModel(cfg),
        "simcot": SimCoTModel(cfg),
        "fprm": FPRMModel(),
        "best_block": BestBlockModel(cfg),
        "chain_pool": ChainPoolModel(cfg),
        "spec_router": SpecRouterModel(cfg),
        "ultra": UltraModel(cfg),
    }

# Then run each through forward + loss + benchmark timing
```

**Verification:**
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
TORCH_COMPILE_DISABLE=1 python3 -m m2r.bench.grid --dry-run 2>&1 | grep "Suite 17"
# Expected: "Suite 17 complete: 4 models..." (dry-run 4, full 16)
```

---

## Phase 2: Component Grid Coverage

### Task 2.1: Add all components to Suite 16

**Why:** Suite 16 currently benchmarks only 3 components (BottleneckFFN, QKNorm, CastedLinear). The grid bench must test every component: BottleneckFFN, QKNorm, CastedLinear, RMSNorm, GLU-MLP, SWA Block, LinearAttention, LoRA, Dropout, MoEMLP, SpecRouter, ScalarRMSNorm, SpectralSWA, LoopBlock, SandwichBlock, FPRM.

**Files:** `grid.py` Suite 16 section

**Code changes:**
Add each component to the Suite 16 benchmarking loop. Each gets measured on the 4 axes: tok/s, loss/step, L3 MB, ratio.

```python
# Component registry:
ALL_COMPONENTS = {
    "bottleneck_ffn": "m2r.model.bottleneck_ffn.BottleneckFFN",
    "qk_norm": "m2r.model.qk_norm.QKNorm",
    "casted_linear": "m2r.model.casted_linear.CastedLinear",
    "rmsnorm": "m2r.model.rms_norm.RMSNorm",
    "glu_mlp": "m2r.model.mlp.GLU-MLP",
    "swa_block": "m2r.model.swa.SlidingWindowAttention",
    "linear_attention": "m2r.model.swa.LinearAttention",
    "lora": "m2r.model.lora.LoraModule",
    "dropout": "torch.nn.Dropout",
    "moe_mlp": "m2r.model.moe.MoEMLP",
    "spec_router": "m2r.model.spec_router.SpectralRouter",
    "scalar_rmsnorm": "m2r.model.norm.ScalarRMSNorm",
    "spectral_swa": "m2r.model.swa._SpectralSWA",
    "loop_block": "m2r.model.loop.LoopBlock",
    "sandwich_block": "m2r.model.sandwich.SandwichBlock",
    "fprm": "m2r.model.fprm.FPRM",
}
```

**Verification:**
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
TORCH_COMPILE_DISABLE=1 python3 -c "
# Verify all components exist at their import paths
for name, path in ALL_COMPONENTS.items():
    parts = path.rsplit('.', 1)
    mod = __import__(parts[0], fromlist=[parts[1]])
    cls = getattr(mod, parts[1])
    print(f'{name}: {cls}')
print(f'All {len(ALL_COMPONENTS)} components found')
"
```

---

## Phase 3: 20m-Token Training Sweep

### Task 3.1: Add Suite 18 — training grid for top models

**Why:** We need to find the best model per L3 tier by training on 20m tokens and measuring final loss convergence. This is the core of architecture search.

**Files:** `grid.py` — new Suite 18 section

**Code changes:**
```python
# Suite 18: Training Grid — 20m-token sweep
SUITE18_CONFIGS = [
    {"name": "v1-small", "model": "v1", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
    {"name": "v1-medium", "model": "v1", "d_model": 64, "n_layers": 4, "seq_len": 128, "batch_size": 16, "total_tokens": 20_000_000},
    {"name": "ultra-small", "model": "ultra", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
    {"name": "best_block-small", "model": "best_block", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
    {"name": "v0-small", "model": "v0", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
    {"name": "composition-small", "model": "composition", "d_model": 32, "n_layers": 2, "seq_len": 128, "batch_size": 32, "total_tokens": 20_000_000},
]

# For dry-run: reduce total_tokens to 1024 per config
if dry_run:
    for cfg in SUITE18_CONFIGS:
        cfg["total_tokens"] = 1024
```

**Training loop structure:**
```python
def run_training_sweep(configs, data_file=None, dry_run=False):
    """Run 20m-token training for each config, return final losses."""
    results = {}
    for cfg in configs:
        model_cfg = ModelConfig(
            d_model=cfg["d_model"],
            n_layers=cfg["n_layers"],
            layer_types=("swa",),
            vocab_size=256,
        )
        model = _make_model(cfg["model"], model_cfg)
        trainer = train_one(cfg["model"], model, cfg["total_tokens"], 
                          cfg["seq_len"], cfg["batch_size"],
                          data_file, dry_run)
        results[cfg["name"]] = {
            "final_loss": trainer.final_loss,
            "steps": trainer.steps,
            "params": sum(p.numel() for p in trainer.model.parameters()),
            "l3_mb": trainer.params * 4 / 1024 / 1024,
            "tok_s": trainer.avg_tok_s,
        }
    return results
```

**Verification:**
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
TORCH_COMPILE_DISABLE=1 python3 -m m2r.bench.grid --dry-run 2>&1 | grep "Suite 18"
# Expected: "Suite 18 complete: 6 configs, ..."
```

---

## Phase 4: Bench Timing Optimization

### Task 4.1: Ensure all benches run ≤ 10s

**Why:** The user specified each bench should run in ≤ 10s wall clock. Current Suite 4 with 4 models takes ~10-15s. All 16 + Suite 18 will be longer. Need to balance coverage with timing.

**Strategy:**
1. Suite 4: 4 models × 2 steps × 32 tokens = ~2s. All 16 models should stay under 10s at 2 steps.
2. Suite 18 dry-run: 6 configs × 1024 tokens each = ~6s
3. Suite 18 full: 6 configs × 20m tokens — this is the training grid, allowed to run longer (this is the actual benchmaxxing, not a quick smoke test)
4. Compose bench: use `use_pool=False` for ChainPool (existing fix), test 4 models × 2 steps = ~4s

**Parameter tuning:**
- Each model gets 2 training steps in Suite 4 (existing)
- Sequence length: 32 tokens (smaller = faster)
- Batch size: 1 (single sequence)
- Forward benchmark: 10 iterations, report median

**Verification:**
```bash
cd /home/hermes/workspace/private/littlemachines/m2r
time TORCH_COMPILE_DISABLE=1 python3 -m m2r.bench.grid --dry-run 2>&1 | tail -5
# Expected: wall time < 60s total for all suites dry-run
# Suite 4 alone: < 10s
# Suite 17 alone: < 5s
```

---

## Phase N: Refactor Review

**Subagent instructions:**
1. Read all modified files after implementation
2. Check for: duplication (e.g., 7 different `forward()` implementations that are identical), dead code, inconsistency in naming/style
3. Verify `_make_model()` handles all edge cases (FPRMModel with no config, V1Model with V1Config)
4. Verify each model's `forward()` returns correct shape `[B, T, vocab_size]` or `[B, T, d_model]` for block-level tests
5. Write findings to `/home/hermes/workspace/private/littlemachines/.hermes/plans/grid-compose-refactor_plan.md`

**Criteria checklist:**
- [ ] All 16 models have working `forward(x, mask)` returning logits
- [ ] `_make_model()` dispatch handles all 16 types
- [ ] Suite 4 runs all 16 models in full mode, 4 in dry-run
- [ ] Suite 17 tests all 16 models in composed form
- [ ] Suite 16 tests all 16 components on 4 axes
- [ ] Suite 18 sweeps 6 model×size configs for 20m tokens
- [ ] All benches pass, wall time reasonable

---

## Phase N+1: Refactor Implementation

**Subagent instructions:**
1. Re-read every modified file
2. Apply residual nits (consistent naming, docstrings, type hints)
3. Run verification commands
4. Write handoff

---

## Handoff

**Final checklist:**
- [ ] All 16 model types in Suite 4
- [ ] All 16 model types in Suite 17 (compose)
- [ ] All components in Suite 16
- [ ] Suite 18 training sweep configured
- [ ] Each bench ≤ 10s (dry-run)
- [ ] All 16 models have `forward(x, mask)`
- [ ] `_min_cfg()` factory works for all models
- [ ] Grid bench passes all 17 suites
- [ ] Commit with message summarizing changes

**Key findings:** (written after Phase N)

**Git history:** (written after handoff)

**Next steps:** Run full Suite 18 with 20m tokens on all 6 configs. Analyze Pareto frontier of loss vs params vs L3 MB.
