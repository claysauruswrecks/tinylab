---
title: Nemotron Top Models — Full Context + Pretrain/SFT/Post Plan
created: 2026-11-01
updated: 2026-11-01
type: plan
tags: [nemotron, context-extension, ntk-aware, pretrain, sft, yaRN, swan, full-context]
state: draft
---

# Nemotron Top Models — Full Context + Pretrain/SFT/Post Plan

> **For Hermes:** Use subagent-driven-development skill to implement this plan task-by-task.

**Goal:** Consolidate into one plan that:
1. Fixes the `compiled_loss` bug in `CompositionModel`
2. Adds YaRN context extension (supersedes NTK-Aware) + NoPE layers for full-context access
3. Retrains top architectures (codi, composition, simcot) with window=512 + YaRN
4. Runs pretrain/SFT/post on 8.4B Nemotron dataset
5. Targets OSS release of repo and trained model family

**Dataset availability (downloaded):**
- Pretrain: `nvidia___nemotron-pretraining-specialized-v1.1` (8.4B tokens, 4 configs)
- SFT Math: `nvidia___nemotron-sft-math-v4` (19.25GB)
- OpenCodeReasoning: `~/.cache/huggingface/hub/datasets--nvidia--OpenCodeReasoning` (19.46GB)

**Dataset priority:**
- Primary: Nemotron datasets (auto-detected by default via `is_nemotron_pretrain()`/`is_nemotron_sft()`)
- Legacy option: `littlelearner/LittleCurriculum-Chat` (disabled by default, use `--dataset-name littlelearner/LittleCurriculum-Chat` to enable)
- Config defaults changed in `m2r/config.py`, `tinylab/data/dataset.py`, `tinylab/scripts/train_all.py` to point at Nemotron pretrain

**Research basis:** SWAN (EMNLP 2025), YaRN (ICLR 2024), SWAA (Dec 2025), NHA (ACL 2026). All verified via web research 2026-11-01.

**Plan slug:** `nemotron-pipeline-top-models`

**Repo root:** `/Users/couchetard/openagent-workspace/private/tinylab`

**Code root:** `/Users/couchetard/openagent-workspace/private/tinylab/m2r`

---

## Execution tracking

| Phase | Status | Commit |
|-------|--------|--------|
| 0 Plan review | pending | |
| 1.0 Add benchmark suite coverage for new building blocks | pending | |
| 1.1 Fix CompositionModel compiled_loss | pending | |
| 1.2 Add YaRN context extension support | pending | |
| 1.3 Add NoPE layer support (SWAN pattern) | pending | |
| 1.4 Retrain codi with window=512 + YaRN + NoPE | pending | |
| 1.5 Retrain composition with window=512 + YaRN + NoPE | pending | |
| 1.6 Retrain simcot with window=512 + YaRN + NoPE | pending | |
| 1.7 Update wiki with retrain results | pending | |
| 2 Pretrain (8.4B Nemotron) | pending | |
| 2.1 Pretrain composition on 8.4B | pending | |
| 2.2 Pretrain codi on 8.4B | pending | |
| 2.3 Pretrain simcot on 8.4B | pending | |
| 3 SFT (Nemotron-SFT-Math + OpenCodeReasoning) | pending | |
| 3.1 SFT best pretrain model | pending | |
| 3.2 SFT verification | pending | |
| 4 Post (RL alignment) | pending | |
| 4.1 RL training setup | pending | |
| 4.2 RL training | pending | |
| 5 Handoff + OSS release | pending | |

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

### Task 1.0: Add benchmark suite coverage for new building blocks

**Objective:** Expand the benchmark suite (`tinylab/bench/suites/bench_layers.py` + grid suites) to measure forward pass latency for every building block that the nemotron plan introduces or modifies. This ensures empirical validation of forward/backward/latency properties before training on the 8.4B dataset.

**Research basis:** The `m2r/component_suite_mapping.md` audit found 40 component classes in `tinylab/model/`. Only 31 are directly benchmarked; 6 are indirect; 3 have no classes; and utility modules are untested. The `bench_layers.py` script only covers 4 components: SlidingWindowAttention, LinearAttention, GLU-MLP, and RMSNorm. The nemotron plan introduces YaRN (RoPE frequency rescaling) and NoPE (full-attention no-position-encoding layers), neither of which has any benchmark coverage.

**Gap analysis — components missing benchmarks:**

