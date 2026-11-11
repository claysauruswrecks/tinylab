# Plan: Composition Model Refactor + 32k/64k Context Sweep

## Phase 0 — Source Review

### Current problem

`CompositionModel` conflates two independent axes:

- **`n_layers`** (ModelConfig.n_layers) — number of physical blocks in the stack
- **`n_rounds`** (CompositionModel.n_rounds) — number of depth-loop iterations

In `tinylab/train/models.py` (line 266), `n_rounds` is set from `config.model.n_layers`. This means the YAML config `n_layers: 6` produces 6 rounds of a single block (`n_blocks=1`), not 6 physical layers. The parameter count formula in `stored_params()` also treats `n_blocks` as the sole layer count, so `n_layers` from YAML is invisible to param accounting.

The 16k sweep confirms this causes confusion: the wiki log calls `n_layers` "rounds" and "depth" interchangeably, and the grid sweeps `n_layers` as if it were depth, when it should be physical layers.

### New architecture: layer 0 anchor + looped remainder

Per user direction:
- **Layer 0** = first block (always built, never looped). Acts as the anchor/embedding layer. Its output is cached at the start of the forward pass.
- **Layers 1..N-1** = remaining blocks (looped via `n_rounds`). Each round passes through these blocks.
- **Re-injection** = cache the output of layer 0 at the start of the forward pass, re-inject it at each loop round using the boundary operator: `RMSNorm(state) + alpha * layer0_output`.
- **n_layers default = 3** (layer 0 anchor + 2 looped layers). This gives a minimal but complete architecture: one anchor layer, two looped layers.

### What needs to change

1. **`n_layers`** → total physical layer count (default 3). Layer 0 is always built first.
2. **`n_rounds`** → depth-loop iterations over layers 1..N-1 (separate from `n_layers`). Default 3.
3. **`n_experts`** → expand from `(1,2,4,8)` to `(1,2,3,4,5,6)`.
4. **Learned depth_scale expert** → add one extra expert in the router that outputs a continuous scale factor for the residual branch output. The scale ranges from 0.0 to 1.0, and the model learns per-token how much of the branch function to apply. DeepLoop's `α = sqrt(2N)` applies to the skip connection (deterministic, per paper). The learned scale modulates the branch output: `x = Norm(α * x + scale * f(x))`.
5. **`n_blocks`** becomes derived from `n_layers` (no separate constructor arg).
6. **Re-injection** → add optional input re-injection using boundary operator pattern from LoopBlock.

### Files to modify

| File | Change |
|------|--------|
| `tinylab/model/composition_model.py` | `__init__` signature, `body()` forward, `stored_params()` formula |
| `tinylab/train/models.py` | `_build_composition()` wiring |
| `tinylab/model/mor_router.py` | `DEPTHS` tuple, `n_levels` validation, scale expert |
| `tinylab/tests/test_composition_model.py` | Update all test constructors |
| `tinylab/bench/suites/training_grid.py` | `CompositionModel` construction |
| `tinylab/bench/suites/composed_models.py` | `CompositionModel` construction |
| `tinylab/bench/suites/bench_seq_scaling.py` | `CompositionModel` construction |
| `tinylab/bench/suites/model_bench.py` | `CompositionModel` construction |
| `tinylab/bench/utils/model_factory.py` | `CompositionModel` construction |
| `tinylab/bench/suites/bench_all_families.py` | `CompositionModel` construction |
| `tinylab/tests/test_min_cfg_factory.py` | `CompositionModel` construction |
| `tinylab/tests/test_context_window_extensions.py` | `CompositionModel` construction |
| `tinylab/tests/test_model_variants.py` | `CompositionModel` construction |

### Design decisions

**Why default n_layers=3?**
- Layer 0 (anchor) + 2 looped layers is the minimal complete architecture
- Matches the SandwichModel intuition: prelude (layer 0) → core (looped layers) → coda (readout)
- With `n_rounds=3`, effective unrolled depth = 6 (2 looped layers × 3 rounds)
- Users can increase `n_layers` to 4, 6 to add more looped layers

