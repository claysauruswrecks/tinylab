---
title: Inkling 2 Mini Thinkingless — Zero-Training Weight-Space Programming
created: 2026-12-27
updated: 2026-12-27
type: concept
tags: [weight-space-programming, looped-transformer, moe, reasoning-effort, rank-1-edit, fast-weight-programmer, zero-training, inference-efficiency, tinker, thinking-machines-lab]
sources: [raw/articles/inkling-2-mini-thinkingless-wsp-2026.md]
confidence: medium
related: [looped-weight-space-programming, fast-weight-programmers-and-linear-transformers, fast-weight-programmer-historical-lineage, universal-transformer, recurrent-depth, coconut-latent-cot]
---

# Inkling 2 Mini Thinkingless — Zero-Training Weight-Space Programming

Drop-in, zero-gradient, closed-form rank-1 weight-space edit of Thinking Machines Lab's Inkling-2-Mini (26.4B total / ~3.4B active MoE looped transformer). Cuts "thinking" tokens up to ~35% on GPQA-Diamond at high effort while matching or exceeding base accuracy. Distributed as merged checkpoint + 9.4 MB F32 LoRA-style adapter, Apache-2.0.

**Author:** Ash (@Ash_Eriga), community modification; base model by Thinking Machines Lab  
**Announced/published:** 26 December 2026  
**Weights:** https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless (merged) · https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless-GGUF  
**Base:** https://huggingface.co/thinkingmachines/Inkling-2-Mini · https://thinkingmachines.ai/news/inkling-2-mini/  
**Announcement (30s demo):** https://x.com/Ash_Eriga/status/2136820864939147516

Framed explicitly as **Weight Space Programming (WSP)**; noted by Schmidhuber as continuous with his 1991–92 Fast Weight Programmers ([[fast-weight-programmer-historical-lineage]], [[fast-weight-programmers-and-linear-transformers]]).

## Base Architecture: Inkling-2-Mini

Multimodal (text + image → text) decoder-only sparse MoE with native looping (released 2026-11-20):

| Property | Value |
|----------|-------|
| Total params | 26.4 B |
| Active per pass | 3.4 B (~5.4 B effective with 3 middle passes) |
| Hidden size / heads / KV heads | 2304 / 24 / 8 |
| Vocabulary | ~201 k |
| Layers | 24 stored, 4 blocks of 6; layers 6–17 loop 3× (48 logical applications/token) |
| MoE | 128 experts/layer, 8 routed active (pruned mid-training); NVFP4/MXFP8 experts |
| Attention | Hybrid local (SWA) + global |
| Context | Up to 1 M tokens |
| Effort control | Continuous `reasoning_effort` (minimal ≈0.1 … xhigh ≈0.99) |
| Footprint | ~20 GB native mixed-precision; consumer hardware (32 GB Apple Silicon / DGX Spark) |

The middle block is the recurrent "thinking" loop. Long reasoning traces at high effort contain redundant self-verification across later loop passes — the target of the edit.

## The Thinkingless Intervention

### Concept
Instead of changing the external `reasoning_effort` prompt, inject a permanent closed-form modification into the weights. "Five small stitches" re-program the loop's internal behaviour: state-dependent rank-1 updates respond to hidden-state statistics characteristic of recurrent passes 1 and 2 while suppressing pass-0-associated behaviour. Zero gradient steps; MoE experts bit-identical to base.

### Math
Canonical rank-1 update: $W' = W + \mathbf{u}\mathbf{v}^\top$, with $(\mathbf{u}, \mathbf{v})$ chosen so the update amplifies/attenuates an input–output direction correlating with redundant verification in later loop passes. Applied only to attention output projection (`wo_ud` / `o_proj`-style), modulating the residual-stream contribution without touching MoE FFN experts. State-dependence arises because the effective rank-1 contribution depends on the projection magnitude onto $\mathbf{v}$.

**Causality control:** norm-matched orthogonal control adapter (cosine ≈ 1e-9, same Frobenius norm) completely abolishes the token-reduction effect — the specific direction is causal, not merely the perturbation's presence.

### Layers Modified
Exactly five BF16 `attn.wo_ud` tensors: **layer 0** (early, non-looped), **layers 11, 12** (inside loop), **layers 16, 17** (later in loop). Everything else identical to base. Cosine fidelity of patched vs original: 0.993–0.999 on looped layers (lower on layer 0). Adapter: `adapters/thinkingless_lora.safetensors`, 9.4 MB F32, PEFT-compatible.

## Empirical Results

Tinker evals, exact F32 adapter, seed 42, 64k token cap, native effort levels. GPQA-Diamond strict + LiveCodeBench v6, combined n = 373.

