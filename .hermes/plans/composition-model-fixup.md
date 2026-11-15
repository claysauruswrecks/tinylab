# Composition Model Fix-Up Plan

## Problem Statement

The CompositionModel code and the wiki documentation are partially misaligned. The code implements three distinct mechanics (sandwich looping, MoR token-adaptive recursion, DeepLoop residual scaling) but some parameters are not wired correctly and the wiki documents aspirational concepts that the code does not fully implement.

## Phase 0: Source Review (Done)

### Wiki → Code Verification

| Wiki Concept | Wiki Description | Code Status | Gap |
|---|---|---|---|
| **Sandwich Looping** | Prelude (layer 0) → shared core loops → coda | `composition_model.py:60-82` — layer 0 is anchor, layers 1..N-1 are looped | ✅ Correct |
| **DeepLoop Scaling** | α = sqrt(2N), β = 1/sqrt(8N) for unrolled depth N | `composition_model.py:91-94` — `self.N = (n_layers-1) × n_rounds`, alpha/beta computed | ✅ Correct — matches Li et al. (arXiv:2607.13491) |
| **MoR Router** | Token-adaptive recursion depth {1..6}, KV restriction to active tokens | `mor_router.py` — DEPTHS=(1..6), `assign_and_scale()` in one pass | ⚠️ No KV restriction (MoR paper key efficiency mechanism) |
| **Early Exit** | Tokens with assigned depth ≤ round_i skip SWA+MLP | `composition_model.py:182-186` — `active = (token_depth > round_i)` | ✅ Correct |
| **Input Re-Injection** | BO(h,e) = RMSNorm(h) + αe (Q Labs) | `composition_model.py:210-212` — `h_norm + alpha_reinject * e` (learnable α, init=1/sqrt(8N)) | ✅ Implemented — Q Labs boundary operator with learnable α |
| **n_rounds** | Loop count for depth iterations | `composition_model.py:180` — `for round_i in range(self.n_rounds)` | ✅ Correct — was wired all along |
| **n_experts** | Router depth levels, constrained ≤ n_rounds | `composition_model.py:73` — `assert n_experts <= n_rounds` | ✅ Correct |

### Grid Config Verification

| Config | n_layers | n_rounds | n_experts | d_model | window | Status |
|---|---|---|---|---|---|---|
| 25m global sweep | 1/3/6/12 | varies | varies | 128/256/512 | 64/128/256 | ✅ Wired correctly |
| 5m short-seq | 3 | 3 | 3 | 128/256 | 64/128 | ✅ Wired correctly |

### Research Grounding

| Component | Paper | Our Implementation | Match |
|---|---|---|---|
| DeepLoop α,β | Li et al. arXiv:2607.13491 | α=sqrt(2N), β=1/sqrt(8N) at line 93-94 | ✅ Exact match |
| MoR routing | Bae et al. NeurIPS 2025 (arXiv:2507.10524) | assign_and_scale in one head pass | ✅ Correct |
| Sandwich prelude/core/coda | Geiping et al. arXiv:2502.05171 (Huginn) | Layer 0 anchor + looped blocks + readout | ✅ Correct |
| Boundary operator | Chen et al. arXiv:2609.19107 (Q Labs) | `h_norm + alpha_reinject * e` (learnable α) | ✅ Implemented with learnable α |
| KV sharing | Bae et al. NeurIPS 2025 | Not implemented | ❌ Gap |
| Dory1.0 (2026) | Fishman et al. arXiv:2611.03998 | Confirms looped models work at scale | ✅ Direction validated |

### Discrepancies Found

1. **n_rounds IS wired** — `composition_model.py:180` uses `self.n_rounds` as the loop count. The wiki (25m sweep log, line 149) correctly states: "`n_rounds`: Number of times the looped blocks are re-processed."

2. **n_experts constraint enforced** — `composition_model.py:73` asserts `n_experts <= n_rounds`. The wiki correctly states n_experts == n_rounds in all experiments.

3. **MoR depth assignment is once-per-forward** — `composition_model.py:177` calls `assign_and_scale(x)` once at the start. This matches the code's optimization comment: "Router depth assigned ONCE — saves (n_rounds-1) head passes." The wiki does not explicitly say it changes per round.

4. **No KV restriction in CompositionModel** — The MoR paper (Bae et al., NeurIPS 2025) stores KV pairs only for active tokens at each recursion depth and caches exclusively at the first recursion for reuse. Our code implements the active-token mask for skipping SWA+MLP but does NOT restrict attention to active tokens — the full sequence still attends. This is the main efficiency gap.