**Why default n_experts=3?**
- Defaults to `n_rounds` so `n_experts <= n_rounds` constraint is always satisfied
- Matches the constraint: gating is meaningful for all experts
- Grid sets `n_experts = n_rounds` per-run

**Why expand experts to 1-6?**
- The old `(1,2,4,8)` had a gap: no 3, 5
- 6 experts gives fine-grained control over token-level compute allocation
- Matches the depth range we'll sweep (n_rounds: 1, 3, 6)

**Why add a learned depth_scale expert?**
- DeepLoop's `α = sqrt(2N)` provides the deterministic skip connection scaling (per the paper)
- The skip connection is amplified: `α * x` where `N` is unrolled depth
- A learned per-token scale on the branch output lets the model control how much of `f(x)` to apply
- Scale ranges from 0.0 to 1.0 via sigmoid — no frozen base
- When scale ≈ 1.0, full branch output: `x = Norm(α * x + f(x))`
- When scale ≈ 0.0, no branch output: `x = Norm(α * x)` — skip-only pass
- This matches the user's intent: "provide a range but let the model decide what the specific number is"

**Why re-injection?**
- Wiki says: "Re-injection of e is not cosmetic. Without it, the shared transition becomes an unconditioned dynamical system."
- Layer 0 output serves as the anchor embedding `e`
- Boundary operator: `RMSNorm(state) + alpha * layer0_output` at each round
- This is the same pattern as LoopBlock in SandwichModel

---

## Phase 1 — Refactor: decouple n_layers from n_rounds

### Task 1.1 — Update MoRRouter: discrete experts + continuous scale head

**File:** `tinylab/model/mor_router.py`

Update `DEPTHS` and add a continuous scale head:

```python
class MoRRouter(nn.Module):
    """Map each token to a recursion depth, with optional continuous scale.

    Args:
        d_model: Hidden size.
        n_levels: How many discrete depths to use (default 6 → 1..6).
        scale_range: (min, max) for the continuous scale expert.
                     If None, no scale expert is added.
    """

    DEPTHS = (1, 2, 3, 4, 5, 6)

    def __init__(
        self,
        d_model: int,
        n_levels: int = 6,
        scale_range: tuple[float, float] | None = (0.0, 1.0),
    ) -> None:
        super().__init__()
        if n_levels < 1 or n_levels > len(self.DEPTHS):
            raise ValueError(f"n_levels must be in 1..{len(self.DEPTHS)}, got {n_levels}")
        self.n_levels = n_levels
        self.scale_range = scale_range
        self.has_scale = scale_range is not None

        # Discrete experts: n_levels heads for DEPTHS[:n_levels]
        # Scale expert: 1 extra head outputs a float in [scale_min, scale_max]
        n_heads = n_levels + (1 if self.has_scale else 0)
        self.head = nn.Linear(d_model, n_heads)
        self.register_buffer(
            "depths",
            torch.tensor(self.DEPTHS[:n_levels], dtype=torch.long),
        )
        if self.has_scale:
            self.scale_min, self.scale_max = scale_range
            self.scale_idx = n_levels  # last head index (discrete heads are 0..n_levels-1)

    def assign(self, x: torch.Tensor) -> torch.Tensor:
        """Return integer depths [B, T] in DEPTHS[:n_levels]."""
        logits = self.head(x)  # [B, T, n_heads]
        idx = logits[..., :self.n_levels].argmax(dim=-1)  # [B, T]
        return self.depths[idx]

    def get_scale(self, x: torch.Tensor) -> torch.Tensor:
        """Return per-token scale factor [B, T] in [scale_min, scale_max].

        If no scale expert is configured, returns a tensor of ones.
        """
        if not self.has_scale:
            return torch.ones(x.shape[:2], dtype=x.dtype, device=x.device)
        logits = self.head(x)  # [B, T, n_heads]
        scale_logit = logits[..., self.scale_idx]  # [B, T]
        # Sigmoid → [0, 1], then scale to [scale_min, scale_max]
        scale = torch.sigmoid(scale_logit)
        scale = self.scale_min + scale * (self.scale_max - self.scale_min)
        return scale

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        """Compute routing weights and selected depths.

        Args:
            x: Tensor of shape [B, T, d_model].

        Returns:
            routing_weights: Softmax weights [B, T, n_heads].
            selected_depths: Discrete depth assignments [B, T].
        """
        logits = self.head(x)  # [B, T, n_heads]
        routing_weights = torch.softmax(logits, dim=-1)  # [B, T, n_heads]
        selected_depths = self.assign(x)  # [B, T]
        return routing_weights, selected_depths
```

