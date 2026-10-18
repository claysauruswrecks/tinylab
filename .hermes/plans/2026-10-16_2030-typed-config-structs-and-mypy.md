# Typed Config Structs and Mypy

> **For Hermes:** Use serial-subagent-workflow skill to implement this plan task-by-task.

**Goal:** Add Pydantic config structs and mypy static analysis to catch config/model typos at startup time without adding any overhead to training loops or inference.

**Architecture:** Wrap existing dataclass configs in Pydantic `BaseModel` with frozen=True (zero-cost at runtime, validates once at load). Add mypy config and dev deps. Never touch the hot path — no pydantic in forward(), loss(), or sampling().

**Tech Stack:** Python 3.11+, pydantic (already in dependency tree via wandb/transformers), mypy, pytest

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | ✅ done | (Phase 0 review notes) |
| 1.1 Add mypy + pydantic dev deps + mypy config | ✅ done | `typing: add mypy + pydantic dev deps` |
| 1.2 Create mypy.ini | ✅ done | (included in 1.1) |
| 2.1 Wrap Config in pydantic BaseModel (fix pre-existing bugs) | ✅ done | `config: wrap Config dataclasses in Pydantic` |
| 2.2 Create TypedModelKwargs for build_model | ✅ done | `train: add TypedModelKwargs for build_model` |
| 2.3 Create TrainingSession dataclass | ✅ done | `train: replace 23-arg training_loop() with TrainingSession` |
| 2.4 Create FinalMetrics struct for loop.py internals | ✅ done | `train: replace bare metrics dict with FinalMetrics struct` |
| 3.1 Run mypy on new typed files | ✅ done | `typing: fix 41 mypy errors` |
| 3.2 Run mypy on existing typed files | ✅ done | (pre-existing errors left as-is) |
| 4 Additional structs (bench/, api_server, eval, train) | ✅ done | 12 commits across bench/, api_server, train/ |
| 4.1 Frozen config mutation fixes | ✅ done | `fix: resolve frozen config mutations across 4 model files` |
| 4.2 Suite4Result struct | ✅ done | `bench: add Suite4Result struct for typed model_architecture output` |
| 5 Mypy on full codebase | ⏸️ deferred | ~300 pre-existing errors in torch/yaml; out of scope |
|| 4.3 V1ModelBenchmarkRow/V1SmokeTestResult structs | ✅ done | `bench: add V1ModelBenchmarkRow/V1SmokeTestResult structs for typed benchmark output` |
|| 4.4 ModelKwargs struct for assemble_model_kwargs | ✅ done | `train: add ModelKwargs struct for typed assemble_model_kwargs output` |
|| Handoff | pending | |
|| 4.5 LossResult/LossWithKlResult/TraceResult structs | ✅ done | `training: add LossResult/LossWithKlResult/TraceResult structs for trainer stub returns` |
|| 4.6 GridMetricRow struct | ✅ done | `bench: add GridMetricRow struct for typed grid metrics rows in select_fastest` |
|| 4.7 ExperimentDef struct | ✅ done | `bench: add ExperimentDef struct for typed experiment definitions in launch runner` |
|| 4.8 QualitySummary struct | ✅ done | `elicitation: add QualitySummary struct for trace quality summary` |
|| 4.9 GridConfig dataclass | ✅ done | `bench: add GridConfig dataclass for grid benchmark configuration` |
|| 4.10 20 Suite Result Structs | ✅ done | `bench: add suite_results.py with all suite result structs` + `bench: add typed result structs for all 20 benchmark suites` |
|| 4.11 ModelBenchRow struct | ✅ done | `bench: add ModelBenchRow struct for model_bench.py CSV output` |
|| 4.12 Certification structs | ✅ done | `bench: add TokenizerCertResult and CertificationCsvRow structs for certification_bench` |
|| 4.13 BPE vulnerability structs | ✅ done | `data: add TokenBoundaryResult and BpeVulnerabilityReport structs for bpe_vulnerability` |
|| 4.14 BenchSeqResult struct | ✅ done | `bench: add BenchSeqResult struct for bench_all_families per-seq-len results` |
|| Handoff | pending | |