| Component | File | Why No Benchmark |
|-----------|------|------------------|
| `BandedSlidingWindowAttention` | `model/v1/banded_swa.py` | Only tested via `V1Model` end-to-end |
| `VectorizedLinearAttention` | `model/v1/vectorized_lin.py` | Only tested via `V1Model` end-to-end |
| `BottleneckFFN` | `model/v1/bottleneck_ffn.py` | Only tested via `V1Model` end-to-end |
| `QKNorm` | `model/v1/qk_norm.py` | Only tested via `V1Model` end-to-end |
| `CastedLinear` | `model/v1/bottleneck_ffn.py` | Only tested via `V1Model` end-to-end |
| `SpectralNormedLinear` | `model/v1/spectral_norm.py` | Only tested via `V1Model` end-to-end |
| `PoolAttention` | `model/lotus_model.py` | Only tested via `LotusModel` end-to-end |
| `MoRRouter` | `model/mor_router.py` | Correctness-only (Suite 9) |
| `MoEMLP` | `model/moe.py` | Correctness-only (Suite 9) |
| `LoopBlock` | `model/loop_block.py` | Correctness-only (Suite 10) |
| **`NoPEAttention`** (new) | `model/swa.py` (new) | **Does not exist yet — will be created in Task 1.3** |
| **`YaRN`** (new) | `model/rope.py` (modified) | **Modifies rope.py — needs isolated frequency-rescaling benchmark** |

**Code changes:**

1. **`tinylab/bench/suites/bench_layers.py`** — Add benchmark functions for:
   - `benchmark_banded_swa(config, seq_len)` — isolate `BandedSlidingWindowAttention` from `model/v1/banded_swa.py`
   - `benchmark_vectorized_lin(config, seq_len)` — isolate `VectorizedLinearAttention` from `model/v1/vectorized_lin.py`
   - `benchmark_bottleneck_ffn(config, seq_len)` — isolate `BottleneckFFN` from `model/v1/bottleneck_ffn.py`
   - `benchmark_qk_norm(config, seq_len)` — isolate `QKNorm` from `model/v1/qk_norm.py`
   - `benchmark_casted_linear(config, seq_len)` — isolate `CastedLinear` from `model/v1/bottleneck_ffn.py`
   - `benchmark_pool_attention(config, seq_len)` — isolate `PoolAttention` from `model/lotus_model.py`
   - `benchmark_mor_router(config, seq_len)` — isolate `MoRRouter` from `model/mor_router.py`
   - `benchmark_loop_block(config, seq_len)` — isolate `LoopBlock` from `model/loop_block.py`
   - `benchmark_nope(config, seq_len)` — **new**: `NoPEAttention` (full causal mask, no rope call)
   - `benchmark_yarn_rope(config, seq_len, yarn_factor, yarn_temp)` — **new**: isolate YaRN frequency rescaling in `rope()` with temperature-scaled attention logits

2. **`tinylab/bench/suites/bench_layers.py`** — Update `run_benchmarks()`:
   - Add new components to the seq_len loop (same as SWA/LinAttn/MLP/Norm)
   - Write all new results to the same CSV output
   - Add `yarn_factor` and `yarn_temp` CLI args

3. **`tinylab/bench/suites/__init__.py`** — No change needed (auto-discovers from catalog)

4. **`m2r/catalog.py`** — Add new suite specs for YaRN and NoPE benchmarks:
   - `SuiteSpec("yarn_bench", "CLI YaRN:", "bench_yarn", "cli", "YaRN RoPE frequency rescaling + temperature scaling")`
   - `SuiteSpec("nope_bench", "CLI NoPE:", "bench_nope", "cli", "NoPEAttention full-context layer benchmark")`

5. **`tinylab/model/rope.py`** — Add YaRN support (see Task 1.2) — benchmark function measures the rescaling overhead

6. **`tinylab/model/swa.py`** — Add `NoPEAttention` class (see Task 1.3) — benchmark function measures full-attention-without-RoPE latency

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python tinylab/bench/suites/bench_layers.py --seq-len 64 128 256 512 1024 --output-dir m2r/bench
# Verify CSV contains rows for: banded_swa, vectorized_linear, bottleneck_ffn, qk_norm, casted_linear, pool_attention, mor_router, loop_block, nope_attention, yarn_rope
python -c "
import csv
with open('tinylab/bench/benchmarks.csv') as f:
    rows = list(csv.DictReader(f))
components = set(r['benchmark'] for r in rows)
required = {'sliding_window_attention', 'linear_attention', 'glu_mlp', 'rmsnorm',
            'banded_swa', 'vectorized_linear', 'bottleneck_ffn', 'qk_norm',
            'casted_linear', 'pool_attention', 'mor_router', 'loop_block'}
missing = required - components
assert not missing, f'Missing components: {missing}'
print(f'All {len(required)} components benchmarked. CSV has {len(rows)} rows.')
"
```

**Constraints:**
- New benchmark functions must follow the same pattern as existing ones (warmup → bench → return `BenchmarkResult`)
- All new components must support `seq_len` = 64, 128, 256, 512, 1024
- Benchmarks run on CPU (torch) — no GPU dependency
- CSV schema must remain backward-compatible (new columns go at end, existing rows get nulls)
- YaRN benchmark must compare baseline RoPE vs YaRN RoPE at the same seq_len to measure overhead

**Why this goes before retraining (Phase 1.4+):** We must have empirical latency numbers for YaRN and NoPE before retraining, so we can project throughput for the 8.4B pretrain phase. Without benchmark data, throughput projections are guesses.

---

### Task 1.1: Fix CompositionModel compiled_loss

**Objective:** Add `compiled_loss` and `enable_compile` to `CompositionModel` so it works with `--compile`.

**Background:** `CompositionModel` has `full_loss()` but is missing `compiled_loss()` and `enable_compile()`. The training loop (main.py:289) calls `model.compiled_loss()`, which fails for Composition with `AttributeError`. All other models (codi, simcot, coconut, v0, hybrid) have this method.

**File to modify:**
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/composition_model.py` — add `compiled_loss` method and `enable_compile` method after line 206 (before `stored_params`)