Key changes:
- `DEPTHS = (1, 2, 3, 4, 5, 6)` — expanded from `(1, 2, 4, 8)`
- `n_levels` defaults to 6 (not 4)
- **New scale head**: one extra output head that outputs a continuous scale via sigmoid scaling to `[scale_min, scale_max]`
- The scale head is **always active** (not gated by argmax) — it runs independently of which discrete expert wins
- `assign()` only looks at the first `n_levels` heads (discrete experts)
- `get_scale()` is a new method that reads the scale head output
- `forward()` returns routing_weights over ALL heads (including scale) and selected_depths from discrete experts only

### Task 1.2 — Update CompositionModel.__init__

**File:** `tinylab/model/composition_model.py`

New constructor signature:

```python
def __init__(
    self,
    c: ModelConfig,
    n_rounds: int = 3,      # depth-loop iterations over layers[1:]
    n_experts: int = 4,      # discrete experts from {1..6} (n_levels)
    re_inject: bool = True,    # boundary operator re-injection (default True)
    nope_layers: int = 0,    # NoPE layers within the looped portion (not layer 0)
) -> None:
```

Changes:
- Remove `n_blocks` parameter. Build `n_layers` unique blocks from `c.n_layers`.
- Remove `depth_scale` parameter. DeepLoop `α = sqrt(2N)` is deterministic.
- Add `n_rounds` parameter (default 3, not 1).
- Add `re_inject` parameter (default True, enables boundary operator).
- Add `nope_layers` parameter (default 0, matches ModelConfig).
- Build blocks: layer 0 is always first, then looped layers 1..N-1.
- Set `self.n_blocks = c.n_layers` (derived, not a constructor arg).
- Set `self.layer0 = self.blocks[0]` (anchor reference).
- Set `self.looped_blocks = self.blocks[1:]` (looped portion).
- **Add validation:** `assert n_experts <= n_rounds, "n_experts must be <= n_rounds (gating cap)"`
- **Add validation:** `assert c.n_layers >= 3, "CompositionModel requires n_layers >= 3 (layer 0 + at least 2 looped layers)"`

Compute DeepLoop `α` and `β` per the paper:
```python
self.n_rounds = n_rounds
self.n_looped = c.n_layers - 1  # layers 1..N-1
self.N = self.n_looped * n_rounds  # unrolled depth
self.alpha = math.sqrt(2 * self.N)  # DeepLoop skip scaling
self.beta = 1.0 / math.sqrt(8 * self.N)  # DeepLoop re-injection scaling
```

Create the router with scale expert:
```python
self.router = MoRRouter(
    d_model=c.d_model,
    n_levels=n_experts,
    scale_range=(0.0, 1.0),  # continuous scale expert
)
```

**DeepLoop alpha/beta for re-injection:**
- Use DeepLoop's separate scalars per the paper:
  - `α = sqrt(2N)` — skip connection scaling (amplifies residual)
  - `β = 1 / sqrt(8N)` — re-injection scaling (gentle pull to anchor)
- Re-injection formula: `state = RMSNorm(state) + beta * layer0_output`
- Beta is much smaller than alpha, so the anchor provides a reference without overwhelming the looped state
- This matches the DeepLoop paper's intent: alpha amplifies the skip, beta tethers to the anchor

