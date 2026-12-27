---
source_url: https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless ; https://x.com/Ash_Eriga/status/2136820864939147516
ingested: 2026-12-27
sha256: 3896197471f21c6b3aab00066305048a1818a211fa8f455337fc1cf161ac5376
---

# Inkling 2 Mini Thinkingless: Zero-Training Weight-Space Programming for Reduced Reasoning Tokens in a Looped MoE Transformer

**Authors / Source**: Community modification by Ash (@Ash_Eriga); base model by Thinking Machines Lab.  
**Date**: Announced 26 December 2026; weights published 26 December 2026.  
**License**: Apache-2.0 (both base and modified).  
**Primary links**:  
- Hugging Face merged weights: https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless  
- GGUF: https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless-GGUF  
- Base model: https://huggingface.co/thinkingmachines/Inkling-2-Mini  
- Announcement post (with 30s demo video): https://x.com/Ash_Eriga/status/2136820864939147516  
- Detailed technical write-ups: https://xerj.org/science/inkling-2-mini-thinkingless-weight-edit ; https://www.orcarouter.ai/models/ash-eriga/inkling-2-mini-thinkingless ; https://alphasignal.ai/model/inkling-2-mini-thinkingless-cuts-reasoning-tokens-35-while-boosting-accuracy  

This report is written for local agents (e.g., Hermes with llm-wiki skill) to enable independent research, reproduction, and extension of zero-training weight-space interventions on looped / recurrent transformer architectures. All claims are grounded in the released model card, independent technical summaries, and the announcement materials as of late December 2026. Exact analytical formulas for the vectors were not published; agents should reverse-engineer or re-derive them from the released adapters and the stated fitting target.

## 1. Executive Summary

Inkling 2 Mini Thinkingless is a drop-in, zero-gradient, closed-form rank-1 weight-space edit of Thinking Machines Lab’s Inkling-2-Mini (a 26.4 B total / ~3.4 B active-per-pass Mixture-of-Experts looped transformer). Five specific BF16 attention output projection matrices (`attn.wo_ud` in layers 0, 11, 12, 16 and 17) receive a state-dependent rank-1 update that preferentially modulates later passes of the model’s 3-pass recurrent loop over layers 6–17.  

The intervention reduces generated “thinking” tokens by up to ~35 % on GPQA-Diamond at high effort while matching or exceeding base-model accuracy, and shifts the entire accuracy–compute Pareto frontier upward and leftward across effort levels. A norm-matched orthogonal control adapter abolishes the effect, supporting causality. Mixture-of-Experts expert weights (NVFP4 / MXFP8) are left untouched. The modification is distributed both as a merged checkpoint and as a 9.4 MB F32 LoRA-style adapter.

The technique is explicitly framed as **Weight Space Programming** (WSP) and is noted by Jürgen Schmidhuber as continuous with his 1991–92 Fast Weight Programmers.

## 2. Base Architecture: Inkling-2-Mini

Inkling 2 Mini (released 20 November 2026) is a multimodal (text + image → text) decoder-only sparse MoE with native looping.

- **Scale**: 26.4 B total parameters; 3.4 B active per single pass; ~5.4 B effective active parameters per token once the three middle-layer passes are counted. Hidden size 2304; 24 attention heads; 8 KV heads; vocabulary ~201 k.  
- **Layer organisation**: 24 stored decoder layers organised in four blocks of six. Layers 0–5 and 18–23 execute once; layers 6–17 execute three times with shared weights (48 logical layer applications per token). The middle block is the recurrent “thinking” loop.  
- **MoE**: 128 experts per layer, 8 routed experts active per token (after mid-training pruning from a larger expert pool). Experts are trained and shipped in mixed NVFP4 / MXFP8; non-expert weights in higher precision.  
- **Attention**: Hybrid local (sliding-window) and global layers.  
- **Context**: Up to 1 M tokens.  
- **Controllable effort**: Continuous `reasoning_effort` parameter (named levels: minimal ≈ 0.1, low ≈ 0.2, medium ≈ 0.7, high ≈ 0.9, xhigh ≈ 0.99). Changing effort moves the model along its base accuracy–token curve rather than changing the underlying weight program.  
- **Inference footprint**: ~20 GB native mixed-precision checkpoint; runs on consumer hardware (e.g., 32 GB Apple Silicon or a single NVIDIA DGX Spark).  