| Effort | GPQA strict (Base → Thinkingless) | LCB v6 (Base → Thinkingless) | Combined | GPQA tokens (Base → Thinkingless) |
|--------|-----------------------------------|------------------------------|----------|-----------------------------------|
| minimal (0.1) | 76.26% → **79.29%** | 73.71% → **76.57%** | 75.07% → **78.02%** | 1.8k → **1.1k** |
| low (0.2) | 77.27% → 75.76% | 74.86% → 73.14% | 76.14% → 74.53% | 2.0k → **1.2k** |
| medium (0.7) | 85.86% → 85.86% | 76.00% → 76.00% | 81.23% → 81.23% | 7.8k → **3.5k** |
| high (0.9) | 86.87% → **88.89%** | 76.57% → 76.57% | 82.04% → **83.11%** | 14.7k → **9.5k** (~35% fewer) |
| xhigh (0.99) | 82.83% → **87.88%** (McNemar p=0.0129) | 76.57% → **80.57%** (+4.0pp) | 79.89% → **84.45%** | 16.8k → **12.2k** |

Full suite at high effort: ~5.17M tokens vs base's 6.63M (~22% reduction), solving 310 vs 306 problems strict. Accuracy–token curve lies strictly above and left of base at every measured effort level. Orthogonal control: ~zero token reduction (sometimes +2–3%).

**Recommended serving:** `vllm serve Ash-Eriga/Inkling-2-Mini-Thinkingless`, effort="high"/"xhigh", temperature 1.0, top_p 1.0, top_k −1. Merged checkpoint is drop-in.

## Prior and Related Work

### Fast Weight Programmers (Schmidhuber, 1991–1992)
Schmidhuber publicly noted WSP is "an old hat": his FWP work has a slow network learn (by GD) to emit rapid outer-product updates modifying fast weights; the 1991 unnormalised linear Transformer is a special case. Thinkingless is a **static, analytically solved specialisation** of the same outer-product idea — applied once rather than generated dynamically per step. See [[fast-weight-programmers-and-linear-transformers]] and [[fast-weight-programmer-historical-lineage]].

### Contemporary WSP
Term popularised Nov 2026 by MIT CSAIL (Takehi, Teoh, Zhang, Khattab), "Sparks of Weight-Space Programming" (GPT-6 Astra): read weights to identify training data; repair failing control policies; write game-playing nets from zero weights; edit 0.016% of Qwen3.5-0.8B weights to suppress reasoning loops (MATH-500: 7.9% → 48.1%, no gradients). Formalisations: arXiv:2611.34612 ("Do We Really Need an LLM for Weight-Space Programming?" — Forward WSP / closed-form linear algebra), arXiv:2612.27474, OpenWSP, WeightBench, WeightCode.

Rank-1 updates $\Delta W = \mathbf{a}\mathbf{b}^\top$ and directional projections $W' = W - \mathbf{r}(\mathbf{r}^\top W)$ recur as the atomic operation both LLM agents and analytical methods converge on.

### Related Techniques
- **Looped/recurrent transformers:** base architecture; universal transformers, depth-adaptive computation, layer reuse ([[universal-transformer]], [[recurrent-depth]])
- **Author's Qwen experiment:** Ash-Eriga/Qwen4-35B-A3B-Thinkingless — ~38% fewer GPQA reasoning tokens retaining 97.1% of high-effort performance; smaller regressions than Inkling result
- **Abliteration / directional ablation:** refusal-direction removal via orthogonal projection on attention output projections — methodologically related; the orthogonal control here follows the same pattern
- **Hypernetworks / fast-weight controllers:** closed-form analytical edits are the zero-training extreme of that spectrum
- **Distinction from [[looped-weight-space-programming]]:** that page covers cirnosad's LoopedWSP (LLM writes known algorithms into looped block weights, maze solving); Thinkingless is an empirical efficiency edit on a released frontier MoE, not algorithm programming

## Implementation Notes for Local Agents

1. **Reproduction:** download base checkpoint + 9.4 MB adapter; merge rank-1 updates into five `attn.wo_ud` tensors (or PEFT-load). Merged weights published.
2. **Reverse-engineer the vectors:** extract patched-minus-original difference; SVD or outer-product decomposition recovers $\mathbf{u}$, $\mathbf{v}$. Compare pass-0 vs pass-1/2 activation statistics to reconstruct the fitting target. **Exact analytical solver not published.**
3. **Generalisation targets:** other looped/depth-recurrent models; non-looped models with verification loops (demonstrated on Qwen); other matrices (MLP down-projections); dynamic input-dependent versions via small controller (back toward classic FWP).
4. **Serving:** vLLM, SGLang, Transformers, llama.cpp (GGUF). Effort control stacks with the weight edit.
5. **Caveats:** closed-form solver unpublished; LiveCodeBench token savings smaller than GPQA; low-effort regimes show mild accuracy regression; **always include an orthogonal control when claiming causality.**