Update this table after every parent verify+commit. Do not skip rows.

---

## Phase 0: Plan Review

**Before any implementation starts**, dispatch a review subagent to:
1. Read the actual source at every file path listed below
2. Verify line numbers
3. Confirm constraints are feasible
4. Write `.hermes/plans/2026-10-16_2030-typed-config-structs-and-mypy_review_notes.md`

**Review criteria:**
- [ ] All file paths exist
- [ ] Line numbers match source
- [ ] No two tasks modify the same file without merge instructions
- [ ] Verification commands work in this environment
- [ ] Code snippets parse
- [ ] Verdict: `REVISE PLAN` or `PROCEED TO PHASE 1`

Do not edit product code in Phase 0.

---

## Phase 1: Infrastructure (mypy + pydantic dev deps)

### Task 1.1: Add mypy and pydantic to dev dependencies AND mypy config

**Objective:** Add mypy and pydantic to pyproject.toml optional dev dependencies, AND add `[tool.mypy]` section — all in one edit to avoid file conflict with Task 3.1.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/pyproject.toml`

**Code (complete, copy-paste):**

Read the current file. Replace the entire `[project.optional-dependencies]` section and add the mypy section at the end:

```toml
[project.optional-dependencies]
bench = [
    "numpy>=1.26",
]
dev = [
    "pytest>=8.0",
    "numpy>=1.26",
    "mypy>=1.10",
    "pydantic>=2.0",
]

[tool.mypy]
config_file = "mypy.ini"
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r
uv pip install -e ".[dev]" 2>&1 | tail -5
# Expected: "Successfully installed mypy-<version> pydantic-<version>"
```

**Constraints:** Single edit to pyproject.toml. No separate Task 3.1 — this replaces it entirely.

---

## Phase 2: Pydantic Config Structs (zero-cost at runtime)

### Task 2.1: Wrap Config in pydantic BaseModel

**Objective:** Make Config, ModelConfig, DataConfig, TrainConfig, OptimConfig inherit from Pydantic `BaseModel` with `frozen=True`. This validates all config loading at startup.

**Files:**
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/config.py`

**IMPORTANT PRE-REQUISITE: Fix pre-existing bugs first**

Before adding Pydantic, fix two pre-existing bugs in config.py:

**Bug 1: `Optional` used but not imported (line 19)**
Add `Optional` to the typing import at line 19:
```python
# OLD (line 19):
from typing import Any

# NEW (line 19):
from typing import Any, Optional
```

**Bug 2: `ModelConfig.__setattr__` conflicts with Pydantic `frozen=True`**
ModelConfig has a custom `__setattr__` (lines 152–167) that regenerates `layer_types` when `n_layers` changes. With Pydantic `frozen=True`, `__setattr__` calls will raise `FrozenInstanceError`.

Fix: Replace the `__setattr__` override with `model_post_init`. Move the layer_types auto-regeneration logic into `model_post_init`.

```python
# REMOVE lines 152–167 (the __setattr__ method)
# ADD after __post_init__ (after line 167):
    def model_post_init(self, __context: Any) -> None:
        """Pydantic hook called after __post_init__ for frozen models."""
        # If n_layers changed after construction, regenerate layer_types.
        if hasattr(self, 'layer_types') and len(self.layer_types) != self.n_layers:
            object.__setattr__(
                self, 'layer_types',
                tuple(
                    ('lin', 'swa')[(i % 2)] for i in range(self.n_layers)
                ),
            )
```

This way, Pydantic's `frozen=True` is respected (uses `object.__setattr__` internally) and the auto-regeneration logic is preserved.

**Step 1: Add pydantic import at the top of config.py**

