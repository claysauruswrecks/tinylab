# 20-Phase Plan: Gridable Benchmark Suite for Looping & Recurrent Components

**Date:** 2026-09-25 (revised from 10-phase, expanded to 15, then +5 to 20)
**Goal:** Systematically implement, train, and benchmark looped/recurrent Transformer components on CPU (4760+ tok/s target, -0.181 raw / -0.019 norm loss-drop over 30 steps baseline).
**Constraint:** CPU-only, L3 contention protocol (serial benchmarks), uv toolchain, bf16, --wandb-offline.
**Architecture:** All-SWA proved superior to V0's mixed Lin/SWA. Looping must be built on the all-SWA foundation.

---

## Baseline Reference (V0, 30 steps, synthetic data)

| Variant | L | d_m | dff | W | Params | Δ Norm | Δ Loss | Throughput |
|---------|---|-----|-----|---|--------|--------|--------|------------|
| V0 (mix) | 6 | 256 | 640 | 256 | 7.5M | -0.0190 | -0.1810 | 4751 tok/s |
| allswa-2l-w64 | 2 | 192 | 640 | 64 | 4.0M | -0.0180 | -0.1830 | 8876 tok/s |

**Key insight:** allswa-2l-w64 is the throughput/convergence sweet spot. Looping must beat this or match it with more unrolled depth.

---

## Complete Component Inventory (All Wiki-Referenced Components)

### Depth-Looping (Phase 1-6)
| Component | Wiki Page | Phase |
|-----------|-----------|-------|
| V0 (mixed SWA+Lin) | `m2r-architecture.md` | — |
| allswa (sweep) | `m2r-architecture.md` | — |
| Huginn (2+4+2 sandwich) | `huginn.md` | Phase 2 |
| Ouro | `ouro.md` | Phase 5 |
| Nanbeige 4.2 | `nanbeige.md` | Phase 10 |
| DeepLoop scaling | `deeploop.md` | Phase 8 |
| Input Re-Inject | `input-reinjection.md` | Phase 1 |
| Iterative Supervision | `iterative-supervision.md` | Phase 3 |
| MoR (Mixture-of-Recursions) | `token-adaptive-recursion.md` | Phase 6 |
| Boundary Operator | `input-reinjection.md` | Phase 8 |
| Anchor Invariance | `input-reinjection.md` | Phase 8 |
| RoPE Looping | `l3-cache-optimization.md` | Phase 11 |
| Block-Routed MoE | `block-routed-moe.md` | Phase 14 |
| Vocab Surgery | `vocab-surgery.md` | Phase 15 |
| Block-Routed CoSMoE | `cosmos-moe.md` | Phase 14 |
| Combined axes (sandwich+MoR+DeepLoop) | `recurrent-depth.md` | Phase 16 |

### Fixed-Point Halting (Phase 9)
| Component | Wiki Page | Phase |
|-----------|-----------|-------|
| FPRM adaptive halting | `fprm.md` + `fixed-point-looped-transformer.md` | Phase 9 |
| n_backwards_L budget | `fprm.md` | Phase 9 |
| det/gamma/expon sampling | `fprm.md` | Phase 9 |

### Latent-Time Looping (Phase 11)
| Component | Wiki Page | Phase |
|-----------|-----------|-------|
| Coconut (latent-CoT) | `coconut-latent-cot.md` | Phase 11 |
| LOTUS/CODI/SIM-CoT | `coconut-latent-cot.md` | Phase 11 |

### Time-Looping (Phase 12)
| Component | Wiki Page | Phase |
|-----------|-----------|-------|
| RLT (Recurrent Looped Transformer) | `recurrent-looped-transformer.md` | Phase 12 |

### Training Methods (Phase 13)
| Component | Wiki Page | Phase |
|-----------|-----------|-------|
| Think-Prune-Train (TPT) | `think-prune-train.md` | Phase 13 |
| Quiet-STaR | `quiet-star.md` | Phase 13 |
| GRPO | `grpo-training.md` | Phase 13 |
| Critic-free Single-Rollout RL | `critic-free-single-rollout-rl.md` | Phase 13 |
| Score centering / TIM | `score-centering.md` | Phase 17 |
| Elicitation playbook | `elicitation-playbook.md` | Phase 18 |
| Special tokens | `special-token-design.md` | Phase 18 |
| Tokenizer-free / BPE vulns | `tokenizer-free-models.md` | Phase 19 |
| Host 250k certification | `m2r-architecture.md` | Phase 20 |