## Research Opportunities (from source)

- Publish the exact analytical procedure for the five rank-1 pairs
- Systematic search for most effective layers/ranks across architectures
- Combination with test-time compute scaling, speculative decoding, early-exit
- Theoretical characterisation: which residual-stream directions = "redundant verification" vs "necessary computation" in looped models
- Extension to larger Inkling-2 models and other controllable-effort families
- Open-source libraries turning natural-language goals into closed-form weight-space programs

## tinylab Relevance Assessment

### Potential Integration Points

1. **Directly relevant to CompositionModel looped architecture:** tinylab's CompositionModel loops layers (sandwich looping, elastic looped transformers); Thinkingless demonstrates a zero-training post-hoc edit that suppresses redundant verification passes. Same lever, different scale.
2. **Orthogonal-control methodology:** the norm-matched orthogonal control (cosine ≈ 1e-9 abolishes effect) is a cheap causality test tinylab can adopt for any weight-edit claim (e.g., logo ReInJect experiments, gradient-flow fixes).
3. **Effort-token Pareto as evaluation frame:** the accuracy–token curve framing (above/left = better) is a clean way to report tinylab reasoning-effort results.
4. **FWP connection:** static closed-form rank-1 edit = zero-training extreme of the FWP spectrum already documented in [[fast-weight-programmers-and-linear-transformers]]; delta-rule/Householder forms are the natural dynamic generalisation.
5. **MoE untouched:** experts bit-identical means the edit composes with any expert-level work (routing, pruning) tinylab does.

### Validation Recommendations

1. Pull the 9.4 MB adapter; SVD the five patched `wo_ud` differences; check rank-1 structure and recover $(\mathbf{u}, \mathbf{v})$
2. Reproduce orthogonal control locally (should abolish effect)
3. Re-run GPQA-Diamond strict + LCB v6 at high/xhigh effort with the adapter; verify ~35%/~22% token reductions
4. Test on tinylab's own looped models: do pass-0 vs pass-1/2 activation statistics differ enough for a rank-1 stitch to help?
5. Watch for the low-effort regression (0.2 regime) in any re-evaluation

### Caveats

- Exact analytical procedure for the vectors is **not published** — reproduction requires reverse-engineering
- Numbers from model card + independent summaries; no third-party replication recorded in this wiki yet
- Coding-task savings materially smaller than science-task savings
- Confidence MEDIUM: released artifacts are fully checkable (weights + adapter + eval harness), which raises confidence above the LOW-rated ingests, but replication pending

## Cross-References

- [[looped-weight-space-programming]] — cirnosad's LoopedWSP (algorithm programming into looped weights; distinct technique)
- [[inkling-2-small-psgd-kfac]] — sibling model (594B/17B, Nov 2026) + the unconfirmed PSGD-KFAC optimizer hypothesis for its efficiency; Mini's looping is frontier-scale validation of tinylab's architecture direction
- [[fast-weight-programmers-and-linear-transformers]] — FWP/delta-rule machinery (dynamic generalisation of the static rank-1 edit)
- [[fast-weight-programmer-historical-lineage]] — Schmidhuber 1991–92 lineage
- [[universal-transformer]] — layer-reuse architecture family
- [[recurrent-depth]] — umbrella concept for time-looping
- [[coconut-latent-cot]] — alternative reasoning-token reduction direction (latent CoT)
- [[sandwich-looping]] — tinylab's looped arrangement
- [[composition-model-gradient-flow-fixes]] — tinylab's looped model where this technique could be tested

## References

- Announcement: https://x.com/Ash_Eriga/status/2136820864939147516
- Model card & weights: https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless · GGUF: https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless-GGUF
- Base: https://thinkingmachines.ai/news/inkling-2-mini/ · https://huggingface.co/thinkingmachines/Inkling-2-Mini · https://github.com/huggingface/blog/blob/main/inkling2mini.md
- Schmidhuber FWP overview: https://people.idsia.ch/~juergen/fast-weight-programmer-1991-transformer.html · Neural Computation 4(1), 131–139 (1992)
- Takehi et al., "Sparks of Weight-Space Programming" (MIT CSAIL, Nov 2026): https://www.datacamp.com/blog/weight-space-programming · https://agentspulse.github.io/tutorials/weight-space-programming/
- arXiv:2611.34612 (Forward WSP), arXiv:2612.27474, OpenWSP, WeightBench, WeightCode
- Author's Qwen experiment: https://huggingface.co/Ash-Eriga/Qwen4-35B-A3B-Thinkingless