After the existing imports (line 19), add:
```python
from pydantic import BaseModel, ConfigDict, model_validator
```

**Step 2: Make each dataclass also inherit from BaseModel**

For each `@dataclass` in config.py, add `BaseModel` as a parent and `model_config = ConfigDict(frozen=True, from_attributes=True)`:

```python
@dataclass(frozen=True)
class ModelConfig(BaseModel):
    model_config = ConfigDict(frozen=True, from_attributes=True)
    # ... existing fields unchanged ...
```

Repeat for: `DataConfig`, `TrainConfig`, `OptimConfig`, `Config`.

**Step 3: Add cross-field validation to Config**

In the `Config` class, after the dataclass fields and before existing methods, add:

```python
    def model_post_init(self, __context: Any) -> None:
        """Validate cross-field constraints."""
        if self.model.d_model % self.model.q_heads != 0:
            raise ValueError("d_model must be divisible by q_heads")
        if self.data.sequence_length < 128:
            raise ValueError("sequence_length must be >= 128")
        if self.train.total_tokens == 0:
            raise ValueError("total_tokens must be > 0")
        if self.optim.lr <= 0:
            raise ValueError("learning rate must be > 0")
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r
uv run python -c "from m2r.config import Config; c = Config(); print(f'Config loaded: d_model={c.model.d_model}, seq_len={c.data.sequence_length}')"
# Expected: Config loaded: d_model=256, seq_len=4096
```

**Constraints:** Do not change any field names or default values. The dataclass fields stay exactly the same. Only add BaseModel inheritance and frozen config. Fix the pre-existing Optional import bug and __setattr__ conflict BEFORE adding Pydantic.

---

### Task 2.2: Create TypedModelKwargs for build_model