**Block construction:**
```python
# Layer 0: always SWA (or NoPE if c.nope_layers includes it)
nope_count = min(c.nope_layers, 1)  # Only layer 0 can be NoPE
effective_types = ["nope"] * nope_count + ["swa"] * (c.n_layers - nope_count)

self.blocks = nn.ModuleList(
    Block(c, k, nope_log_a=c.nope_log_a) for k in effective_types
)

self.layer0 = self.blocks[0]        # Anchor layer (never looped)
self.looped_blocks = self.blocks[1:] # Loopable layers (passed through each round)
```

### Task 1.3 — Update CompositionModel.body()

New forward pass with DeepLoop α, re-injection, and learned scale:

```python
def body(self, idx, mask, use_checkpointing=False):
    doc = doc_ids(idx) if DOC_ISOLATION else None
    x = self._emb[idx]  # [B, T, d_model]

    # Layer 0: process once, cache output as anchor
    if use_checkpointing:
        layer0_out = torch.utils.checkpoint.checkpoint(
            self.layer0, x, mask, doc, use_reentrant=False
        )
    else:
        layer0_out = self.layer0(x, mask, doc)

    # Cache layer 0 output for re-injection
    if self.re_inject:
        e = layer0_out  # anchor embedding

    # Get per-token scale factors from the scale expert
    scale = self.router.get_scale(x)  # [B, T] in [0.0, 1.0]

    # Looped rounds
    for round_i in range(self.n_rounds):
        token_depth = self.router.assign(x)  # [B, T]

        for block in self.looped_blocks:
            if use_checkpointing:
                block_out = torch.utils.checkpoint.checkpoint(
                    block, x, mask, doc, use_reentrant=False
                )
            else:
                block_out = block(x, mask, doc)

            # MoR gating
            active = (token_depth > round_i).unsqueeze(-1)
            block_out = torch.where(active, block_out, x)

            # DeepLoop residual: x = Norm(α * x + scale * f(x))
            # α = sqrt(2N) from the paper, applied to skip connection
            # scale from learned expert, modulates branch output
            x = x * self.alpha + scale.unsqueeze(-1) * block_out
            x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()  # RMSNorm

            # Re-injection: mix state with layer 0 anchor
            if self.re_inject:
                # Boundary operator: RMSNorm(state) + beta * layer0_output
                # beta = 1/sqrt(8N) — gentle pull to anchor (per DeepLoop paper)
                h_norm = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
                x = h_norm + self.beta * e

    return self.nf(x)
```

**DeepLoop residual formula (per the paper):**
- `x_{i+1} = Norm(α * x_i + scale * f(x_i))` where `α = sqrt(2N)`
- Re-injection: `RMSNorm(x) + β * layer0_output` where `β = 1/sqrt(8N)`
- The learned scale modulates the branch output `f(x)` per token
- DeepLoop `α` amplifies the skip connection (not a bug — the paper says this)
- DeepLoop `β` gently tethers the state to the anchor (much smaller than α)
- For l3, r3: N=6, α=sqrt(12)≈3.46, β=1/sqrt(48)≈0.14
- For l6, r6: N=30, α=sqrt(60)≈7.75, β=1/sqrt(240)≈0.06
- The RMSNorm after the sum restores the stream scale

### Task 1.4 — Update stored_params()

Update formula to account for layer 0 + looped blocks + scale head:

```python
def stored_params(self) -> int:
    d = self.c.d_model
    vocab = self.c.vocab_size
    nb = self.n_blocks  # = c.n_layers
    ff = self.c.d_ff

    emb = vocab * d

    # Norms: 2 per block + 1 final norm
    norms = (2 * nb + 1) * d

    # MLP per block
    mlp = 3 * d * ff

    # SWA body per block
    qh = self.c.q_heads
    kvh = self.c.kv_heads
    dh = self.c.d_head
    swa_cost = (
        d * qh * dh          # wq
        + 2 * d * kvh * dh   # wk + wv
        + qh * dh * d        # wo
    )
    blocks_total = nb * (swa_cost + mlp)

    # MoR router: n_experts discrete heads + 1 scale head
    n_router_heads = self.router.n_levels + (1 if self.router.has_scale else 0)
    router_params = d * n_router_heads + n_router_heads

    # Logit bias if enabled
    bias = vocab if self.c.logit_bias != "none" else 0

    # DeepLoop alpha/beta buffers (2 scalar buffers, not trainable params)
    total = emb + norms + blocks_total + router_params + bias
    return total
```

