# Phase 0 Review: Grid Bench Full Composition Extension

**Plan file**: `2026-09-28_0019-grid-bench-full-composition.md`

## Verdict: PROCEED — minor adjustments needed

All 10 model types, all 5 training methods, all 7 optimization features, and elicitation components verified as existing in the codebase. No missing components.

## PASS — Model Architecture (Suite 4)

| Model Type | Class | File | Status |
|------------|-------|------|--------|
| v0 | `Model` | `model/core.py:247` | PASS |
| v1 | `V1Model` | `model/v1/core.py:29` | PASS |
| sandwich | `SandwichModel` | `model/sandwich_model.py:68` | PASS |
| composition | `CompositionModel` | `model/composition_model.py:34` | PASS |
| rlt | `RLTModel` | `model/rlt_model.py:36` | PASS |
| coconut | `CoconutModel` | `model/coconut_model.py:29` | PASS |
| lotus | `LotusModel` | `model/lotus_model.py:83` | PASS |
| codi | `CodiModel` | `model/codi_model.py:32` | PASS |
| simcot | `SimCoTModel` | `model/simcot_model.py:34` | PASS |
| fprm | `FPRMModel` | `model/fprm_model.py:213` | PASS |

**Notes**:
- All classes inherit from `nn.Module`.
- Some have non-standard constructors: RLT needs `layer_types` matching `n_layers`; Coconut/SimCoT/Lotus/Codi have additional latent-CoT specific params.
- Build dispatch for `Model` and `V1Model` exists in `model/core.py`. Other models need direct construction.
- V1Model inherits from `Model` (line 29 `class V1Model(Model)`), so it supports `body()`/`tied_logits()`/`loss()` interface.
- V2Model and HybridModel also exist (core.py:619, core.py:875) — consider adding as optional extras.

## PASS — Training Methods (Suite 5)

| Method | Class | File | Status |
|--------|-------|------|--------|
| standard | (built-in train.py loop) | `train.py` | PASS |
| tpt | `TPTTrainer` | `data/reasoning.py:837` | PASS |
| quiet-star | `QuietStarTrainer` | `data/reasoning.py:976` | PASS |
| grpo | `GRPOTrainer` | `data/reasoning.py:544` | PASS |
| critic-free | `CriticFreeRLTrainer` | `data/reasoning.py:1133` | PASS |
| ScoreCenter | `ScoreCenter` | `data/reasoning.py:773` | PASS (supporting class for RL methods) |

**Notes**:
- All trainers are in `data/reasoning.py`. They likely have a shared interface but verify constructor signatures.
- `StarTrainer` (line 336) exists — check if this is the TPT trainer alias or a separate class.
- RL methods (GRPO, CriticFree) will need ScoreCenter for reward normalization.

## PASS — Optimization Features (Suite 6)

| Feature | Location | Status |
|---------|----------|--------|
| bf16 | `train.py` --dtype / --bf16 flag | PASS |
| gradient-checkpointing | V1Model, Lotus, SimCoT, FPRM all accept `use_checkpointing` param | PASS |
| d_ff_override | `config.py:49` `ModelConfig.d_ff_override` | PASS |
| rope_looping | `config.py:67` `ModelConfig.rope_window` (cyclic RoPE) | PASS |
| depth_sampling | `config.py:86-92` `depth_sampler_mu/sigma/lam` | PASS |
| seq_len_cap | `config.py:318` `DataConfig.seq_len_cap` | PASS |
| iterative-supervision | `sandwich_model.py:98` `iterative_supervision="final-only"` param | PASS |

**Notes**:
- All features are configurable via ModelConfig or constructor params.
- No separate "feature toggle" system exists; each feature is wired into the model or config directly.
- Iterative supervision is only supported by SandwichModel, not by v0/v1.

## PASS — Loss Functions (Suite 7)

| Loss | Location | Status |
|------|----------|--------|
| cross-entropy | `Model.loss()` (core.py) | PASS |
| adaptive-softmax | `AdaptiveSoftmaxHead` (model/adaptive_softmax.py:53), `AdaptiveSoftmaxModel` (line 292) | PASS |