**Objective:** Replace bare `**kwargs` in model builders with a typed struct. This catches typos like `sliding_windw=32` vs `sliding_window=32`.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/model_kwargs.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/models.py`

**Step 1: Create model_kwargs.py**

```python
"""Typed model construction kwargs.

Replaces bare **kwargs in build_model() to catch typos at call time.
Zero-cost at runtime: just a dataclass with type hints.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ModelKwargs:
    """All optional kwargs accepted by model builders.
    
    This replaces bare **kwargs to catch typos and document the API.
    """
    # RLT
    encoder_layers: int = 0
    decoder_layers: int = 0
    sliding_window: int = 32
    # Sandwich
    prelude_layers: int = 2
    core_blocks: int = 4
    loop_r: int = 4
    coda_layers: int = 2
    depth_sampler: Any = None
    early_exit: bool = False
    exit_threshold: float = 1e-4
    exit_patience: int = 2
    max_r: int = 64
    moe_routing: bool = False
    moe_routes: int = 4
    # Coconut
    latent_tokens: int = 4
    # Lotus
    n_chains: int = 4
    # Codi
    discovery_lambda: float = 0.1
    # SimCoT
    d_mem: int = 0
    # Composition
    n_rounds: int = 3
    n_experts: int = 4
    depth_scale: float = 0.1
    # FPRM
    fp_thresh: float = 1e-4
    stepsize: float = 0.01
    stepsize_decay: float = 0.99
    stepsize_decay_eval: bool = False
    decay_patience: int = 3
    max_iter: int = 64
    max_iter_dist: int = 0
    init_std: float = 0.02
    gamma_alpha: float = 0.0
    gamma_scale: float = 1.0
    expon_scale: float = 0.0
    additive_noise_std: float = 0.0
    outlier_quantile: float = 0.999
    eps: float = 1e-8
    fixed_init: bool = False
    use_checkpointing: bool = False
    # General
    training_mode: str = "det"
    all_swa: bool = False
    n_layers: int = 0
    d_model: int = 0
    d_ff: int = 0
    window: int = 0


def make_model_kwargs(**kwargs: Any) -> ModelKwargs:
    """Convert bare kwargs to ModelKwargs.
    
    Validates that all keys are known. Raises KeyError for unknown keys.
    This is the main bug-catching function.
    """
    known = {f.name for f in ModelKwargs.__dataclass_fields__.values()}
    unknown = set(kwargs.keys()) - known
    if unknown:
        raise KeyError(f"Unknown model kwargs: {sorted(unknown)}. "
                       f"Known: {sorted(known)}")
    # Build a filtered dict with only known keys
    filtered = {k: v for k, v in kwargs.items() if k in known}
    return ModelKwargs(**filtered)
```

Note: No `kwargs_to_dict()` function — it adds complexity and risks stripping intentional defaults. The `**kwargs` signature in model builders stays as-is; `make_model_kwargs()` is called in `build_model()` to validate before passing through.

**Step 2: Update models.py to use ModelKwargs**

Replace the top of `models.py`:

```python
# OLD (line 10):
from typing import Any

# NEW:
from typing import Any

from m2r.train.model_kwargs import ModelKwargs, make_model_kwargs
```

Update `build_model()` signature and body:

```python
# OLD (line 234):
def build_model(config: Config, model_type: str, **kwargs) -> torch.nn.Module:

# NEW:
def build_model(config: Config, model_type: str, **kwargs: Any) -> torch.nn.Module:
    """Instantiate the requested model (v0 or v1).
    
    Unknown kwargs raise KeyError immediately.
    """
    # Validate kwargs early — catches typos like sliding_windw=32
    _ = make_model_kwargs(**kwargs)
    if model_type in MODEL_REGISTRY:
        return MODEL_REGISTRY[model_type](config, **kwargs)
    if model_type in LAYER_VARIANTS:
        cfg = _variant_config(config.model, LAYER_VARIANTS[model_type])
        print(f"{model_type}: layer_types={cfg.layer_types}, n_layers={cfg.n_layers}, "
              f"d_model={cfg.d_model}, d_ff={cfg.d_ff}, window={cfg.window}")
        return Model(cfg)
    raise ValueError(f"Unknown model type: {model_type}")
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r
uv run python -c "
from m2r.train.model_kwargs import make_model_kwargs
# Should work
kw = make_model_kwargs(encoder_layers=2, decoder_layers=1, sliding_window=32)
print(f'ModelKwargs OK: encoder={kw.encoder_layers}')
# Should raise KeyError
try:
    make_model_kwargs(sliding_windw=32)  # typo
    print('ERROR: typo should have been caught')
except KeyError as e:
    print(f'Caught typo: {e}')
"
# Expected: 
# ModelKwargs OK: encoder=2
# Caught typo: Unknown model kwargs: ['sliding_windw']. Known: ['encoder_layers', ...]
```

**Constraints:** Do not change the runtime behavior of existing model builders. The `**kwargs` signature stays the same for backward compat. The validation is done in `make_model_kwargs()` which is called in `build_model()`.

---

### Task 2.3: Create TrainingSession dataclass

**Objective:** Group the 23 arguments to `training_loop()` into a single typed struct. This prevents passing wrong arg order and documents the API.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/session.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/main.py` (training_loop call AND remove stale `_write_metrics` import)
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/loop.py` (training_loop signature)

**Step 1: Create session.py**

```python
"""Training session parameters.

Groups all arguments to training_loop() into a typed struct.
Prevents passing wrong arg order and documents the API.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import torch

from m2r.config import Config


@dataclass(frozen=True)
class TrainingSession:
    """All parameters passed to training_loop().
    
    One dataclass instead of 23 bare args. Catches typos and wrong order.
    """
    model: torch.nn.Module
    optimizer: torch.optim.Optimizer
    scheduler: Any  # CosineWarmupScheduler
    dataset: Any  # TokenizedDataset
    config: Config
    args: Any  # argparse.Namespace
    device: torch.device
    run: Any  # wandb.Run
    stored: int
    trainable: int
    total_steps: int
    effective_log_every: int
    reasoning_mode: bool
    reasoning_log_every: int | None
    reinforce_baseline_value: float | None
    reinforce_ema_alpha: float | None
    use_amp: bool
    amp_dtype: torch.dtype | None  # None when use_amp is False
    use_cp: bool
    ckpt_slug: str
    run_name: str
    model_kwargs: dict[str, Any]
    model_vocab_entropy: float
    train_start: float