---

## Phase 1: LoopBlock — The Fundamental Looping Unit

**Objective:** Implement a single reusable `LoopBlock` that wraps an existing block type (SWA) and applies it R times with input re-injection.

**What to build:**
- `tinylab/model/loop_block.py` — `LoopBlock` class
- Constructor: `LoopBlock(inner_block, R, re_inject=True, deeploop_scale=True)`
  - `inner_block`: a single SWA block (or any Block subclass)
  - `R`: loop rounds (integer, randomized at training time)
  - `re_inject`: boolean — re-inject original embedding at each loop step (mandatory, per wiki)
  - `deeploop_scale`: boolean — apply DeepLoop residual scaling (α=(2N)^(1/2), β=(8N)^(-1/2)) for shared weights per wiki `deeploop.md`
- Forward: `forward(x, mask, doc=None, aux=None) -> tensor`
  - Preserve Block interface: (x, mask, doc, aux) -> tensor
  - Cache original embedding e = prelude(x) at step 0
  - Each loop step: `s_i = LayerNorm(e, s_{i-1})` with boundary operator (RMSNorm(h) + α*e)
  - Return s_R (final state after R loops)
- If `re_inject=False`: `s_i = Block(s_{i-1})` (no re-injection — for ablation)
- If `deeploop_scale=True`: apply DeepLoop α, β scaling to residual connections
- State tracking: collect per-loop hidden states in `aux` list for iterative supervision (Phase 3)

**Why first:** This is the atomic building block. Everything else composes on top of it. It must match V0's Block interface exactly (V2 Interface Constraint).

**Deliverable:** Unit tests passing, `python -m pytest tests/test_loop_block.py` green.

---

## Phase 2: SandwichModel — Prelude/Core/Coda Architecture

**Objective:** Implement the sandwich pattern: prelude layers → looped core → coda layers.

**What to build:**
- `tinylab/model/sandwich_model.py` — `SandwichModel` class
- Architecture: `[prelude layers]` → `[core: R repeated LoopBlocks]` → `[coda layers]`
- Constructor: `SandwichModel(c, prelude_layers=2, core_blocks=4, R=4, coda_layers=2)`
  - Prelude: 2 unique SWA blocks (embed tokens to latent space)
  - Core: 4 shared SWA blocks wrapped in LoopBlock with shared weights
  - Coda: 2 unique SWA blocks (read final state, produce logits)
- The prelude embeds x → e; coda reads s_R → logits
- The shared core: `s_i = core_block(e, s_{i-1})` for i=1..R
- Re-inject e at every loop step
- Save config to `config.py` as a new model type: `v0-looped-sandwich`
- Add CLI routing in `train.py` → `build_model()` for `v0-looped-sandwich`

**Why second:** This is the production architecture (Geiping et al. Huginn, Nanbeige, Ouro all use this pattern). It's the first thing worth benchmarking.

**Deliverable:** Can train a 2+4+2 sandwich model on synthetic data. First loss numbers logged.

**Grid parameters:**
- `R ∈ {2, 4, 8, 16, 32}` — loop count (heavy-tailed log-normal-Poisson sampling at train time, per wiki)
- `core_blocks ∈ {2, 4, 6}` — number of shared blocks
- `prelude ∈ {1, 2}`, `coda ∈ {1, 2}` — prelude/coda depth

---

## Phase 3: Iterative Supervision — Loss at Every Loop Step

**Objective:** Implement iterative-target supervision so depth extrapolates beyond training R.

**What to build:**
- Extend `LoopBlock.forward()` to return per-loop hidden states: `(output, [s_0, s_1, ..., s_R])`
- Extend `SandwichModel` to compute loss at each loop step, not just final output
- Loss function: weighted combination of per-loop losses, with weight decreasing with loop depth
  - Weight scheme: `w_i = 1.0 / (i + 1)` or exponential decay `w_i = γ^i`
- CLI flag: `--iterative-supervision` to enable/disable
- Ablation: run with and without to measure impact on depth extrapolation

**Why here:** The wiki is clear: "If loss is applied only after the final loop, the model learns to halt at the trained R and depth extrapolation dies." This is the single highest-leverage training detail for looping.

**Deliverable:** Training run with iterative supervision shows:
1. Loss drop at each loop step (not just final)
2. Better extrapolation when inference R > training R