**Code changes:**

1. **Add `compiled_loss` method** (after `loss = full_loss` on line 206):
   ```python
   def compiled_loss(
       self,
       idx: torch.Tensor,
       tgt: torch.Tensor,
       mask: torch.Tensor,
       use_checkpointing: bool = False,
   ) -> torch.Tensor:
       """Compiled loss function for torch.compile.
       
       Wraps full_loss logic in a method that Dynamo can trace.
       Composition produces [B, d_model] -> [B, vocab] from last position.
       
       Args:
           idx: Token indices [1, T].
           tgt: Target indices [1, T] (only tgt[:, -1] is used).
           mask: Attention mask (passed to body).
           use_checkpointing: If True, enables gradient checkpointing.
       
       Returns:
           Scalar loss tensor with gradient computed through the compiled graph.
       """
       h = self.body(idx, mask, use_checkpointing=use_checkpointing)
       t = tgt[:, -1]  # [B]
       z = self.tied_logits(h).float()
       lp = F.log_softmax(z, -1).gather(1, t[:, None])[:, 0]
       return -lp.mean()
   ```

2. **Add `enable_compile` method** (after `compiled_loss`):
   ```python
   def enable_compile(self, mode: str = "reduce-overhead") -> None:
       """Compile the forward+loss path with torch.compile.
       
       Args:
           mode: torch.compile mode.
       """
       self._compiled_loss_fn = torch.compile(
           self.compiled_loss,
           mode=mode,
           dynamic=False,
       )
   ```

3. **Add import for F** at top of file (after `import torch.nn as nn`):
   ```python
   import torch.nn.functional as F
   ```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python -c "
from tinylab.model.composition_model import CompositionModel
from tinylab.config import ModelConfig
import torch

c = ModelConfig(n_layers=6, d_model=256, d_ff=1024)
model = CompositionModel(c)
assert hasattr(model, 'compiled_loss'), 'compiled_loss missing'
assert hasattr(model, 'enable_compile'), 'enable_compile missing'

# Test compiled_loss runs
x = torch.randint(0, 1000, (1, 64))
m = torch.ones(1, 64, 64)
loss = model.compiled_loss(x, x, m)
print(f'compiled_loss: {loss.item():.4f}')
print('CompositionModel compiled_loss fix verified')
"
```

**Constraints:**
- Must use same loss computation as `full_loss` (cross-entropy on last token).
- Must be backward compatible — no changes to `full_loss` behavior.

---

### Task 1.2: Add YaRN context extension support

**Objective:** Implement YaRN (Yet another RoPE extensioN) — the state-of-the-art RoPE extension method from ICLR 2024. YaRN supersedes basic NTK-Aware by combining NTK-by-parts interpolation with temperature scaling on attention logits.

**Research basis (Coling 2025 "Understanding RoPE Extensions"):**
- NTK-Aware extrapolates 4K→128K but needs empirical base selection
- YaRN extrapolates 4K→62K with better perplexity stability
- YaRN uses NTK-by-parts: `h(θ_j) = (1-γ(r))·θ_j/s + γ(r)·θ_j` where γ is a ramp function
- YaRN adds temperature `t` on attention logits before softmax to handle distribution shift
- YaRN preserves attention patterns within pretrained length (JS divergence ≈ 0)

**Files to modify:**
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/rope.py` — add YaRN frequency rescaling
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/swa.py` — thread `yarn_factor` and `yarn_temp` through to `rope()` calls
- `/Users/couchetard/openagent-workspace/private/tinylab/m2r/config.py` — add `yarn_factor` and `yarn_temp` fields
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/cli.py` — add `--yarn-factor` and `--yarn-temp` CLI args
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/config.py` — add YaRN CLI override handling
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/model_kwargs_struct.py` — add YaRN fields
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/train/models.py` — thread YaRN params to models
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/swa.py` — apply temperature scaling to attention logits

**Code changes:**