Official sources: https://thinkingmachines.ai/news/inkling-2-mini/ ; https://huggingface.co/thinkingmachines/Inkling-2-Mini ; https://github.com/huggingface/blog/blob/main/inkling2mini.md .

The looping design already trades parameter count for additional depth on every token. Long reasoning traces at high effort frequently contain redundant self-verification across the later loop passes.

## 3. The Thinkingless Intervention: Weight-Space Programming via Rank-1 Stitches

### 3.1 Conceptual Framing

Instead of (or in addition to) changing the external `reasoning_effort` prompt, Thinkingless injects a permanent, closed-form modification into the weight matrices themselves. The author describes the five modified layers as “five small stitches” that re-program the loop’s internal behaviour. The update is state-dependent: it is designed to respond to hidden-state statistics characteristic of recurrent passes 1 and 2 while suppressing or down-weighting behaviour associated with the initial pass (pass 0).

This is a pure weight-space program: the vectors that define the rank-1 update are solved analytically (or hand-designed from activation statistics) with zero gradient steps. The MoE experts remain bit-identical to the base model.

### 3.2 Mathematical Formulation

A rank-1 update to a weight matrix \(W\) takes the canonical form

\[
W' = W + \mathbf{u}\mathbf{v}^\top
\]

(or an equivalent low-rank residual). The pair of vectors \((\mathbf{u}, \mathbf{v})\) is chosen so that the update preferentially amplifies or attenuates a particular input–output direction that correlates with redundant verification in later loop passes.  

Because the update is applied only to the attention output projection (`wo_ud` / `o_proj`-style matrix), it modulates the residual stream contribution of the attention sub-layer without touching the MoE feed-forward experts. The state-dependence arises because the effective contribution of the rank-1 term depends on the current residual stream (i.e., the magnitude of the projection onto \(\mathbf{v}\)).

A companion **norm-matched orthogonal control** adapter is released. Rotating the update direction to be orthogonal (cosine similarity \(\approx 10^{-9}\)) while preserving the Frobenius norm of the perturbation completely abolishes the token-reduction effect, confirming that the specific direction, not merely the presence of a small perturbation, is causal.

### 3.3 Layers Modified

Exactly five BF16 `attn.wo_ud` tensors are edited:

- Layer 0 (early, non-looped)  
- Layers 11, 12 (inside the loop)  
- Layers 16, 17 (later in the loop)  

All other parameters—including every expert, every router, embeddings, norms, and the remaining attention projections—remain identical to the base checkpoint. Cosine fidelity of the patched matrices to the original is reported as high (0.993–0.999 on the looped layers; lower on layer 0).

The standalone adapter `adapters/thinkingless_lora.safetensors` is a 9.4 MB F32 file that can be merged or applied via PEFT-style machinery.

## 4. Empirical Results

Evaluations were performed on Tinker with the exact F32 adapter, seed 42, 64 k token cap, and the model’s native effort levels. Numbers below are taken from the model card and independent summaries (GPQA-Diamond strict + LiveCodeBench v6, combined \(n = 373\)).