**Grid parameters:**
- `supervision ∈ {final-only, iterative-equal, iterative-decay}`
- `γ ∈ {0.8, 0.9, 0.95}` — decay factor for iterative supervision weights

---

## Phase 4: Randomized Training Depth — Variable R Sampling

**Objective:** Sample R from a distribution at training time so the model handles variable unroll lengths.

**What to build:**
- Training depth sampler: sample R from log-normal(μ, σ) + Poisson(λ) distribution
- μ, σ, λ as CLI parameters: `--depth-mu`, `--depth-sigma`, `--depth-lambda`
- Default: μ=3.0, σ=0.5, λ=5 (mean R≈20, heavy tail to 64+)
- At inference: freeze R to a fixed value or use adaptive early-exit
- Early-exit: implement second-order step-size criterion (per wiki: Pappone et al. arXiv:2509.23314)
  - Compute step-size Δ_i = ||s_i - s_{i-1}|| / ||s_{i-1}||
  - Exit when Δ_i < threshold (default 1e-4) for consecutive steps
  - CLI flag: `--early-exit` + `--exit-threshold`

**Why here:** Huginn and Ouro both use randomized depth at train time with fixed R at inference. This bridges Phase 3 (supervision) with Phase 5 (inference scaling).

**Deliverable:** Model trains with variable R, tests with fixed R. Compare:
- Model trained with R=4 vs R=[2,8]: which extrapolates better?

**Grid parameters:**
- `depth_sampler ∈ {fixed-R, log-normal+poisson, uniform}`
- `train_R ∈ {2, 4, 8, 16, mean=32}`
- `inference_R ∈ {2, 4, 8, 16, 32, 64}`
- `early_exit ∈ {disabled, second-order}`

---

## Phase 5: Benchmark Looping vs Stacked — The Fundamental Comparison

**Objective:** Systematically compare looped depth vs stacked depth at matched parameter budgets.

**What to build:**
- Benchmark harness script: `bench/looping_benchmark.py` or extend `bench/experiments.yaml`
- Compare models at same stored parameter count:
  - **A:** Stacked 6-layer all-SWA (V0 baseline, 7.5M params)
  - **B:** Looped 2+4+2 sandwich with R=12 (≈24 effective depth, 4.0M params + shared weight savings)
  - **C:** Looped 2+2+2 sandwich with R=24 (≈48 effective depth, 2.7M params)
- Metrics per run: Δ_norm (30 steps), Δ_loss (30 steps), throughput (tok/s), params, wall time
- Serial execution (L3 contention protocol) — one benchmark at a time

**Why here:** This answers the fundamental question: "Is looping worth it at our scale?" It produces the first direct comparison table.

**Deliverable:** Benchmark table comparing stacking vs looping at matched parameter budgets. Verdict on whether looping should be the default strategy.

**Grid parameters (full cross-product):**
- `depth_mode ∈ {stacked, looped}`
- `n_layers ∈ {1, 2, 3, 6}` — unique physical layers
- `R ∈ {2, 4, 8, 16, 32}` — loop rounds (1 for stacked)
- `effective_depth = n_layers × R` — track this for analysis
- `d_model ∈ {128, 192, 256}`
- `dff ∈ {512, 640, 1024}`

**Harness status (2026-09-25):** CLI + YAML + param table landed (`692ad38`). 30-step Δ_loss is a host run, not a blocker for Phase 5.5.

---

## Phase 5.5: Codebase DRY Refactor (insert before MoR)

**Do this phase before Phase 6.** Plan: `.hermes/plans/2026-09-25_191620-codebase-dry-refactor.md`

**Objective:** Remove duplicated launchers, all-SWA `build_model` clones, and YAML boilerplate so Phase 6 does not copy them again.

**What to build:**
- Characterization tests for every `--model` name
- YAML `*bench` anchor (15 experiments, same names)
- `LAYER_VARIANTS` table in `train.py` (14 clones → 1 helper)
- One launcher: `python -m m2r.bench.launch`. Top-level `bench/launch.py` becomes a shim
- Rename `phase4_kwargs` → `model_kwargs`

**Out of scope:** LoopBlock math, `sampled_loss` merge, 30-step training, MoR.

**Deliverable:** Full `pytest m2r/tests/` green. No new CLI names. No third launcher.

---

## Phase 6: MoR — Mixture-of-Recursions