1. **`rope.py`**: Add YaRN frequency rescaling. YaRN (Peng et al. ICLR 2024) uses **NTK-by-parts interpolation** with a **ramp function** across RoPE dimensions:
   ```python
   # After computing inv_freq in rope():
   # If yarn_factor > 1, apply YaRN NTK-by-parts interpolation
   if yarn_factor is not None and yarn_factor > 1.0:
       s = yarn_factor  # context extension scale factor
       d = c.d_model
       # Classify each dimension by rotation count r(d) = L / lambda*d
       # Low dims (high frequency, small d): r(d) > beta => no interpolation
       # High dims (low frequency, large d): r(d) < alpha => full PI
       # Middle dims: linear ramp
       #
       # The ramp function gamma(r):
       #   gamma(r) = 0        if r > beta  (preserve high-freq positional info)
       #   gamma(r) = 1        if r < alpha  (full PI for low-freq)
       #   gamma(r) = (beta - r)/(beta - alpha)  for middle band
       #
       # Then: theta'_d = (1 - gamma(r)) * theta_d / s + gamma(r) * theta_d
       #
       # Standard defaults: alpha = 0.1, beta = 1.0
       alpha = 0.1
       beta = 1.0
       for i in range(len(inv_freq)):
           r = L_train / (beta_freq * (i + 1))  # rotation count for dimension i
           if r > beta:
               gamma = 0.0  # high freq: no interpolation
           elif r < alpha:
               gamma = 1.0  # low freq: full PI
           else:
               gamma = (beta - r) / (beta - alpha)  # linear ramp
           inv_freq[i] = inv_freq[i] * ((1 - gamma) / s + gamma)
   ```
   Note: This is the actual YaRN formula, NOT the uniform NTK formula
   `inv_freq / (factor ** (d / (d - 2)))`. The ramp function across dimensions
   is the key distinction — it preserves high-frequency positional info while
   extending low-frequency dimensions.

2. **`config.py`**: Add to `ModelConfig`:
   ```python
   yarn_factor: float | None = None  # YaRN context extension factor (>1.0)
   yarn_temp: float | None = None     # YaRN attention temperature scaling
   ```

3. **`swa.py`**: 
   - Thread `yarn_factor` to `rope()` calls (lines ~166, ~184-185)
   - Apply temperature scaling to attention logits before softmax.
     The temperature is derived from the extension scale factor s using
     the YaRN formula: sqrt(1/t) = 0.1 * ln(s) + 1, so
     t = 1 / (0.1 * ln(s) + 1)^2.
     For s=2 (2x extension): t = 1 / (0.1 * ln(2) + 1)^2 = 0.815
     For s=4 (4x extension): t = 1 / (0.1 * ln(4) + 1)^2 = 0.771
     For s=16 (16x extension): t = 1 / (0.1 * ln(16) + 1)^2 = 0.613
   ```python
   # After computing attention scores, before softmax:
   if getattr(c, 'yarn_temp', None) is not None and c.yarn_temp != 1.0:
       attn_weights = attn_weights / c.yarn_temp
   ```

4. **`train/cli.py`**: Add after `--window`:
   ```python
   p.add_argument("--yarn-factor", type=float, default=None,
       help="YaRN context extension factor (>1.0 for extension).")
   p.add_argument("--yarn-temp", type=float, default=None,
       help="YaRN attention temperature scaling for logit distribution.")
   ```

5. **`train/config.py`**: Add in `apply_cli_overrides()` after window handling:
   ```python
   if args.yarn_factor is not None:
       object.__setattr__(config.model, 'yarn_factor', args.yarn_factor)
   if args.yarn_temp is not None:
       object.__setattr__(config.model, 'yarn_temp', args.yarn_temp)
   ```

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python -c "
from tinylab.config import ModelConfig
c = ModelConfig(yarn_factor=2.0, yarn_temp=0.5)
print(f'yarn_factor: {c.yarn_factor}')
print(f'yarn_temp: {c.yarn_temp}')
print('YaRN config fields verified')
"
```

**Constraints:**
- `yarn_factor=None` or `1.0` = no scaling (backward compatible)
- `yarn_temp=None` or `1.0` = no temperature scaling (backward compatible)
- YaRN only affects rotation frequencies and attention logits. No architecture changes.

---

### Task 1.3: Add NoPE layer support (SWAN pattern)

**Objective:** Add NoPE (No Positional Encoding) full-attention layers following SWAN (EMNLP 2025). SWAN proved that interleaving NoPE layers with SWA-RoPE layers enables 16× context extrapolation from training length.

**Research basis (SWAN, EMNLP 2025):**
- Best pattern: 1 global NoPE layer + 3 SWA-RoPE layers, repeated (1:3 ratio)
- NoPE layers allow unrestricted attention across entire context
- SWA-RoPE layers provide local positional structure
- When interleaved, NoPE layers develop more robust positional representations than in isolation
- Logarithmic attention scaling `log_a(a + n)` needed for NoPE layers during inference (optional for now)
  - Scale factor `a` is empirically determined (e.g., `a ≈ 362`)
  - Without scaling: NIAH 0.171 at 8K. With scaling: NIAH 0.957 at 8K
- SWAN-8B converted from pretrained RoPE with only 2% continued pre-training (315B tokens)

**NoPE layer count formula:**
Following the 1:3 pattern, NoPE layers are placed at positions 0, 4, 8, ...
Count = ceil(n_layers / 4). For the models we train:
- 6 layers: ceil(6/4) = 2 NoPE layers (positions 0, 4)
- 12 layers: ceil(12/4) = 3 NoPE layers (positions 0, 4, 8)

**Files to modify:**
- `/Users/couchetard/openagent-workspace/private/tinylab/m2r/config.py` — add `nope_layers` and `nope_pattern` fields
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/swa.py` — add NoPE attention variant (full attention, no RoPE)
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/codi_model.py` — support NoPE layers in codi architecture
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/composition_model.py` — support NoPE layers in composition architecture
- `/Users/couchetard/openagent-workspace/private/tinylab/tinylab/model/simcot_model.py` — support NoPE layers in simcot architecture

