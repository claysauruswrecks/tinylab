# Plan Review: Composition Model Refactor + 32k/64k Sweep

## How the plan matches the wiki research

### ✅ On-trail decisions

**1. Short physical stack (n_layers=3 default)**
- Wiki says: "Keep a short physical stack (K=2–6 layers)" — curse-of-depth.md
- Wiki says: "Sweet spot is a short stack of layers that are still useful" — curse-of-depth.md
- Our default of 3 is within the recommended range. l6 in the grid provides the upper bound.

**2. Decoupling n_layers from n_rounds**
- Wiki says: "Looped model applies a smaller stack (K) times for (R) rounds" — recurrent-depth.md
- Our refactor correctly separates K (physical layers) from R (rounds). This is the fundamental design of looped transformers.

**3. n_experts = n_rounds constraint**
- This is a new, practical constraint we derived from the gating logic. It ensures all expert depths are meaningful. This is consistent with MoR's purpose: token-adaptive compute allocation across a controlled set of depths.

**4. depth_scale=0.1 default**
- The wiki DeepLoop page says exponent should be 1/2 for shared weights, which is what `depth_scale` implements (alpha = sqrt(2N) scaling).
- Our 0.1 default is conservative and worked in the 16k sweep. This is fine for initial training. The grid tests ds=1.0 as an alternative.

**5. d128 as sweet spot**
- 16k sweep confirmed d128 is the throughput sweet spot. Wiki notes width-matched vanilla wins on loss when token budgets are unequal, but our goal is throughput (100k+ train, 25+ infer), so d128 is correct.

### ⚠️ Off-trail / risk areas

**1. Missing iterative supervision**
- **Wiki says:** "If loss is applied only after the final loop, the model learns to halt at the trained R and depth extrapolation dies." — iterative-supervision.md
- **Wiki says:** "Supervise intermediate states — apply loss at every loop step against the target that should exist at that depth"
- **Our plan:** Uses final-only loss (composition_model.py:218: `cross_entropy(logits, t)`). Loss is applied only after the last round.
- **Assessment:** **Critical gap.** Without iterative supervision, the model will not extrapolate beyond its trained `n_rounds`. If we train at r3 and test at r6, loss will likely degrade sharply. This is the single highest-risk item in the plan.
- **Mitigation:** We could add iterative supervision as a Phase 1.5 step, but it requires modifying the loss function to apply at every round. This is a non-trivial change that affects the loss computation path. For now, we accept this as a known limitation and flag it in the wiki. The grid will measure degradation from r1→r3→r6 extrapolation.

**2. Missing randomized training depth**
- **Wiki says:** "Sample (r) from a heavy-tailed distribution so the model learns variable unroll lengths" — sandwich-looping.md
- **Wiki says:** "Randomize (R) in training — sample loop counts from a distribution" — iterative-supervision.md
- **Our plan:** Uses fixed `n_rounds` per experiment. No randomization.
- **Assessment:** **Moderate gap.** Fixed-R training means the model is optimized for exactly that depth. At inference, it may not extrapolate. However, our grid tests multiple fixed-R values (1, 3, 6), so we're doing a grid search over R rather than randomization within a single model. This is a valid alternative: instead of one model that handles variable R, we train separate models at each R. This is simpler and gives cleaner grid results.
- **Verdict:** Acceptable for the grid sweep. The trade-off is cleaner data but less robust single models.

**3. Missing input re-injection**
- **Wiki says:** "Re-injection of (e) is not cosmetic. Without it, the shared transition becomes an unconditioned dynamical system." — input-reinjection.md
- **Wiki says:** "Boundary operator: BO(h,e) = RMSNorm(h) + αe"
- **Our plan:** Does NOT implement input re-injection. CompositionModel does not re-inject the original embedding at each round.
- **Assessment:** **Moderate gap.** CompositionModel's gating logic (freeze tokens when depth ≤ round) provides a different kind of anchoring — frozen tokens preserve their state. But this is NOT the same as re-injecting the original embedding. The wiki says re-injection is "not cosmetic" and essential.
- **Verdict:** CompositionModel is a different architecture from SandwichModel. SandwichModel has the prelude/core/coda with re-injection. CompositionModel has MoR gating. These are two different approaches to looped computation. We should NOT conflate them. But we should note that CompositionModel lacks the re-injection safety net, which may affect stability at deep configs (r6).