**Status:** COMPLETE (child plan)

**Child plan:** `.hermes/plans/2026-09-25_194807-phase6-mor.md`

**Result:** Router + token mask-out + CLI/YAML/tests built and committed (commits 604dea7–9efa684). 197 tests pass. 16 YAML experiments. Clean refactor review. **KV restriction is out of scope** (`Block` attends full `T`). No training.

**Objective:** Implement per-token recursion depth routing (Bae et al. arXiv:2507.10524).

**What to build:**
- Extend `LoopBlock` with a lightweight router: `MoR_Router(d_model, depth_levels=4)`
- Router assigns each token a depth level: depth ∈ {1, 2, 4, 8}
- Implementation: small linear head (d_model → depth_levels) + softmax
- Routing logic: at each loop step, mask out deeper steps for tokens assigned to shallow depth
- KV restriction: only compute attention for active tokens at deeper recursion levels
- CLI flag: `--moe-routing` + `--moe-routes` (number of depth levels)
- Ablation: compare MoR routing vs uniform R across all tokens

**Why here:** The wiki identifies MoR as "the best documented way to spend fewer FLOPs per token inside a shared stack." It sits on a better perplexity–throughput Pareto frontier than vanilla at matched training FLOPs.

**Deliverable:** MoR-enabled model. Compare throughput and loss-drop against fixed-R at same parameter count.

**Grid parameters:**
- `routing ∈ {uniform, MoR-router, MoR-router+KV-restriction}`
- `depth_levels ∈ {2, 3, 4}`
- `router_capacity ∈ {0.1, 0.2, 0.5}` — fraction of tokens at max depth (sparsity)

---

## Phase 7: Latent Token Looping (Coconut-style)

**Objective:** Implement Coconut-style latent-token looping where the last hidden state is fed back as the next input embedding.

**What to build:**
- New model class: `CoconutModel` in `tinylab/model/coconut_model.py`
- Architecture: standard Transformer body, but generate latent tokens autoregressively
- Each latent token is a continuous thought (not forced through vocabulary bottleneck)
- Loop over latent tokens: `[hidden_t] → [latent_1] → [latent_2] → ... → [coda → logits]`
- Number of latent tokens as hyperparameter: `L_latent ∈ {2, 4, 8}`
- This is a different axis than depth-looping (time-looping vs depth-looping per wiki)

**Why here:** The wiki distinguishes three axes: depth-looping (Phase 1-6), latent-token looping (Coconut), and time-looping (RLT). We should benchmark all three.

**Deliverable:** Coconut-style model that matches V0 loss-drop on synthetic data.

**Grid parameters:**
- `latent_tokens ∈ {2, 4, 8}`
- `token_length ∈ {1, 4, 16}` — sequence length per latent token

---

## Phase 8: Boundary Operator & DeepLoop — Training Stability Sweeps

**Status:** COMPLETE (child plan)

**Child plan:** `.hermes/plans/2026-09-25_194807-phase8-deeploop.md`

**Result:** DeepLoop residual scaling corrected for shared-weight looped models. Alpha/beta moved from `nn.Parameter` → `register_buffer` (fixed, not trainable). Scaling formula fixed to `s = α·s + (1-α)·prev_s`. Dead imports removed. 8 tests pass. Clean refactor review. **No training — stability sweep deferred to Phase 10 grid.**

---

## Phase 8: Boundary Operator & DeepLoop — Training Stability Sweeps

**Objective:** Sweep residual scaling and boundary operator configurations for training stability.

**What to build:**
- In `LoopBlock`, make residual scaling configurable:
  - `scaling ∈ {vanilla, deeploop-1_4, deeploop-1_2}` — α exponents
  - `boundary_operator ∈ {none, rmsnorm+alpha, exact_anchor_invariance}`
- Vanilla: `residual = Block(h) + h` (standard Post-LN)
- DeepLoop-1/4: `residual = α·Block(h) + β·h` where α=(2N)^(1/4), β=(8N)^(-1/4) — copied from untied DeepNorm
- DeepLoop-1/2: `residual = α·Block(h) + β·h` where α=(2N)^(1/2), β=(8N)^(-1/2) — correct for shared weights per wiki
- Boundary operator: `BO(h,e) = RMSNorm(h) + α·e` applied before each core pass and before coda
- Exact anchor invariance: Kim et al. arXiv:2607.27656 — force exact anchor invariance so shared block cannot drift input-conditioned reference