**Code changes:**

1. **`config.py`**: Add:
   ```python
   nope_layers: int = 0           # Number of NoPE layers to add (0 = disabled)
   nope_pattern: str = "1:3"      # NoPE:SWA pattern (1:3 = SWAN default)
   nope_log_a: float = 362.0      # Log scaling factor for NoPE inference (a in log_a(a+n))
   ```

2. **`swa.py`**: Add `NoPEAttention` class — same as `SlidingWindowAttention` but:
   - Uses full causal mask (no window cap)
   - Does NOT call `rope()` (no positional encoding)
   - Still applies RMSNorm and MLP as in standard SWA block

3. **Model files**: Support `nope_layers` in block creation. Following SWAN pattern:
   - Layer 0: NoPE (full attention, no RoPE)
   - Layers 1-3: SWA-RoPE (window-bounded, with RoPE)
   - Repeat pattern

**Verification:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
python -c "
from tinylab.config import ModelConfig
c = ModelConfig(nope_layers=2, nope_pattern='1:3', nope_log_a=362.0)
print(f'nope_layers: {c.nope_layers}')
print(f'nope_pattern: {c.nope_pattern}')
print(f'nope_log_a: {c.nope_log_a}')
print('NoPE config fields verified')
"
```

**Constraints:**
- `nope_layers=0` = no NoPE layers (backward compatible, current behavior)
- NoPE layers are additive — they replace SWA layers in the interleaving pattern, not append
- The first layer is always NoPE (following SWAN's best configuration)
- NoPE layer count must be computed as `ceil(n_layers / 4)`, not hardcoded

---

### Task 1.4: Retrain codi with window=512 + YaRN + NoPE

**Objective:** Retrain codi architectures with improved settings.

**Models:** codi 1l, 3l, 6l, 12l

**New settings vs. original plan:**
- Window: 512 (was 256) — captures 25% of each position's context on 2048-seq
- YaRN factor: 2.0 (was NTK-Aware 2.0) — better extrapolation than NTK
- NoPE layers: ceil(n_layers / 4) — 6l=2 NoPE, 12l=3 NoPE (1:3 pattern)
- YaRN temp: derived from formula `t = 1/(0.1*ln(s)+1)^2` — for s=2, t=0.815
- Dataset: LittleCurriculum-Chat, 2 epochs
- Seq len: 4096

**Training command template (codi 1l, 3l):**
```bash
uv run python -m m2r.train.cli \
    --model codi \
    --n-layers N \
    --seq-len 4096 \
    --window 512 \
    --yarn-factor 2.0 \
    --yarn-temp 0.815 \
    --nope-layers 1 \
    --nope-pattern 1:3 \
    --nope-log-a 362.0 \
    --lr 0.003 \
    --warmup 2000 \
    --num-epochs 2 \
    --data-source huggingface \
    --dataset-name littlelearner/LittleCurriculum-Chat \
    --dataset-config math \
    --compile \
    --dtype bf16 \
    --tokens-per-step 16384 \
    --total-tokens 1400000000 \
    --wandb-project m2r-train-all-1m \
    --wandb-run-name codi-{N}l-w512-yarn2-nope{NPE}-2ep
```

**Training command template (codi 6l, 12l):**
```bash
uv run python -m m2r.train.cli \
    --model codi \
    --n-layers N \
    --seq-len 4096 \
    --window 512 \
    --yarn-factor 2.0 \
    --yarn-temp 0.815 \
    --nope-layers 2 \
    --nope-pattern 1:3 \
    --nope-log-a 362.0 \
    --lr 0.003 \
    --warmup 2000 \
    --num-epochs 2 \
    --data-source huggingface \
    --dataset-name littlelearner/LittleCurriculum-Chat \
    --dataset-config math \
    --compile \
    --dtype bf16 \
    --tokens-per-step 16384 \
    --total-tokens 1400000000 \
    --wandb-project m2r-train-all-1m \
    --wandb-run-name codi-{N}l-w512-yarn2-nope2-2ep