### Task 1.5 — Update train/models.py builder

**File:** `tinylab/train/models.py` (line 261-282)

```python
@register_model("composition")
def _build_composition(config: Config, **kwargs) -> torch.nn.Module:
    n_rounds = int(kwargs.get("n_rounds", 3))
    n_experts = int(kwargs.get("n_experts", 4))
    re_inject = bool(kwargs.get("re_inject", True))
    nope_layers = int(kwargs.get("nope_layers", 0))
    model = CompositionModel(
        config.model,
        n_rounds=n_rounds,
        n_experts=n_experts,
        re_inject=re_inject,
        nope_layers=nope_layers,
    )
    warnings.warn(
        "CompositionModel: layers={}, rounds={}, experts={}, "
        "re_inject={}, unrolled_depth={}, alpha={:.2f}, beta={:.3f}, "
        "params={:,}".format(
            config.model.n_layers, n_rounds, n_experts,
            re_inject, model.N, model.alpha, model.beta, model.stored_params()
        )
    )
    return model
```

Key change: `n_rounds` no longer comes from `config.model.n_layers`. The YAML `n_layers` now controls physical layer count only.

### Task 1.6 — Update all bench/test constructions

Update every `CompositionModel(...)` call across bench suites and tests:
- Remove `n_blocks=` argument
- Add `n_rounds=` where previously implicit (default 3)
- Update `n_experts` values where hard-coded to 2 or 4
- Add `re_inject=True` where explicitly testing without re-injection

Files:
- `tinylab/bench/suites/training_grid.py` line 82
- `tinylab/bench/suites/composed_models.py` line 127
- `tinylab/bench/suites/bench_seq_scaling.py` line 67
- `tinylab/bench/suites/model_bench.py` line 85
- `tinylab/bench/suites/bench_all_families.py` lines 1130, 1677
- `tinylab/bench/utils/model_factory.py` line 42
- `tinylab/tests/test_composition_model.py` (all ~20 calls)
- `tinylab/tests/test_min_cfg_factory.py` line 304
- `tinylab/tests/test_model_variants.py` lines 199-234
- `tinylab/tests/test_context_window_extensions.py` lines 284-325

---

## Phase 2 — Grid design for 32k/64k context sweep

### Design rationale

From the 16k sweep results:

1. **l1 is fastest but loses at 16k** — depth helps at long context
2. **l12 w128 at 16k actually improved loss** — but throughput was too low
3. **Inference is the bottleneck** — need to keep it ≥25 tok/s
4. **Small windows (w64) are best for deeper models** — deeper models propagate info through depth, not window
5. **d128 is the sweet spot** — d256 is 2× slower, d512 is 4× slower with worse loss

### Grid parameters

| Parameter | Values | Rationale |
|-----------|--------|-----------|
|| **seq_len** | 16384, 32768, 65536 | 16k baseline (from prior sweep), 32k/64k targets |
| **n_layers** | 3, 6 | 3 = default (layer0 + 2 looped), 6 = deep stack (layer0 + 5 looped) |
| **n_rounds** | 1, 3, 6 | 1 = flat, 3 = moderate loop, 6 = deep loop |
| **window** | 64, 128 | 64 = small (deep models), 128 = moderate |
| **d_model** | 128, 256 | 128 = fast, 256 = capacity |

**Expert constraint:** `n_experts` is **not** a free grid parameter. It is set per-run as `n_experts = n_rounds`. This ensures the gating is meaningful for all experts. The grid has 3 × 2 × 3 × 2 × 2 = **72 experiments** (seq_len × n_layers × n_rounds × window × d_model).