| Effort | GPQA strict (Base / Thinkingless) | LCB v6 (Base / Thinkingless) | Combined accuracy | GPQA mean tokens (Base / Thinkingless) | Notes |
|--------|-----------------------------------|------------------------------|-------------------|---------------------------------------|-------|
| minimal (0.1) | 76.26 % / **79.29 %** | 73.71 % / **76.57 %** | 75.07 % / **78.02 %** | 1.8 k / **1.1 k** | — |
| low (0.2) | 77.27 % / 75.76 % | 74.86 % / 73.14 % | 76.14 % / 74.53 % | 2.0 k / **1.2 k** | Slight accuracy regression |
| medium (0.7) | 85.86 % / 85.86 % | 76.00 % / 76.00 % | 81.23 % / 81.23 % | 7.8 k / **3.5 k** | Large token saving |
| high (0.9) | 86.87 % / **88.89 %** | 76.57 % / 76.57 % | 82.04 % / **83.11 %** | 14.7 k / **9.5 k** | **~35 % fewer GPQA tokens**, truncations 32 → 20 |
| xhigh (0.99) | 82.83 % / **87.88 %** (McNemar \(p=0.0129\)) | 76.57 % / **80.57 %** (+4.0 pp) | 79.89 % / **84.45 %** | 16.8 k / **12.2 k** | Dominates; overall ~22 % fewer tokens across the suite |

Across the full suite at high effort the model generates ~5.17 M tokens versus the base’s 6.63 M (~22 % reduction) while solving 310 vs 306 problems under strict scoring. The accuracy–token curve of Thinkingless lies strictly above and to the left of the base model’s curve at every effort level that was measured. The orthogonal control produces essentially zero token reduction (sometimes +2–3 % tokens), confirming the directional specificity of the edit.

Recommended serving: `vllm serve Ash-Eriga/Inkling-2-Mini-Thinkingless` with `effort="high"` or `"xhigh"`, temperature 1.0, top_p 1.0, top_k −1. The merged checkpoint is a drop-in replacement.

## 5. Prior and Related Work

### 5.1 Fast Weight Programmers (Schmidhuber, 1991–1992)

Jürgen Schmidhuber publicly noted that weight-space programming is “an old hat” and pointed to his Fast Weight Programmer work:

- Schmidhuber, J. (1992). Learning to Control Fast-Weight Memories: An Alternative to Dynamic Recurrent Networks. *Neural Computation*, 4(1), 131–139.  
- Overview and links: https://people.idsia.ch/~juergen/fast-weight-programmer-1991-transformer.html (also mirrored in various archives).  

In those papers a slow network learns (by gradient descent) to emit rapid outer-product updates that modify the fast weights of a second network. The 1991 unnormalised linear Transformer is explicitly identified as a special case. The modern closed-form rank-1 edit used in Thinkingless is a static, analytically solved specialisation of the same outer-product idea, applied once rather than generated dynamically at every step.

### 5.2 Contemporary Weight-Space Programming (WSP)

The term “Weight-Space Programming” was popularised in November 2026 by MIT CSAIL researchers (Rikiya Takehi, Jayden Teoh, Alex Zhang, Omar Khattab) in the blog post “Sparks of Weight-Space Programming”. Using GPT-6 Astra they demonstrated that a frontier LLM can:

- Read raw weights and identify what a network was trained on,  
- Repair a failing control policy by editing a few percent of its weights,  
- Write game-playing networks from zero weights,  
- Edit 0.016 % of the weights of Qwen3.5-0.8B to suppress reasoning loops, raising MATH-500 from 7.9 % to 48.1 % with no gradient steps.

Key references:
- https://www.datacamp.com/blog/weight-space-programming  
- https://agentspulse.github.io/tutorials/weight-space-programming/  
- Subsequent formalisations and benchmarks: arXiv:2611.34612 (“Do We Really Need an LLM for Weight-Space Programming?” – Forward Weight-Space Programming / closed-form linear algebra), arXiv:2612.27474, OpenWSP, WeightBench, WeightCode, etc.