**Why here:** The wiki is explicit: "In looped models with shared weights, gradients accumulate across visits, requiring different scaling exponents." DeepLoop correction (α=1/2) is the fix. This is a training-stability sweep, not a novelty sweep.

**Deliverable:** Stability comparison: which scaling/boundary combination survives longest training without divergence?

**Grid parameters:**
- `scaling ∈ {vanilla, deeploop-1_4, deeploop-1_2}`
- `boundary ∈ {none, rmsnorm+alpha, exact-anchor}`
- `max_grad_norm ∈ {0.5, 1.0, 2.0}` — gradient clipping threshold

---

## Phase 9: FPRM Adaptive Halting — Fixed-Point Convergence

**Objective:** Implement and benchmark FPRM-style adaptive halting where the model converges to a fixed point and stops early.

**What to build:**
- New model class: `FPRMModel` in `tinylab/model/fprm_model.py`
- Fixed-point loop: repeat `h_{t+1} = f(h_t)` until convergence
- Adaptive halting criteria:
  - `fp_thresh`: convergence threshold (default 1e-4)
  - `stepsize`: adaptive step size for halting
  - `stepsize_decay`: decay factor for step size
  - `decay_patience`: how long to wait before reducing step size
- Backprop through `n_backwards_L` with-grad fixed-point steps
- Training modes:
  - `det`: fixed max_iter every step
  - `gamma`: sample from Gamma distribution per step
  - `expon`: sample from Exponential distribution per step
- Pre-norm + residual scaling to keep gradients flowing (per FPRM vendor code)

**Why here:** FPRM is the best-documented approach for adaptive halting in looped models. It answers: "Can the model learn *when* to stop looping rather than looping a fixed R?"

**Deliverable:** FPRM model with adaptive halting. Compare throughput and loss-drop against fixed-R at same parameter count.

**Grid parameters:**
- `halting ∈ {fixed-R, adaptive-fp}`
- `max_iter ∈ {10, 20, 32, 64}`
- `n_backwards_L ∈ {2, 4, 6}`
- `iteration_dist ∈ {det, gamma, expon}`
- `fp_thresh ∈ {1e-3, 1e-4, 1e-5}`

---

## Phase 10: Full Grid — Cross-Product Benchmark

**Objective:** Run the complete parameter sweep across all viable configurations.

**What to build:**
- Extended `experiments.yaml` with all grid combinations from Phases 1-9
- Each experiment entry: `{name, model_type, R, core_blocks, prelude, coda, scaling, boundary, supervision, routing, depth_sampler, inference_R, early_exit, d_model, dff, window}`
- Automation script: `bench/run_grid.py` that:
  1. Reads `experiments.yaml`
  2. Launches experiments serially (L3 contention)
  3. Collects results into a CSV report
  4. Generates a comparison table
- Use uv for each experiment: `uv run python -m m2r.train --model <type> --total-tokens 491520 --log-every 10`

**Why here:** This is the culmination. It produces the comprehensive benchmark table that answers every question from Phases 1-9.

**Deliverable:** Complete benchmark CSV + comparison table. Verdict on:
- Which architecture wins on loss-drop
- Which architecture wins on throughput
- Which architecture wins on loss-drop/throughput tradeoff
- Whether looping outperforms stacked depth

---

## Phase 11: RoPE Looping — Cyclic Positional Encoding

**Objective:** Benchmark RoPE looping to reduce positional memory pressure during training.

**What to build:**
- Implement RoPE looping in `tinylab/model/rope.py`
- Position index = `position % window_size` instead of full sequence length
- CLI flag: `--rope-looping` + `--rope-window` (default window=256)
- Ablation: compare performance with and without RoPE looping
- Test as separate experiment from other components

**Why here:** The wiki identifies RoPE looping as an L3 cache optimization. It reduces positional embedding memory from O(seq_len) to O(1). Easy to implement, low risk.

**Deliverable:** Performance comparison: RoPE looping vs standard RoPE on throughput and loss-drop.

**Grid parameters:**
- `rope_mode ∈ {standard, looping}`
- `rope_window ∈ {128, 256, 512}`

---

## Phase 12: RLT — Time-Looping Benchmarks

**Objective:** Implement and benchmark Recurrent Looped Transformer (RLT) — time-looping axis.