```

**Training command template (codi 12l):**
```bash
uv run python -m m2r.train.cli \
    --model codi \
    --n-layers 12 \
    --seq-len 4096 \
    --window 512 \
    --yarn-factor 2.0 \
    --yarn-temp 0.815 \
    --nope-layers 3 \
    --nope-pattern 1:3 \
    --nope-log-a 362.0 \
    --lr 0.003 \
    --warmup 2000 \
    --num-epochs 2 \
    --data-source huggingface \
    --dataset-name littlelearner/LittleCurriculum-Chat \
    --dataset-config math \
    --compile \
    --dtype bf16 \
    --tokens-per-step 16384 \
    --total-tokens 1400000000 \
    --wandb-project m2r-train-all-1m \
    --wandb-run-name codi-12l-w512-yarn2-nope3-2ep
```

**Expected throughput (projected from w256 baseline):**
| Model | Layers | w256 Train | Projected w512 Train | w256 Infer | Projected w512 Infer |
|-------|-------:|-----------:|---------------------:|-----------:|---------------------:|
| codi 1l | 1 | ~423,000 | ~320,000 | ~129 | ~65 |
| codi 3l | 3 | ~131,000 | ~97,000 | ~43 | ~22 |
| codi 6l | 6 | ~61,000 | ~45,000 | ~18 | ~8 |
| codi 12l | 12 | ~28,000 | ~20,000 | ~9 | ~4 |

**Verification:** Check wandb for throughput matching projections. Loss should be comparable or better than w64 runs.

---

### Task 1.5: Retrain composition with window=512 + YaRN + NoPE

**Objective:** Retrain composition architectures with improved settings.

**Models:** composition 6l, 12l

**Training command template (composition 6l):**
```bash
uv run python -m m2r.train.cli \
    --model composition \
    --n-layers 6 \
    --seq-len 4096 \
    --window 512 \
    --yarn-factor 2.0 \
    --yarn-temp 0.815 \
    --nope-layers 2 \
    --nope-pattern 1:3 \
    --nope-log-a 362.0 \
    --lr 0.003 \
    --warmup 2000 \
    --num-epochs 2 \
    --data-source huggingface \
    --dataset-name littlelearner/LittleCurriculum-Chat \
    --dataset-config math \
    --compile \
    --dtype bf16 \
    --tokens-per-step 16384 \
    --wandb-project m2r-train-all-1m \
    --wandb-run-name composition-6l-w512-yarn2-nope2-2ep
```

**Training command template (composition 12l):**
```bash
uv run python -m m2r.train.cli \
    --model composition \
    --n-layers 12 \
    --seq-len 4096 \
    --window 512 \
    --yarn-factor 2.0 \
    --yarn-temp 0.815 \
    --nope-layers 3 \
    --nope-pattern 1:3 \
    --nope-log-a 362.0 \
    --lr 0.003 \
    --warmup 2000 \
    --num-epochs 2 \
    --data-source huggingface \
    --dataset-name littlelearner/LittleCurriculum-Chat \
    --dataset-config math \
    --compile \
    --dtype bf16 \
    --tokens-per-step 16384 \
    --wandb-project m2r-train-all-1m \
    --wandb-run-name composition-12l-w512-yarn2-nope3-2ep
```

**Verification:** Composition should maintain stable loss (~1.82) across all depths.

---

### Task 1.6: Retrain simcot with window=512 + YaRN + NoPE

**Objective:** Retrain simcot architectures with improved settings.

**Models:** simcot 3l

**Training command template:**
```bash
uv run python -m m2r.train.cli \
    --model simcot \
    --n-layers 3 \
    --seq-len 4096 \
    --window 512 \
    --yarn-factor 2.0 \
    --yarn-temp 0.815 \
    --nope-layers 1 \
    --nope-pattern 1:3 \
    --nope-log-a 362.0 \
    --lr 0.003 \
    --warmup 2000 \
    --num-epochs 2 \
    --data-source huggingface \
    --dataset-name littlelearner/LittleCurriculum-Chat \
    --dataset-config math \
    --compile \
    --dtype bf16 \
    --loss cross_entropy \
    --tokens-per-step 16384 \
    --wandb-project m2r-train-all-1m \
    --wandb-run-name simcot-3l-w512-yarn2-nope1-2ep