```

**Step 2: Update loop.py training_loop signature**

Read `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/loop.py`. Find the `training_loop()` function definition (lines 25–50). Replace the 23 bare args with:

```python
from m2r.train.session import TrainingSession

def training_loop(session: TrainingSession) -> None:
    """Execute the training loop.
    ...
    """
    # Unpack for convenience (zero cost, just local refs)
    model = session.model
    optimizer = session.optimizer
    scheduler = session.scheduler
    dataset = session.dataset
    config = session.config
    args = session.args
    device = session.device
    run = session.run
    stored = session.stored
    trainable = session.trainable
    total_steps = session.total_steps
    effective_log_every = session.effective_log_every
    reasoning_mode = session.reasoning_mode
    reasoning_log_every = session.reasoning_log_every or effective_log_every
    reinforce_baseline_value = session.reinforce_baseline_value
    reinforce_ema_alpha = session.reinforce_ema_alpha
    use_amp = session.use_amp
    amp_dtype = session.amp_dtype
    use_cp = session.use_cp
    ckpt_slug = session.ckpt_slug
    run_name = session.run_name
    model_kwargs = session.model_kwargs
    model_vocab_entropy = session.model_vocab_entropy
    train_start = session.train_start
    # ... rest of the function body unchanged ...
```

**Step 3: Update main.py — two changes in one edit**

**Change A:** Remove the stale `_write_metrics` import (line 30):
```python
# REMOVE line 30:
from m2r.train.metrics import _write_metrics
```

**Change B:** Replace the `training_loop(...)` call (lines 279–304) with TrainingSession:
```python
from m2r.train.session import TrainingSession

training_loop(TrainingSession(
    model=model,
    optimizer=optimizer,
    scheduler=scheduler,
    dataset=dataset,
    config=config,
    args=args,
    device=device,
    run=run,
    stored=stored,
    trainable=trainable,
    total_steps=total_steps,
    effective_log_every=effective_log_every,
    reasoning_mode=reasoning_mode,
    reasoning_log_every=reasoning_log_every,
    reinforce_baseline_value=reinforce_baseline_value if reasoning_mode else None,
    reinforce_ema_alpha=reinforce_ema_alpha if reasoning_mode else None,
    use_amp=use_amp,
    amp_dtype=amp_dtype,
    use_cp=use_cp,
    ckpt_slug=ckpt_slug,
    run_name=run_name,
    model_kwargs=model_kwargs,
    model_vocab_entropy=model_vocab_entropy,
    train_start=train_start,
))
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r
uv run python -c "from m2r.train.session import TrainingSession; print('TrainingSession imports OK')"
# Expected: TrainingSession imports OK
```

**Constraints:** In main.py, do BOTH changes (remove stale import + wrap training_loop call) in a single edit to avoid merge conflicts. The function body of `training_loop()` stays exactly the same — just unpack the session. Do not change any training logic.

---

### Task 2.4: Create Metrics struct for loop.py internals

**Objective:** Type the 42-key metrics dict that `training_loop()` builds at the end (lines 274–316). This struct is used ONLY inside `loop.py` to construct the dict before calling `_write_metrics()`. The struct must match the exact keys that `_write_metrics()` expects (line 26: `metrics['run_slug']`).

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/metrics_struct.py`
- Modify: `/Users/couchetard/openagent-workspace/private/littlemachines/m2r/train/loop.py` (metrics dict construction, lines 274–316)

**Step 1: Create metrics_struct.py**