**4. Missing truncated BPTT through depth**
- **Wiki says:** "Truncated BPTT through depth — backpropagate through the looped steps" — looped-transformer.md
- **Our plan:** Uses standard `loss.backward()`. PyTorch computes gradients through the full computation graph, which includes all rounds. This IS full BPTT through depth, not truncated.
- **Assessment:** ✅ On-trail. We do have BPTT through depth. The wiki says "truncated BPTT" but our implementation does full BPTT, which is more conservative and should work fine.

**5. Missing entropy-regularized depth allocation**
- **Wiki says:** "Ouro uses entropy-regularized objective for learned depth allocation" — sandwich-looping.md
- **Our plan:** No entropy regularization.
- **Assessment:** Low priority for this sweep. This is an advanced training technique. The grid is about architecture parameters, not training objectives.

### 🟡 Blazing our own trail?

**CompositionModel's MoR + DeepLoop is novel for this codebase.**
- SandwichModel implements the standard prelude/core/coda pattern with LoopBlock.
- CompositionModel is a flat stack with MoR routing and DeepLoop scaling.
- The wiki lists CompositionModel as "New architecture combining SWA + linear attention patterns" with "best speed/generalization balance in 250M grid."
- Our refactor is extending this novel architecture, not following a published recipe.

**Where we're blazing:**
1. **MoR depth expansion to 1-6:** Published MoR uses {1,2,4,8} or similar powers of 2. Expanding to 1-6 is a fine-grained variant.
2. **n_experts = n_rounds constraint:** This is a practical guardrail we derived, not from any paper.
3. **Grid at 32k/64k with early stopping:** The throughput targets (100k train, 25 infer) are operational constraints, not research goals.

**Where we're on trail:**
1. Short physical stack (K=3) — curse-of-depth recommends 2-6
2. Looping (R=3) — Nanbeige ships R=2, Huginn ships R~32
3. DeepLoop scaling — deeploop.md says this is the default for R≥4
4. d128 width — 16k sweep confirms this empirically

### 📋 Summary assessment

| Aspect | Status | Notes |
|--------|--------|-------|
| Physical stack depth | ✅ On-trail | K=3 within recommended 2-6 range |
| Looping mechanism | ✅ On-trail | Standard depth-looping pattern |
| MoR gating | ✅ On-trail | Published in Bae et al. arXiv:2507.10524 |
| DeepLoop scaling | ✅ On-trail | Correct for shared weights (1/2 exponent) |
| Iterative supervision | ⚠️ Missing | Final-only loss — depth extrapolation risk |
| Randomized training R | ⚠️ Missing | Fixed-R per experiment — acceptable for grid |
| Input re-injection | ⚠️ Missing | Different from SandwichModel — acceptable for MoR variant |
| Expert depth expansion | 🟡 Blazing | 1-6 instead of powers of 2 |
| n_experts = n_rounds | 🟡 Blazing | Practical guardrail, not from papers |
| Throughput targets | 🟡 Blazing | Operational constraints, not research |

**Overall verdict: Mostly on-trail with acceptable deviations.** The three gaps (iterative supervision, randomized R, input re-injection) are all known trade-offs. The plan does not implement the full sandwich pattern — it extends CompositionModel, which is a different architecture from SandwichModel. This is fine as long as we document the differences.

**Recommended action:** Proceed with the plan as written, but add a wiki note flagging the iterative supervision gap and the re-injection difference from SandwichModel. This is the highest-leverage improvement we could make, and it would require modifying the loss function — a separate task from this refactor.