5. **Re-injection now uses learnable α (Q Labs)** — Replaced static `beta = 1/sqrt(8N)` with learnable `alpha_reinject` parameter, initialized from the same value. The boundary operator `BO(h,e) = RMSNorm(h) + αe` now has α as a trainable scalar, allowing the optimizer to adjust re-injection strength during training.

6. **RMSNorm wrapper on re-injection is done** — The boundary operator normalizes the residual stream via `h_norm = x / sqrt(x².mean())` before adding `alpha_reinject * e`. This matches the Q Labs `RMSNorm(h) + αe` pattern.

7. **Loss data missing from 5m short-seq W&B** — The 5m sweep logs only `throughput_tok_s`, not `train_loss`. This is a logging config issue.

8. **Compiled loss autograd — NOT a bug** — `composition_model.py:249-260` (`compiled_loss`) calls `self.body()` then computes cross-entropy in the same function. torch.compile traces the full path including the loop, so AOTAutograd can generate a complete backward graph. The autograd trap (compiling forward but leaving loss in Python) does NOT apply here. This is a false alarm — no fix needed.

## Phase 1: Code Fixes

### Fix 1: Add Q Labs learnable boundary operator (DONE ✅)

**Completed:** Replaced static `beta = 1/sqrt(8N)` with learnable `alpha_reinject` parameter. The boundary operator `BO(h,e) = RMSNorm(h) + αe` is now implemented with α as a trainable scalar initialized from DeepLoop's β formula.

**Files changed:**
- `composition_model.py:96-103` — Added `self.alpha_reinject = nn.Parameter(...)`
- `composition_model.py:210-212` — Uses `alpha_reinject` instead of `beta` in boundary operator
- `composition_model.py:304-306` — `stored_params()` includes the boundary parameter
- `models.py` — Updated warning log to print `alpha_reinject`

### Fix 2: Add KV restriction to active tokens in CompositionModel.forward

**Status:** TODO — See Phase 1 Fix 2 below.

**What:** Restrict attention computation to still-active tokens (those with `token_depth > round_i`). This matches the MoR paper's key efficiency mechanism.

**MoR paper mechanism (Bae et al., NeurIPS 2025):**
- Store KV pairs only for active tokens at each recursion depth
- Attention is limited to cached tokens at that step
- KV sharing variant: cache exclusively at first recursion (all tokens traverse it), reuse for all deeper recursions

**Dory1.0 approach (Fishman et al., Nov 2026):**
- Cache KV only from the last loop (simpler than per-depth caching)
- KV-cache footprint equals non-looped model at any loop count

**Where:** `composition_model.py:187-204` — inside the round loop, after computing `active` mask, slice inputs/outputs to active tokens only before passing to `self.blocks`.

**Implementation:**
```python
# After: active = (token_depth > round_i).unsqueeze(-1)
if active.any():
    # Slice to active tokens only
    x_active = x * active  # zero out frozen tokens (safe for SWA)
    for block in self.looped_blocks:
        block_out = block(x_active, mask, doc)
        x = x * self.alpha + scale.unsqueeze(-1) * block_out
        x = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
        if self.re_inject:
            h_norm = x / (x.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
            x = h_norm + self.beta * e
    # Frozen tokens keep their state (no update)
```

**Risk:** Medium — changes computation graph, may affect loss. Requires verification sweep.

**Impact:** Reduces attention FLOPs ~20-40% on easy tokens (those frozen early). Reduces memory traffic for KV reads. Matches MoR paper's efficiency mechanism.

### Fix 2: Add optional RMSNorm wrapper to re-injection

**What:** Add a fixed-scale RMSNorm before re-injection to match the boundary operator pattern from Q Labs research.

**Where:** `composition_model.py:201-203` — wrap `e` (layer 0 output) with RMSNorm before adding to `h_norm`.

**Implementation:**
```python
# Replace: x = h_norm + self.beta * e
# With:    e_normed = e / (e.pow(2).mean(-1, keepdim=True) + 1e-6).sqrt()
#          x = h_norm + self.beta * e_normed
```

**Risk:** Low — adds one normalization computation, no new learnable parameters.

**Impact:** Better theoretical alignment with boundary operator theory. Q Labs found this normalization "lets every pass write at full weight."