**Notes**:
- AdaptiveSoftmaxHead is already imported and used in Model (core.py:27, core.py:525, core.py:827).
- Enable via `ModelConfig.adaptive_softmax=True` and `chunks` parameter.

## PASS — Elicitation Playbook (Suite 8)

| Component | Functions/Classes | File | Status |
|-----------|-------------------|------|--------|
| tracer | `generate_traces()`, `Trace`, `_coherence_score()`, `compute_trace_score()` | `elicitation/tracer.py` | PASS |
| filter | `filter_traces()`, `score_traces()`, `get_quality_summary()` | `elicitation/filter.py` | PASS |
| retrain | `retrain_model()`, `retrain_from_jsonl()` | `elicitation/retrain.py` | PASS |

**Notes**:
- Elicitation components are functions, not a single orchestrator class.
- Will need to write a wrapper that chains: generate → score → filter → retrain.
- `scripts/elicitation_playbook.py` exists — read this for the established workflow pattern.

## Adjustments Needed

### 1. Dry-run time estimate needs revision

The plan assumes 120 seconds for all 5 suites combined. This is unrealistic for 10 model types.

**Recommendation**: 
- Suite 4 (model arch): Use only 4 representative models for dry-run (v0, v1, sandwich, composition) + optional skip for complex ones (RLT, Coconut, Lotus, Codi, SimCoT, FPRM). Or use very small configs (d_model=16, n_layers=1, seq_len=32).
- Suite 5 (training methods): 2 steps per method max for dry-run.
- Suite 6 (optimizations): 1 step per feature for dry-run.
- Suite 7 (loss functions): 2 steps per loss.
- Suite 8 (elicitation): Skip full loop for dry-run; just call `generate_traces()` on 2 inputs.

### 2. Model build strategy

Not all models go through `build_model()`. Only `Model` and `V1Model` do. Others need direct construction:

```python
model_builders = {
    "v0": lambda cfg: Model(cfg),
    "v1": lambda cfg: V1Model(cfg),
    "sandwich": lambda cfg: SandwichModel(cfg),
    "composition": lambda cfg: CompositionModel(cfg),
    "rlt": lambda cfg: RLTModel(cfg),
    "coconut": lambda cfg: CoconutModel(cfg),
    "lotus": lambda cfg: LotusModel(cfg),
    "codi": lambda cfg: CodiModel(cfg),
    "simcot": lambda cfg: SimCoTModel(cfg),
    "fprm": lambda cfg: FPRMModel(cfg),
}
```

Each needs appropriate constructor params (layer_types, latent_steps, etc.).

### 3. Training loop interface

Not all models have the same interface:
- Most have: `model.body(idx, mask)`, `model.tied_logits(body_out)`, `model.loss(logits, targets)`
- RLT: needs `mask` parameter explicitly
- Others: verify by reading each model's constructor signature

**Recommendation**: Use a unified training wrapper that tries `body()`/`tied_logits()`/`loss()` first, falls back to introspection or try/except for non-standard models.

### 4. Training methods need ScoreCenter

GRPO and CriticFree both depend on `ScoreCenter`. The Suite 5 implementation must instantiate ScoreCenter before running RL trainers.

### 5. Consider adding V2Model and HybridModel

These exist in `model/core.py` (lines 619, 875). They could be added as bonus entries in Suite 4 without adding complexity (same ModelConfig interface).

## Revised Dry-Run Plan

To hit 120 seconds, use these minimal configs:
- d_model=16, n_layers=1, seq_len=32, vocab_size=64
- Total tokens: 32 (1 batch of 32 tokens = 1 step)
- 2 steps per suite member max

This gives: 10 models × 2 steps + 5 methods × 2 steps + 7 features × 1 step + 2 losses × 2 steps + elicitation (2 traces) ≈ 42 mini-runs, each ~0.5s on CPU = ~20s total + overhead = ~30-40s comfortably under 120s.

## Risk Assessment

- **LOW**: All components verified present
- **LOW**: All models have nn.Module base class
- **MEDIUM**: Non-standard forward interfaces may require per-model handling code
- **MEDIUM**: Elicitation playbook chaining is new code not yet tested as a single flow

## Proceed to Phase 1

All green. Proceed to implementation with the adjustments above.