```

**Verification:** Loss should be comparable to w64 runs (~2.5 for 3l).

---

### Task 1.7: Update wiki with retrain results

**Objective:** Document the window=512 + YaRN + NoPE retraining results.

**Files:**
- Create: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/summaries/nemotron-pipeline-top-models-results.md`
- Update: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/index.md`
- Update: `/Users/couchetard/openagent-workspace/private/tinylab/wiki/log.md`

**Content:**
1. Retrain results table (window=512 + YaRN + NoPE, 2 epochs)
2. Throughput comparison: w64 vs w256 vs w512+YaRN+NoPE
3. Loss comparison across all settings
4. Context extension analysis (8K context with 512-token receptive field + NoPE full access)
5. V2 note: V2 3l (pure linear attention) reference model deferred to future plan

**Baseline comparison table:**
|| Model | Layers | w64 Train | w256 Train | w512+YaRN+NoPE Train | Context Extension |
||-------|-------:|----------:|-----------:|---------------------:|-----------------:|
|| codi 1l | 1 | 638,735 | ~423,000 | TBD | 4K → 8K+ (YaRN 2×) |
|| codi 3l | 3 | 197,750 | ~131,000 | TBD | 4K → 8K+ (YaRN 2×) |
|| composition 6l | 6 | 202,010 | ~134,000 | TBD | 4K → 8K+ (YaRN 2×) |
|| composition 12l | 12 | 198,305 | ~131,000 | TBD | 4K → 8K+ (YaRN 2×) |
|| simcot 3l | 3 | 176,133 | ~117,000 | TBD | 4K → 8K+ (YaRN 2×) |

---

## Phase 2: Pretrain on 8.4B Nemotron Dataset

**Objective:** Run full pretrain (pretrain → SFT → post) pipeline using downloaded NVIDIA Nemotron datasets.

**Dataset inventory:**
| Dataset | Config | Size | Tokens |
|---------|--------|-----:|-------:|
| Pretrain — Formal-Logic | Nemotron-Pretraining-Formal-Logic | 0.53GB | ~0.9B |
| Pretrain — Economics | Nemotron-Pretraining-Economics | 0.39GB | ~0.9B |
| Pretrain — Multiple-Choice | Nemotron-Pretraining-Multiple-Choice | 8.04GB | ~5.9B |
| Pretrain — Unconditional-Algorithmic | Nemotron-Pretraining-Unconditional-Algorithmic | 0.71GB | ~0.7B |
| **Pretrain Total** | | **9.67GB** | **~8.4B** |
| SFT — Math | Nemotron-SFT-Math-v4 | 19.25GB | ~2.5B (est.) |
| SFT — Code | OpenCodeReasoning | 19.46GB | ~1.5B (est.) |

**Dataset paths:**
- Pretrain: `~/.cache/huggingface/datasets/nvidia___nemotron-pretraining-specialized-v1.1/`
- SFT Math: `~/.cache/huggingface/datasets/nvidia___nemotron-sft-math-v4/`
- OpenCodeReasoning: `~/.cache/huggingface/hub/datasets--nvidia--OpenCodeReasoning/`

### Task 2.1: Pretrain composition on 8.4B

**Objective:** Train composition model (fastest 6-layer model, 90k tok/s) on full 8.4B Nemotron dataset.

**Training order (same as AMX v0 recipe):**
1. Formal-Logic (0.9B tokens) — builds symbolic reasoning foundation
2. Economics (0.9B tokens) — builds analytical reasoning
3. Multiple-Choice (5.9B tokens) — builds broad knowledge base
4. Unconditional-Algorithmic (0.7B tokens) — builds algorithmic thinking

**Command template:**
```bash
cd /Users/couchetard/openagent-workspace/private/tinylab
make nemo-pretrain MODEL=composition TOTAL_TOKENS=900000000 DATASET_CONFIG=Nemotron-Pretraining-Formal-Logic
make nemo-pretrain MODEL=composition TOTAL_TOKENS=900000000 DATASET_CONFIG=Nemotron-Pretraining-Economics
make nemo-pretrain MODEL=composition TOTAL_TOKENS=5900000000 DATASET_CONFIG=Nemotron-Pretraining-Multiple-Choice
make nemo-pretrain MODEL=composition TOTAL_TOKENS=700000000 DATASET_CONFIG=Nemotron-Pretraining-Unconditional-Algorithmic
```

**Estimated time:**
- Formal-Logic: 0.9B / 90k ≈ 2.8 hours
- Economics: 0.9B / 90k ≈ 2.8 hours
- Multiple-Choice: 5.9B / 90k ≈ 18.3 hours
- Unconditional-Algorithmic: 0.7B / 90k ≈ 2.2 hours
- **Total: ~26 hours**

**Verification:** After each run, check validation loss trend and no mode collapse (top-1 < 90% for 100 steps).

### Task 2.2: Pretrain codi on 8.4B

**Objective:** Same pretrain pipeline on codi model (48k tok/s).

**Estimated time:** ~50 hours total (slower due to lower throughput).

### Task 2.3: Pretrain simcot on 8.4B

**Objective:** Same pretrain pipeline on simcot model (43k tok/s).

**Estimated time:** ~55 hours total.

---

## Phase 3: SFT (Supervised Fine-Tuning)

**Objective:** Fine-tune the best pretrain model using SFT datasets.

### Task 3.1: SFT best pretrain model

**Objective:** Run SFT on the best pretrain model from Phase 2.

**SFT datasets:**
1. Nemotron-SFT-Math-v4 — use `messages` column (user/assistant conversation format)
2. OpenCodeReasoning — use `input` + `output` columns (problem + CoT reasoning)

**Estimated SFT data:** ~4B tokens (2.5B math + 1.5B code)

**Command template:**
```bash
make nemo-sft MODEL=<best-model> TOTAL_TOKENS=2500000000 DATASET_CONFIG=Nemotron-SFT-Math-v4
make nemo-sft MODEL=<best-model> TOTAL_TOKENS=1500000000 DATASET_CONFIG=OpenCodeReasoning
```

**Estimated time:** ~70 hours total on composition model.

### Task 3.2: SFT verification

**Objective:** Verify SFT model quality.

**Tests:**
1. Multi-step reasoning (math problems from test set)
2. Code generation (code problems from test set)
3. No mode collapse (check for repetition in outputs)
4. DROP EM score comparison to AMX v0 baseline (target: >18.2% overall EM)

---

## Phase 4: Post (Reinforcement Learning Alignment)

**Objective:** Apply RL alignment to improve reasoning capabilities.

### Task 4.1: RL training setup

**Objective:** Set up RL training using Nemotron RL datasets.

**Available RL datasets (from HuggingFace hub):**
- `nvidia--Nemotron-RL-math-advanced_calculations`
- `nvidia--Nemotron-RL-math-OpenMathReasoning`
- `nvidia--Nemotron-RL-math-stack_overflow`

**Note:** RL training is the most compute-intensive phase. Estimate 100+ hours. May be deferred to a separate plan if compute is constrained.

### Task 4.2: RL training

**Objective:** Run RL training on best SFT model.

**Command template:**
```bash
make nemo-rl MODEL=<best-model> TOTAL_TOKENS=500000000
```

---

## Phase 5: Handoff + OSS Release

### Task 5.1: Handoff

Write `_handoff.md`. Mark **Status: COMPLETE**. Parent verifies then commits.

### Task 5.2: OSS Release

**Objective:** Prepare repo for OSS release.

**Checklist:**
- [ ] All training code is clean and documented
- [ ] README.md updated with model family description
- [ ] License file present (check NVIDIA dataset redistribution rights)
- [ ] Model cards for each trained model
- [ ] Training recipe/config files for reproducibility
- [ ] Requirements.txt or pyproject.toml for dependencies
- [ ] Push to GitHub: `git add -A && git commit -m "feat: nemotron top models — full context + pretrain/sft/post pipeline" && git push origin master`

**Verification:** GitHub repo is updated with all changes.

---

## Key Decisions & Trade-offs

1. **YaRN over NTK-Aware:** YaRN (Peng et al. ICLR 2024) is the state-of-the-art RoPE extension. It combines NTK-by-parts interpolation (ramp function across dimensions) with temperature scaling on attention logits, giving better extrapolation (4K→62K) and better perplexity stability than basic NTK-Aware. Coling 2025 confirms YaRN preserves attention patterns at pretrained length. YaRN frequency rescaling will be benchmarked in isolation (`bench_yarn`) before retraining so we have empirical overhead numbers.

2. **Window=512 over 256:** At w=256, the model sees only 12.5% of each position's context on 2048-seq. At w=512, it sees 25%. The cost is O(T·W) which is manageable at d_model=256.

3. **NoPE layers (SWAN pattern):** SWAN (EMNLP 2025) proved 1:3 NoPE:SWA pattern achieves 16× context extrapolation baseline, 32× with logarithmic scaling `log_a(a+n)`, and 64× on RULER benchmarks. This is the most principled approach to full-context access — NoPE layers allow unrestricted attention, SWA-RoPE layers provide local structure.

4. **Composition as primary model:** Composition trains fastest (90k tok/s) among 6-layer models. It also has DeepLoop recurrent state which provides partial global context even without NoPE layers.

5. **Sequential model training:** Run models one at a time to avoid L3 cache thrashing on AMX hardware.

6. **8.4B Nemotron dataset:** Full dataset, not subsampled. The data is already downloaded and verified.

7. **V2 model deferred:** V2 3l (pure linear attention) has infinite context by architecture but loss ~10 and low throughput. Optimization deferred to a future plan.

8. **Temperature formula:** We derive `yarn_temp` from the YaRN formula `t = 1/(0.1*ln(s)+1)^2` rather than hardcoding. For s=2 (our chosen extension), t=0.815. This is more principled than the hardcoded 0.7 that was in the original plan.

---

## Risks & Mitigations

| Risk | Mitigation |
|------|-----------|
| YaRN + NoPE interaction unknown | Start with YaRN-only (no NoPE) as ablation, then add NoPE |
| Composition compiled_loss may have deeper issues | Phase 0 review subagent will verify |
| 8.4B pretrain takes weeks | Run composition first (fastest); skip slower models if results are sufficient |
| Dataset redistribution rights | Check NVIDIA license before OSS release; may need to exclude some configs |
| OOM at w=512 + seq_len=4096 | Reduce batch size or use gradient checkpointing |
| RL training compute too expensive | Defer to separate plan; SFT-only may be sufficient for OSS release |