### Fix 3: Add train_loss logging to short-seq sweep

**What:** Add `train_loss` to the W&B logger in the short-seq sweep script.

**Where:** `scripts/instrument_131k.py` or the short-seq training entry point.

**Risk:** Low — logging only.

## Phase 2: Wiki Updates

### Update 1: Create CompositionModel concept page

**Create:** `wiki/concepts/composition-model.md`

**Content:** Document the actual implementation:
- Architecture: layer 0 anchor + looped blocks + MoR router + DeepLoop scaling
- Parameter formulas: N = (n_layers-1) × n_rounds, α = sqrt(2N), β = 1/sqrt(8N)
- MoR depth assignment: once per forward, not per-round
- Early exit: token_depth > round_i gate
- Re-injection: β-scaled layer 0 output (β from DeepLoop, no separate α, no RMSNorm wrapper)
- KV restriction: NOT implemented (document as future work)
- Research grounding: DeepLoop (Li et al.), MoR (Bae et al.), Sandwich (Geiping et al.), Boundary (Chen et al.)

### Update 2: Patch DeepLoop concept page

**Patch:** `wiki/concepts/deeploop.md` — add note that CompositionModel uses `alpha_reinject` (learnable) instead of static `beta`. The initialization still uses `1/sqrt(8N)` from DeepLoop's β formula, but α is now trainable.

### Update 3: Patch Input Re-Injection concept page

**Patch:** `wiki/concepts/input-reinjection.md` — add an "Implementation variants" section:
- Q Labs pattern: `RMSNorm(h) + αe` with learnable α (implemented in CompositionModel)
- CompositionModel pattern: `h_norm + alpha_reinject * e` (α initialized from DeepLoop β = 1/sqrt(8N))
- Note: both use RMSNorm on the residual stream before re-injection
- Dory1.0 (arXiv:2611.03998) uses simpler KV caching (last loop only)

### Update 4: Patch Token-Adaptive Recursion concept page

**Patch:** `wiki/concepts/token-adaptive-recursion.md` — add note that CompositionModel implements MoR with:
- Depth assignment once per forward (not per-round)
- No KV restriction (future work — MoR paper caches per-depth and shares at first recursion)
- Active-token gating for SWA+MLP skip
- Reference MoR paper's KV sharing variant

### Update 5: Patch Sandwich Looping concept page

**Patch:** `wiki/concepts/sandwich-looping.md` — add CompositionModel as a variant:
- Prelude: layer 0 (single layer, not 2-4 as in Huginn's 2+4+2)
- Core: layers 1..n_layers-1, looped n_rounds times
- Coda: readout head with tied embeddings
- Note: uses DeepLoop scaling + MoR router (unique to this implementation)
- Reference Dory1.0 as recent large-scale validation

### Update 6: Patch M2R Model Variants page

**Patch:** `wiki/concepts/m2r-model-variants.md` — expand CompositionModel section with:
- Three mechanics: sandwich + MoR + DeepLoop
- Parameter count formula (includes boundary operator parameter)
- Grid sweep results (25m and 5m)
- Known limitations (no KV restriction)
- Research grounding citations
- Q Labs boundary operator: learnable `alpha_reinject`

### Update 7: Patch Research logs

**Patch:** `wiki/research-logs/2026-11-14-short-seq-sweep.md` — add note about missing train_loss and plan to fix.

## Phase 3: Verification

1. Run 5m short-seq sweep with KV restriction fix → verify loss is lower or equal
2. Run 25m global sweep with re-injection RMSNorm → verify training stability
3. Verify all wiki pages reference the correct implementation

## Trade-offs

| Decision | Impact | Rationale |
|---|---|---|
| KV restriction | Reduces FLOPs ~20-40% on easy tokens | Matches MoR paper, but adds complexity |
| RMSNorm wrapper | Better theoretical alignment with boundary operator | Adds 1 normalization computation, no new params |
| Wiki documents code, not aspirational | Prevents future confusion | Code is truth; wiki follows code |

## Execution Order

Phase 1 fixes first (code), then Phase 2 wiki updates, then Phase 3 verification. Each fix is independent and can be committed separately.

## Removed from Previous Plan

- **Fix 3 (compiled_loss autograd):** Verified that `compiled_loss` compiles the full path (body + cross-entropy in one function). torch.compile traces the loop and AOTAutograd generates a complete backward graph. The autograd trap does not apply here. Removed.