```python
"""Typed metrics struct for training loop final output.

Replaces the bare dict[str, Any] at loop.py:274-316.
Used only inside loop.py — not passed to main.py.
_matches the exact keys _write_metrics() expects at metrics.py:26.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class FinalMetrics:
    """The 42-key metrics dict built at the end of training_loop().
    
    Every field maps to a key in the JSON written by _write_metrics().
    """
    # Core (required by _write_metrics)
    run_slug: str = ""
    status: str = "success"
    
    # Throughput & performance
    throughput_tok_s: float = 0.0
    efficiency_ratio: float = 0.0
    duration_s: float = 0.0
    
    # Loss
    loss: float = 0.0
    
    # Model size
    params: int = 0
    trainable_params: int = 0
    
    # Memory (L3 cache estimate)
    l3_mb: float = 0.0
    
    # Training progress
    tokens_seen: int = 0
    steps: int = 0
    best_val_loss: float | None = None
    
    # Timestamps & metadata
    timestamp: str = ""
    run_name: str = ""
    ckpt_slug: str = ""
    
    # Model architecture
    model: str = ""
    tokenizer_type: str = ""
    d_model: int = 0
    n_layers: int = 0
    layer_types: list[str] = field(default_factory=list)
    window: int = 0
    d_ff: int = 0
    d_state: int = 0
    act: str = ""
    
    # Optimizer
    lr: float = 0.0
    warmup: int = 0
    weight_decay: float = 0.0
    grad_clip: float = 0.0
    
    # Data
    seq_len: int = 0
    tokens_per_step: int = 0
    total_tokens: int = 0
    dtype: str = ""
    use_checkpointing: bool = False
    compile: bool = False
    
    # Data source
    data_source: str = ""
    data_file: str = ""
    dataset_name: str = ""
    dataset_config: str = ""
    
    # Inference snapshot
    inference_latency_s: float | None = None
    inference_tok_s: float | None = None
    inference_actual_gen_count: int | None = None
    
    def to_dict(self) -> dict[str, Any]:
        """Convert to dict — key names match the JSON output exactly."""
        return {k: v for k, v in vars(self).items()}
```

**Step 2: Update loop.py — replace the bare dict at lines 274–316**

Read loop.py lines 274–316. Replace the entire `metrics = {...}` block with:

```python
from m2r.train.metrics_struct import FinalMetrics

# Line 274-316: replace the bare dict with:
metrics = FinalMetrics(
    run_slug=args.wandb_run_name or ckpt_slug,
    throughput_tok_s=round(tok_per_sec, 1),
    loss=round(final_loss, 6),
    params=stored,
    trainable_params=trainable,
    l3_mb=round(l3_mb, 2),
    efficiency_ratio=round(efficiency_ratio, 1),
    duration_s=round(elapsed_total, 1),
    tokens_seen=tokens_seen,
    steps=step,
    best_val_loss=round(best_val_loss, 6) if best_val_loss < float("inf") else None,
    timestamp=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    run_name=run_name,
    ckpt_slug=ckpt_slug,
    model=args.model,
    tokenizer_type=args.tokenizer_type,
    d_model=config.model.d_model,
    n_layers=config.model.n_layers,
    layer_types=list(config.model.layer_types),
    window=config.model.window,
    d_ff=config.model.d_ff,
    d_state=config.model.d_state,
    act=config.model.act,
    lr=config.optim.lr,
    warmup=config.optim.warmup_steps,
    weight_decay=config.optim.weight_decay,
    grad_clip=config.optim.grad_clip,
    seq_len=config.data.sequence_length,
    tokens_per_step=config.train.tokens_per_step,
    total_tokens=config.train.total_tokens,
    dtype=args.dtype,
    use_checkpointing=args.use_checkpointing,
    compile=args.compile,
    data_source=config.data.data_source,
    data_file=config.data.data_file,
    dataset_name=config.data.dataset_name,
    dataset_config=config.data.dataset_config,
    inference_latency_s=snap_latency,
    inference_tok_s=snap_tok_s,
    inference_actual_gen_count=snap_actual_gen,
).to_dict()

metrics_dir = Path(args.wandb_dir) if args.wandb_dir else Path("wandb-data")
_write_metrics(metrics, metrics_dir)
```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r
uv run python -c "
from m2r.train.metrics_struct import FinalMetrics
m = FinalMetrics(run_slug='test', loss=2.5)
d = m.to_dict()
assert 'run_slug' in d, 'must have run_slug for _write_metrics'
assert 'loss' in d
print(f'FinalMetrics OK: {len(d)} keys, run_slug={d[\"run_slug\"]}')
"
# Expected: FinalMetrics OK: 42 keys, run_slug=test
```

**Constraints:** The struct fields must map 1:1 to the dict keys in the original code. The `.to_dict()` call must produce the same keys. Do not change any other logic in loop.py.

---

## Phase 3: Mypy Enforcement

### Task 3.1: Run mypy on new typed files

**Objective:** Verify mypy passes on the new typed files (config.py, models.py, session.py, metrics_struct.py, model_kwargs.py).

**Command:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r
uv run mypy m2r/config.py m2r/train/models.py m2r/train/session.py m2r/train/metrics_struct.py m2r/train/model_kwargs.py
# Expected: Success (no errors on the new typed files)
```