**What to build:**
- New model class: `RLTModel` in `tinylab/model/rlt_model.py`
- Causal encoder: builds global KV cache over input sequence
- Recurrent decoder: carries final hidden state and per-layer sliding-window cache
- Per-layer sliding-window cache maintains O(window) state instead of O(seq_len) KV cache
- Hyperparameters: encoder depth, decoder depth, window size for sliding cache

**Why here:** The wiki example: RLT with 5+3 split held perfect accuracy on 256-bit parity where a matched 8-layer Transformer fell to chance. This is a completely different axis from depth-looping.

**Deliverable:** RLT model that matches or exceeds V0 loss-drop on synthetic data.

**Grid parameters:**
- `encoder_layers ∈ {2, 4, 6}`
- `decoder_layers ∈ {2, 3, 4}`
- `sliding_window ∈ {64, 128, 256}`

---

## Phase 13: Training Methods — TPT, Quiet-STaR, GRPO

**Objective:** Benchmark self-training and RL methods on top of the best architecture found in Phase 10.

**What to build:**
- Think-Prune-Train (TPT) loop: sample traces, prune by gold match, SFT
- Quiet-STaR-lite: train model to insert latent thoughts between tokens
- GRPO: GPU-native RL method adapted for CPU
- Critic-free single-rollout RL

**Why last:** These are training methods, not architectural changes. They should be applied to the best architecture found in earlier phases.

**Deliverable:** Best architecture + training method combination that beats V0 on both loss-drop and throughput.

**Grid parameters:**
|- `training_method ∈ {standard-sft, tpt, quiet-star, grpo, critic-free-rl}`
|- `n_traces ∈ {8, 16, 32}` — traces per problem (for TPT/Quiet-STaR)

---

## Phase 14: Block-Routed MoE — CPU-Optimized Expert Routing

**Objective:** Implement block-routed MoE for CPU efficiency — one routing decision per block instead of per-token.

**What to build:**
- New model class: `BlockMoEModel` in `tinylab/model/block_moe_model.py`
- Route every 1024 tokens with a single routing decision (not per-token top-k)
- Gate: softmax over routing weights per block
- Expert affinity: keep experts sticky per block
- Config: `n_experts=128` (configurable), `route_block=1024`, `balance_coef=0.01`
- Prefix routing: route over prefix of sequence, not per-token
- Compare dispatch savings vs token-wise top-k MoE

**Why here:** The wiki notes that token-wise top-k MoE is "GPU-batch friendly, CPU-dispatch hostile." Block routing reduces dispatch count by ~1024× per token. CoSMoEs (Meta on-device) shows this works at 200M/1.4B active params.

**Deliverable:** Block-routed MoE that matches V0 loss-drop with fewer dispatches → higher throughput on CPU.

**Grid parameters:**
- `routing ∈ {no-moe, block-routed, prefix-routed}`
- `n_experts ∈ {16, 32, 64, 128}`
- `route_block ∈ {256, 512, 1024}`
- `balance_coef ∈ {0.001, 0.01, 0.1}`

---

## Phase 15: Vocabulary Surgery — Closed Vocab + Adaptive Softmax

**Objective:** Replace the 16k BPE + sampled softmax + ban list with a closed 4k–8k vocab and adaptive softmax.

**What to build:**
- Closed 4k–8k vocab built from training mix (not pre-trained BPE)
- Character/byte fallback for OOVs (handles unseen characters gracefully)
- Adaptive softmax: separate softmax heads for frequent vs rare tokens
- Rebuild ban list from empirical token frequency when changing the mix
- Parameter savings: embedding table goes from 4.2M (V=16k) to ~1.5M (V=8k) — redirect to d_model or layer depth

**Why here:** The wiki calls the current setup "a pile of hacks." At our parameter scale (3M active params), the vocab design is load-bearing. Ghost tokens are a first-class failure mode. Shrinking the vocab frees the entire parameter budget for deeper/wider models.

**Deliverable:** Closed-vocab model that matches or exceeds V0 loss-drop with fewer parameters or same parameters but more depth.

**Grid parameters:**
- `vocab_type ∈ {16k-bpe, 8k-closed, 4k-closed}`
- `fallback ∈ {none, char-fallback, byte-fallback}`
- `softmax ∈ {standard, adaptive}`
- `ban_list ∈ {800-tokens, rebased-from-frequency}`

---