The learned scale expert (0.0–1.0) and DeepLoop `α = sqrt(2N)` are **always on** in the grid. They are not swept separately — the model learns scale during training, and `α` is deterministic from `N`.

### Early stopping thresholds

Stop each experiment after **5 minutes** if both thresholds are not met:
- Training throughput ≥ 100k tok/s
- Inference throughput ≥ 25 tok/s

This is enforced in the bench runner (see Task 2.3).

### Expected outcomes

- **Fast configs** (d128, l3, r3, w64, experts=3): should hit 100k+ train, 25+ infer at 32k (N=6, α=3.46)
- **Capacity configs** (d256, l6, r6, w128, experts=6): should hit lower throughput but better loss at 64k (N=30, α=7.75)
- **Flat configs** (r1, experts=1): N=2 for l3, α=2.0 — minimal loop, baseline for comparison
- **Learned scale**: the model should learn to use higher scale for complex tokens and lower for simple ones

---

## Phase 3 — Implement the grid

### Task 3.1 — Create grid config YAML

**File:** `tinylab/bench/experiments_composition_32k_sweep.yaml`

Standard grid format with all 24 parameter combinations. Each run:
- 25M tokens (same as 16k sweep for fair comparison)
- lr=0.001, warmup=2000
- unicode tokenizer
- Nemotron-Pretraining-Formal-Logic dataset

### Task 3.1 — Wire composition params through bench pipeline

The bench pipeline drops composition params because `ExperimentDef` and `build_train_args` don't know about them. Fix:

1. **`ExperimentDef`** (`tinylab/bench/runners/experiment_def.py`): Add `n_rounds`, `n_experts`, `re_inject` fields + `from_dict`/`to_dict` support.
2. **`build_train_args`** (`tinylab/bench/runners/launch.py`): Emit `--n-rounds`, `--n-experts`, `--re-inject` CLI args from experiment def.
3. **`cli.py`**: Add `--re-inject` flag arg (already has `--n-rounds` and `--n-experts`).
4. **`config.py`**: `assemble_model_kwargs()` passes `re_inject` to builder when `--re-inject` is set.
5. **`Makefile`**: Point `train-production-reasoning-global` and `train-production-reasoning-global-parallel` targets to `experiments_grid_global_new.yaml`.

### Task 3.2 — Implement early stopping in bench runner

**File:** `tinylab/bench/runners/parallel_grid.py` (or the serial runner used)

Add timeout check:
```python
# After each val step, check:
if elapsed_seconds > 300:  # 5 minutes
    if throughput < 100000 or inference < 25:
        status = "timeout"
        break
```

### Task 3.3 — Run the sweep

Use serial mode (parallel mode was unreliable in the 16k sweep — crashed at 4-worker and 2-worker).

---

## Phase 4 — Tests

### Task 4.1 — Update test_composition_model.py

Update all constructors:
- Remove `n_blocks=`
- Add `n_rounds=` where needed
- Update `n_experts` values to be ≤ 6
- Verify `n_layers >= 3` constraint

### Task 4.2 — Add new tests

1. **n_layers builds correct block count** — verify `len(model.blocks) == c.n_layers`
2. **Layer 0 is always first block** — verify `model.layer0 == model.blocks[0]`
3. **Looped blocks are layers 1..N-1** — verify `model.looped_blocks == model.blocks[1:]`
4. **n_rounds independent of n_layers** — verify changing n_rounds doesn't change block count
5. **Expert depths 1-6 valid** — verify all discrete depths are in {1,2,3,4,5,6}
6. **Scale expert outputs float in [0.0, 1.0]** — verify scale range
7. **n_layers=3 default** — verify default constructor uses n_layers=3
8. **n_layers=2 raises assertion** — verify minimum constraint requires at least 3
9. **re_inject=True default** — verify default uses re-injection
10. **re_inject=False works** — verify model builds without re-injection
11. **re-injection uses DeepLoop beta** — verify boundary operator uses `self.beta` (1/sqrt(8N)), not alpha
12. **n_experts <= n_rounds constraint** — verify assertion fires on violation
13. **scale head has 1 extra router parameter** — verify stored_params accounts for scale head
14. **DeepLoop α = sqrt(2N)** — verify alpha is computed correctly for each config
15. **scale × branch applied correctly** — verify learned scale modulates block output