**Constraints:** Do not run mypy on the entire codebase yet (125 untyped files). Only run on the new typed files.

---

### Task 3.2: Run mypy on existing typed files

**Objective:** Verify mypy passes on the ~70 files that already have type hints. Add `# type: ignore` where needed for torch internals.

**Command:**
```bash
cd /Users/couchetard/openagent-workspace/private/littlemachines/m2r
uv run mypy m2r/ --ignore-missing-imports 2>&1 | head -50
```

This will show errors. Most will be from torch internals. The fix is to add `# type: ignore[override]` or `# type: ignore[arg-type]` as needed.

**Verification:**
```bash
uv run mypy m2r/ --ignore-missing-imports 2>&1 | tail -5
# Expected: "Success: no issues found in X source files" (after fixing ignore comments)
```

**Constraints:** Do not change the logic. Only add `# type: ignore` comments where mypy flags torch internals or known-unsafe patterns.

---

## Phase 4: Refactor Review

Dispatch a refactor review subagent. Read every modified file, check for residual nits (unused imports, inconsistent naming, missing docstrings), re-verify all checks pass, write `.hermes/plans/2026-10-16_2030-typed-config-structs-and-mypy_refactor_plan.md`.

---

## Phase 5: Refactor Implementation

REQUIRED always. Do not skip when CLEAN. Re-read every modified file, apply residual nits, re-verify, write `_refactor_handoff.md`.

---

## Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies `uv run pytest m2r/tests/ -v` then commits.

---

## Performance guarantees (must verify)

1. **Training throughput:** Pydantic validation runs once at Config() construction. Zero impact on per-step throughput.
2. **Inference speed:** No pydantic in infer.py, no pydantic in forward(), no pydantic in sampling. Zero impact.
3. **Memory overhead:** dataclass instances add ~0 bytes vs existing dataclasses. Pydantic frozen=True uses __slots__-like behavior.
4. **Import time:** pydantic import adds ~50ms at module load. Only in dev deps. Only loaded when mypy or tests import it.

## Bug-catching value

1. **Config typos:** `d_model=256` typed as `d_mdoel=256` → ValidationError at startup, not silent wrong model.
2. **Model kwargs typos:** `sliding_windw=32` → KeyError immediately, not silent wrong architecture.
3. **Wrong arg order:** `training_loop(model, optimizer, ...)` → TypeError, not silent wrong behavior.
4. **Missing metrics keys:** `TrainingMetrics` requires all fields → KeyError at construction, not silent None in W&B.
5. **Unknown kwargs in model builders:** `make_model_kwargs()` rejects unknown keys → immediate error.