## Phase 16: Combined Axes — Sandwich + MoR + DeepLoop

**Objective:** Compose the three depth-looping levers that land in Phases 6 and 8. One model, not three ablations.

**What to build:**
- One CLI: `--model v0-looped-sandwich --moe-routing --scaling deeploop-1_2`
- Router (Phase 6) inside `LoopBlock`. DeepLoop scale (Phase 8) on the same residual.
- Do not add a fourth model class. Extend `SandwichModel` kwargs only.
- YAML names: `combo-2-2-2-r24-mor`, `combo-2-4-2-r12-deeploop`

**Why here:** After isolated MoR and DeepLoop, we need the joint point. Wiki `recurrent-depth` treats these as orthogonal axes.

**Deliverable:** One combined run at `total_tokens=250000`. Throughput and Δ_loss vs C (`looped-2-2-2-r24`).

**Grid parameters:**
- `routing ∈ {off, mor}`
- `scaling ∈ {vanilla, deeploop-1_2}`
- `R ∈ {12, 24}`

**Constraint:** Serial L3 protocol. One experiment at a time. No CUDA.

---

## Phase 17: Score Centering under TIM

**Objective:** Add the additive score-centering correction to critic-free single-rollout RL.

**What to build:**
- `tinylab/train/score_centering.py` — center log-prob scores before the policy update
- Wire into the existing critic-free path only. Do not add a value head.
- CLI: `--score-centering` (bool)
- Ablation: TIM on vs off, centering on vs off (2×2)

**Why here:** Wiki `score-centering` (Marek & Ryabinin, 2026) is the documented fix for trainer/sampler drift. Phase 13 methods without this correction are not a fair RL test on CPU.

**Deliverable:** Loss and KL traces for 250k tokens. Centering must not change the architecture.

**Grid parameters:**
- `score_centering ∈ {off, on}`
- `tim ∈ {matched, mismatched-bf16-vs-fp32}`

---

## Phase 18: Elicitation Playbook on MathCAMPS

**Objective:** Run the 4-step elicitation stack on the best architecture from Phase 10/16.

**What to build:**
- Data path: MathCAMPS answer-only traces
- Steps: STaR → Think-Prune-Train → GRPO (or critic-free) → Quiet-STaR-lite
- Special tokens from `special-token-design` (`<|scx:v1:...|>`). Unicode tokenizer only for this phase (BPE stays as-is elsewhere).
- Fade answer-conditioned chains per `answer-conditioned-chain-degradation`

**Why here:** Architecture work does not elicit reasoning. Wiki `elicitation-vs-acquisition` says spend RL only after pretrain support exists.

**Deliverable:** In-scope vs out-of-scope accuracy table. No claim of new knowledge.

**Grid parameters:**
- `stage ∈ {star, tpt, rl, quiet-star}`
- `n_traces ∈ {8, 16}`

---

## Phase 19: Tokenizer Surface — Closed Vocab vs Tokenizer-Free

**Objective:** Compare three token surfaces at matched param budget after Phase 15.

**What to build:**
- Keep V0 AMX BPE as control.
- Keep V1 Unicode as the existing 16k path.
- Add a byte/char fallback run (wiki `tokenizer-free-models`) as a third arm. Do not replace BPE in V0.
- Adversarial smoke: character-level perturbation set from `bpe-adversarial-vulnerabilities`. Measure exact-match drop.

**Why here:** Vocab surgery (Phase 15) shrinks BPE. This phase tests whether dropping BPE is better than shrinking it.

**Deliverable:** Δ_loss, tok/s, and adversarial drop for three surfaces. 250k tokens each.

**Grid parameters:**
- `surface ∈ {amx-bpe-16k, unicode-16k, byte-fallback}`
- `adversarial ∈ {off, char-perturb}`

---

## Phase 20: Host Certification Grid (250k tokens)

**Objective:** Run the A/B/C looped-vs-stacked comparison and the Phase 16 combo on the host. Record tok/s and Δ_loss. This is the missing Phase 5 training run.

**What to build:**
- No new model code.
- YAML already has A=`allswa-6l`, B=`looped-2-4-2-r12`, C=`looped-2-2-2-r24`.
- Shared bench: `total_tokens: 250000` (user 2026-09-25).
- Serial: `uv run python -m m2r.bench.launch --name <name>` one at a time.
- Write CSV + wiki note on `m2r-architecture`.