### Task 4.3 — Run full test suite

```bash
cd tinylab
uv run pytest tinylab/tests/test_composition_model.py -v
uv run pytest tinylab/tests/test_model_variants.py -v
```

---

## Phase 5 — Verify and commit

### Task 5.1 — Run composition model tests

Confirm all tests pass after refactor.

### Task 5.2 — Quick smoke test

Run a single experiment with the new config:
- d128, l3, r3, w64, seq_len=4096
- Verify: trains, loss decreases, inference works

### Task 5.3 — Update wiki

- Update `wiki/concepts/m2r-model-variants.md` — CompositionModel entry
- Update `wiki/concepts/input-reinjection.md` — note CompositionModel implementation
- Update `wiki/research-logs/` — link to new grid when ready
- Update `wiki/index.md` — if new pages created

---

## Risk assessment

|| Risk | Mitigation ||
|------|-----------||
|| Breaking existing trained checkpoints | YAML configs that set `n_layers` will now build different models. Document in release notes. ||
|| DeepLoop α amplifies skip (3.46× for l3,r3) | The RMSNorm after the sum restores stream scale. This is per the paper — the amplification prevents gradient vanishing across shared weights. ||
|| Beta re-injection is very small (0.14 for l3,r3) | This is intentional — beta provides a gentle tether to layer 0 without overwhelming the looped state. The paper designed beta this way. ||
| Bench runner early stopping kills valid runs | 5 min is generous for d128 configs (l1 at 4k took ~48s). Only deep configs at 64k would hit it. |
| Expert expansion changes routing behavior | New DEPTHS=(1..6) changes argmax distribution. This is intentional — finer granularity. |
| Re-injection adds compute per round | RMSNorm + scalar multiply is ~1% overhead. Negligible vs block forward. |
|| Learned scale adds instability | Scale is clamped to [0.0, 1.0] via sigmoid. The DeepLoop α provides theoretical grounding for skip scaling. |

---

## Summary

**What changes:**
1. `n_layers` now controls total physical layer count (default 3)
2. Layer 0 is always built first and never looped (anchor layer)
3. Layers 1..N-1 are looped via n_rounds
4. `n_rounds` is separate from `n_layers` (default 3)
5. Experts expand to {1,2,3,4,5,6}
6. **Learned scale expert added** — one extra router head outputs a continuous scale in [0.0, 1.0] that modulates the branch output. No frozen base.
7. **DeepLoop α = sqrt(2N)** — deterministic skip connection scaling per the paper. N = (n_layers - 1) × n_rounds. For l3,r3: α=3.46. For l6,r6: α=7.75.
8. **n_experts is set to n_rounds per-run** so gating is meaningful for all experts
9. **assert n_experts <= n_rounds** in constructor
10. **Re-injection added** using boundary operator pattern (RMSNorm(state) + beta * layer0, where beta = 1/sqrt(8N))
11. New 72-experiment grid at 16k/32k/64k with early stopping

**What stays the same:**
1. MoR gating logic (freeze tokens when depth ≤ round)
2. Block construction (SWA + NoPE support)
3. Loss function (full cross-entropy on last position)
4. Tied embedding readout

**What changed from the paper:**
1. We add a learned scale expert on top of DeepLoop's deterministic α — the paper has no learned residual coefficients
2. We use re-injection (boundary operator) which is a separate technique from DeepLoop
3. The DeepLoop paper uses `x = Norm(α * x + f(x))` — we add `scale * f(x)` where scale is learned per-token
4. We use separate `alpha = sqrt(2N)` (skip scaling) and `beta = 1/sqrt(8N)` (re-injection), per the DeepLoop paper. LoopBlock in our code uses alpha for both — we follow the paper instead.