Rank-1 (or low-rank) updates of the form \(\Delta W = \mathbf{a}\mathbf{b}^\top\) or directional projections \(W' = W - \mathbf{r}(\mathbf{r}^\top W)\) appear repeatedly as the atomic operation that both LLM agents and pure analytical methods converge on.

### 5.3 Related Techniques and Concurrent Work

- **Looped / recurrent transformers**: The base Inkling-2-Mini architecture itself; earlier work on universal transformers, depth-adaptive computation, and layer reuse.  
- **Attention residual / gated residual connections** used in later Inkling generations.  
- **Author’s own Qwen experiment**: Ash-Eriga/Qwen4-35B-A3B-Thinkingless (https://huggingface.co/Ash-Eriga/Qwen4-35B-A3B-Thinkingless). Reported ~38 % fewer reasoning tokens on GPQA-Diamond while retaining 97.1 % of high-effort performance; small overall regressions relative to the Inkling result.  
- **Abliteration / directional ablation** literature (e.g., refusal direction removal via orthogonal projection on attention output projections). The Thinkingless control experiment is methodologically related.  
- **Hypernetworks and fast-weight controllers** more broadly; closed-form analytical edits are the zero-training extreme of the same spectrum.

## 6. Implementation Notes for Local Agents

1. **Reproduction path**: Download the base `thinkingmachines/Inkling-2-Mini` checkpoint and the 9.4 MB adapter. Merge the rank-1 updates into the five `attn.wo_ud` tensors (or load via PEFT). The merged weights are already published for convenience.  
2. **Reverse-engineering the vectors**: Extract the difference between patched and original matrices; perform SVD or outer-product decomposition. The dominant singular vectors should recover \(\mathbf{u}\) and \(\mathbf{v}\). Compare activation statistics on pass-0 versus pass-1/2 hidden states to reconstruct the fitting target.  
3. **Generalisation targets**:  
   - Other looped or depth-recurrent models (universal transformers, recurrent depth models, etc.).  
   - Non-looped models that exhibit verification loops at high effort (as demonstrated on Qwen).  
   - Different matrices (MLP down-projections, other attention projections).  
   - Dynamic / input-dependent versions that recompute the rank-1 update from a small controller (returning closer to classic Fast Weight Programmers).  
4. **Serving**: Compatible with vLLM, SGLang, Transformers, llama.cpp (via GGUF). Effort control remains available and stacks with the weight edit.  
5. **Caveats**: Exact closed-form solver used by the author is not published. Performance on coding (LiveCodeBench) shows smaller token savings than on science (GPQA). Low-effort regimes can show mild accuracy regression. Always include an orthogonal control when claiming causality.

## 7. Research Opportunities

- Publish the exact analytical procedure that produced the five rank-1 pairs.  
- Systematic search for the most effective layers and ranks across architectures.  
- Combination with test-time compute scaling, speculative decoding, or early-exit.  
- Theoretical characterisation of which residual-stream directions correspond to “redundant verification” versus “necessary computation” in looped models.  
- Extension to larger Inkling-2 models and to other families that expose controllable reasoning effort.  
- Open-source libraries that turn a natural-language goal (“reduce circular self-verification while preserving accuracy”) into a closed-form weight-space program.

## References (selected)

- Ash_Eriga announcement and video: https://x.com/Ash_Eriga/status/2136820864939147516  
- Model card & weights: https://huggingface.co/Ash-Eriga/Inkling-2-Mini-Thinkingless  
- Thinking Machines Lab, Inkling 2 Mini: https://thinkingmachines.ai/news/inkling-2-mini/  
- Schmidhuber Fast Weight Programmers overview: https://people.idsia.ch/~juergen/fast-weight-programmer-1991-transformer.html  
- Schmidhuber 1992 paper (Neural Computation).  
- Takehi et al., Sparks of Weight-Space Programming (MIT CSAIL, Nov 2026).  
- Yao, “Do We Really Need an LLM for Weight-Space Programming?” arXiv:2611.34612.  
- Independent technical summaries cited above.

---

*This document is intended as a self-contained technical briefing. Local agents are encouraged to fetch the linked model cards, extract the adapters, and experimentally verify or extend the rank-1 intervention on other looped or high-effort reasoning models.*