**Why here:** Sandbox cannot be the L3/AMX source of truth. Host numbers decide whether looping beats stacked depth.

**Deliverable:** Three (or four with combo) rows: name, params, tok/s, Δ_loss, Δ_norm. Verdict: ship C, ship A, or ship combo.

**Constraint:** CPU only. `--wandb-offline`. No parallel jobs.

---

## Benchmark Execution Protocol

All benchmarks follow these rules:
1. **Serial execution** — one at a time, no parallelism (L3 contention protocol)
2. **250,000 tokens** default for host/grid runs (was 30 steps × 16384 = 491,520). Override with `--total-tokens`. Smoke can go lower.
3. **Synthetic data** — for speed; real data for Phase 13+
4. **bf16 mixed precision** — `--bf16` flag
5. **W&B offline** — `--wandb-offline` flag
6. **No torch.compile** — CPU benefits are nil (proven in prior sweeps)

### Launcher Features (Phase 10+)
- `--steps N`: override step count (reduces run time for grid exploration)
- `--total-tokens N`: override token count directly
- `--tokens-per-step N`: override tokens per step (default 16384)
- `--lr LR`, `--warmup N`, `--seed N`, `--seq-len N`, `--seq-len-cap N`: parameter overrides
- `--dry-run`: print commands without executing
- `--name NAME`: run only specific experiment
- Automatic metric extraction from log files
- CSV output of all results

---

## Success Criteria per Phase

| Phase | Success Metric |
|-------|---------------|
| 1 | Unit tests green, Block interface matches V0 |
| 2 | Sandwich model trains on synthetic data |
| 3 | Iterative supervision shows intermediate loss drop |
| 4 | Variable R training, fixed R inference works |
| 5 | Direct comparison table: looped vs stacked |
| 6 | MoR routing reduces per-token FLOPs |
| 7 | Coconut model trains (different axis) |
| 8 | DeepLoop-1/2 prevents gradient explosion |
| 9 | FPRM adaptive halting converges and halts early |
| 10 | Complete benchmark CSV with 20+ experiments |
| 11 | RoPE looping reduces memory without hurting loss |
| 12 | RLT model trains on synthetic data |
| 13 | Production model: loss-drop ≥ -0.018 AND throughput ≥ 4760 tok/s |
| 14 | Block-routed MoE matches V0 loss-drop with fewer dispatches |
| 15 | Closed-vocab model matches V0 loss-drop with fewer params |
| 16 | Combined sandwich+MoR+DeepLoop trains; Δ_loss vs C recorded |
| 17 | Score centering 2×2 TIM ablation completes without architecture change |
| 18 | Elicitation stages run on MathCAMPS; in-scope table exists |
| 19 | Three token surfaces compared; adversarial drop reported |
| 20 | Host 250k A/B/C (+combo) CSV and verdict |

## Wiki Cross-References

All phases reference wiki pages:
- [[looped-transformer]] — Phase 1, 2, 5
- [[sandwich-looping]] — Phase 2, 10
- [[input-reinjection]] — Phase 1, 2, 8
- [[iterative-supervision]] — Phase 3, 10
- [[curse-of-depth]] — Phase 5 (motivation)
- [[deeploop]] — Phase 1, 8
- [[test-time-compute]] — Phase 4, 5
- [[token-adaptive-recursion]] — Phase 6
- [[fprm]] — Phase 9
- [[fixed-point-looped-transformer]] — Phase 9
- [[huginn]] — Phase 2, 5
- [[nanbeige]] — Phase 2, 10
- [[ouro]] — Phase 4, 5
- [[coconut-latent-cot]] — Phase 7, 11
- [[recurrent-looped-transformer]] — Phase 12
- [[recurrent-depth]] — umbrella concept for Phases 1-12
- [[trm]] — Phase 9 (baseline)
- [[hrm]] — Phase 9 (baseline)
- [[m2r-architecture]] — Phase 10 (update)
- [[think-prune-train]] — Phase 13
- [[quiet-star]] — Phase 13
- [[grpo-training]] — Phase 13
- [[l3-cache-optimization]] — Phase 11
- [[score-centering]] — Phase 17
- [[training-inference-mismatch]] — Phase 17
- [[elicitation-playbook]] — Phase 18
- [[special-token-design]] — Phase 18
- [[tokenizer-free-models]] — Phase 19
- [[bpe-adversarial-vulnerabilities]] — Phase 19
