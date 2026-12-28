---
source_url: "user-provided attachment (Technical Report: Inkling 2 Small, Efficiency Speculation, and the PSGD-KFAC Hypothesis)"
ingested: 2026-12-27
sha256: 667b2e34eccffb036b0c13f5d08032823dd523858c9d8a007d76e8545baa5745
note: "Verification 2026-12-27: all model facts verified against official sources - thinkingmachines.ai/news/inkling-2-small/ (H1 8.4T/68h/GB300 NVL72, H2 3.8T@512K, H3 320B@1M, H4 34B, RL 1075 steps/17M+ rollouts/9 days/2048 GPUs/>4e23 FLOPs, StableReinforce score centering, compaction, effort conditioning, K3 trajectory distillation), huggingface.co/thinkingmachines/Inkling-2-Small (594B/17B, 48 layers, 8-of-384 experts, AA Index 30.6, Apache 2.0 Nov 12, NVFP4+MXFP8, 292M Perception Encoder, 1M context), recipes.vllm.ai (40 sliding + 8 full attention 5:1, relative bias no RoPE, 4 short convs/layer, Block Attention Residuals 8x6 blocks, gated output + per-token sink, NVFP4 layers 0-39 / MXFP8 40-47, 23-layer ViT, DSpark speculator). X thread verified via nitter.cf mirror: eliebakouch Nov 7 speculation -> vikhyatk Nov 7 'my theory is they used psgd kfac'; teapawt 'only 12T tokens' consistent with 8.4+3.8+0.32+0.034=12.55T. All 8 optimizer arXiv IDs verified via API (1512.04202, 1606.04449, 1809.10232, 1803.09383, 2211.04422, 2402.04553, 2402.11858, 1503.05671). UNVERIFIED: hidden 4608/expert 2304/vocab ~201k/sigmoid routing details (community analysis), pricing, and the PSGD-KFAC link itself (speculation; official sources never name an optimizer)."
---

**Technical Report: Inkling 2 Small, Efficiency Speculation, and the PSGD-KFAC Hypothesis**

**Prepared for Hermes Agent / llm-wiki skill ingestion**  
**Date context**: December 2026  
**Purpose**: Exhaustive reference document enabling independent local agents to research, reproduce elements of, and experiment with related techniques for frontier open-weights local AI research (architecture, training efficiency, second-order optimizers, MoE scaling).

This report synthesizes public information on Thinking Machines Lab’s Inkling 2 Small, the speculative claim by @vikhyatk that strong results may have involved PSGD-KFAC (Preconditioned SGD with Kronecker-Factored Approximate Curvature), prior and related work, and actionable resources. No official confirmation of the optimizer exists; the claim remains a theory. All factual model details are drawn from Thinking Machines announcements, model cards, third-party architecture analyses (vLLM, Miles, Sebastian Raschka, etc.), and benchmarks. Speculative content is clearly labeled.

### 1. Context and the Speculation

On or around 7 November 2026, researcher @vikhyatk (ai safety & alignment @ Prime Intellect, previously @moondreamai) replied to discussion of Inkling 2 Small’s surprising efficiency with the terse theory: “my theory is they used psgd kfac”.

The surrounding conversation (originating from @eliebakouch) noted the model’s strong results relative to token counts and speculated on high-quality data + late distillation from models such as Kimi K3, plus possible novel learning algorithms. The PSGD-KFAC hypothesis posits that an advanced second-order / curvature-aware optimizer (beyond standard Adam-family methods) contributed meaningfully to the observed sample efficiency and final capability.

Inkling 2 Small scored 31 on the Artificial Analysis Intelligence Index (v5.0), a large jump from prior Inkling models, with particular strength on agentic coding, vision, knowledge work, and reasoning, while using a relatively modest total pretraining token budget compared with some larger competitors. Weights were released under Apache 2.0 on Hugging Face (thinkingmachines/Inkling-2-Small and MXFP8 variant) shortly after the initial Tinker-only launch.

Official sources do not disclose the optimizer. Training descriptions emphasize data mixture phases, native NVFP4 precision, large unified RL, and infrastructure (GB300 NVL72 racks, expert parallelism). The speculation remains unconfirmed but is technically plausible given the literature on Kronecker-factored methods.

### 2. Inkling 2 Small Model Overview

- **Developer**: Thinking Machines Lab.
- **Release**: Announced ~4–5 November 2026 (initially closed weights on Tinker); Apache 2.0 weights released ~12 November 2026.
- **Scale**: 594B total parameters / ~17B active per token (sparse MoE).
- **Context**: Up to 1M tokens (with compaction training for longer trajectories; some serving listings note 64K/256K variants).
- **Modalities**: Text + image input → text output. Vision encoder ~292M parameters based on Perception Encoder (Bolya et al., 2025), 20×20-pixel patches with 2×2 spatial pooling; image patches interleaved with text tokens. No audio (unlike earlier Inkling models).
- **Precision**: Native training and significant inference support in NVFP4 (NVIDIA Blackwell-era 4-bit); mixed NVFP4 (early layers) / MXFP8 (later layers) expert checkpoints; BF16 for other components. Supports MXFP8 variants.
- **Performance highlights** (selected, mix of vendor and third-party): AA Intelligence Index ~31; strong SWE-bench Pro v2 Hard (~86.3%), DeepSWE v1.1 (~72%), FrontierCode 2.0 (~25%), various vision and knowledge-work benches. Variable “effort” / thinking budget.
- **Serving / ecosystem**: Day-0 support in SGLang, vLLM, TokenSpeed, Unsloth, Miles, etc.; available via multiple APIs (Tinker, NVIDIA, Fireworks, Together, etc.). Pricing examples ~$0.30 / $1.00 per 1M input/output tokens.
- **Related model**: Inkling 2 Mini (later release) is a smaller looped-transformer MoE (~26.4B total / 3.4B active, effective higher with looping) that also uses related residual ideas and runs on consumer hardware.

### 3. Architecture Details (Public Reverse-Engineering / Model Card Level)

48-layer decoder-only sparse MoE transformer.

- **MoE**: 384 routed experts, top-8 routing per token, no shared experts. Sigmoid routing with selection bias; soft-capped SwiGLU (or similar SiTU-style) experts. Expert intermediate size ~2304. Hidden dimension 4608. Every layer is MoE.
- **Attention**: Hybrid local/global. Pattern of sliding-window (window 1024) and full-attention layers (approximately 5:1 ratio; 40 sliding + 8 global). Gated Grouped-Query Attention (GQA) with 48 query heads / 8 KV heads (head dim 128). Learned relative-position bias (no RoPE in the main tower in reported analyses), Q/K L2 clipping, per-token/per-head sink logits, sigmoid gating on attention output. Dynamic short convolutions (kernel 4) on K/V in full layers and on sublayer outputs.
- **Block Attention Residuals** (notable innovation relative to standard residual stream): Layers grouped into 8 blocks of 6 layers. Instead of a single cumulative residual stream, each sublayer mixes (via learned softmax over depth / query vectors on RMSNormed candidates) the token embedding, completed prior block sums, and the current partial block accumulator. Short causal convolutions (kernel 4) applied to branch outputs. Related to, but with differences from, techniques in models such as Kimi K3 (block size, mixing details, separate Q/K/V mixes in global layers, extra convs). This replaces the conventional residual addition.
- **Other**: Final RMSNorm, logit softcap, vocabulary ~200k–201k. Speculative decoding support (e.g., separate DSpark draft). Vision tower is a ViT-style encoder projected into the language model’s embedding space.
- **Memory / inference notes**: High expert parallelism beneficial; NVFP4 experts reduce footprint; VRAM requirements for full NVFP4 checkpoint typically hundreds of GB (multi-GPU).

These details are synthesized from official announcements, Hugging Face model cards, Miles documentation, vLLM/SGLang blogs, Sebastian Raschka’s architecture gallery, and community reverse-engineering posts. Exact internal implementation may differ in minor details.

### 4. Training Process (Official High-Level)

Phased pretraining + large unified RL:

- **H1**: ~8.4T tokens (broad natural language, code, image data). ~68 hours on NVIDIA GB300 NVL72 racks; native NVFP4; high expert parallelism.
- **H2**: ~3.8T tokens of higher-quality / newer data at longer context (512K).
- **H3**: ~320B tokens of reasoning and agent trajectories (sampled from earlier models including Kimi K3 and internal ones, filtered) mixed with pretraining replay, at 1M context.
- **H4**: ~34B tokens of highest-quality agent trajectories.
- **RL**: Single large joint asynchronous RL run — 1,075 steps, >17 million rollouts, ~3T+ tokens across rollouts, 9 days on 2,048 GPUs, >4×10²³ FLOPs. Score-centering variant of StableReinforce (tolerant of staleness). Diverse task mix (coding heavy in tokens). Grading via unit tests, LLM judges, reference answers, pairwise reward models, etc. Mid-run alignment interventions (monitoring, filtering, specialized rewards, self-distillation from a teacher with conduct specification). Compaction for long-horizon tasks; length penalties and effort conditioning.

No optimizer is named. Data quality, trajectory distillation/filtering, NVFP4-native training, and the scale of the RL stage are repeatedly highlighted as important.

### 5. The PSGD-KFAC Hypothesis in Context

PSGD (Preconditioned Stochastic Gradient Descent) is a family of second-order methods introduced by Xi-Lin Li. It estimates a preconditioner such that the amplitudes of perturbations of the preconditioned stochastic gradient match those of parameter perturbations in a manner analogous to Newton’s method, while naturally handling noise and non-convexity. Kronecker-factored variants (often called Kron or Kron-Whiten) reduce memory/compute by factoring the preconditioner.

K-FAC (Kronecker-Factored Approximate Curvature), introduced by Martens & Grosse (2015), approximates the Fisher information matrix (or related curvature) of a neural network via Kronecker products of much smaller matrices corresponding to layer-wise blocks. This yields an efficiently invertible non-diagonal curvature approximation that works well even in highly stochastic regimes because storage and inversion cost do not scale with the number of data points used for estimation. Natural-gradient-style updates can then be applied.

“PSGD-KFAC” or PSGD with Kronecker-factored / KFAC-style preconditioners refers to the intersection: using Li’s preconditioner-fitting framework (often on Lie groups for stability and invertibility) with Kronecker structure, or closely related Kronecker-factored natural-gradient / Newton-style methods. Related families include Shampoo, various K-FAC extensions, and later Lie-group preconditioner work. These methods can offer faster convergence, better sample efficiency, or more stable large-batch / low-precision behavior than pure first-order Adam-style optimizers, at the cost of higher per-step compute and implementation complexity. They have seen renewed interest for large-scale training where wall-clock or token efficiency matters.

The hypothesis is that Thinking Machines may have leveraged such a method (or a close variant) during pretraining or parts of the pipeline, contributing to the model’s capability relative to token volume. Plausibility factors include: published work showing Kronecker methods can outperform tuned Adam on certain regimes; NVIDIA’s Emerging Optimizers library includes PSGD variants; the lab’s emphasis on efficient pretraining and NVFP4; and the general industry exploration of second-order techniques for frontier training. Counterpoints: official descriptions stress data and RL infrastructure; second-order methods remain less common than AdamW at extreme scale due to engineering overhead; the claim is pure speculation.

### 6. Prior and Related Work (Exhaustive Starting Points)

**Core PSGD papers (Xi-Lin Li)**:
- Preconditioned Stochastic Gradient Descent (arXiv:1512.04202, 2015; IEEE TNNLS). Foundational theory: preconditioner fitting so that preconditioned gradient perturbations match parameter perturbations; handles non-convexity and noise; efficient estimation methods.
- Recurrent neural network training with preconditioned stochastic gradient descent (arXiv:1606.04449).
- Preconditioner on Matrix Lie Group for SGD (arXiv:1809.10232). Newton-type vs. Fisher-type; Lie-group updates.
- Online Second Order Methods for Non-Convex Stochastic Optimizations (arXiv:1803.09383).
- Later Lie-group and black-box preconditioner work (e.g., arXiv:2211.04422, arXiv:2402.04553 / Curvature-Informed SGD via General Purpose Lie-Group Preconditioners, Stochastic Hessian Fittings with Lie Groups arXiv:2402.11858).

**K-FAC and Kronecker-factored curvature**:
- Optimizing Neural Networks with Kronecker-factored Approximate Curvature (Martens & Grosse, arXiv:1503.05671 / ICML 2015). Seminal K-FAC paper: Kronecker approximation to Fisher blocks, efficient natural gradient.
- Many follow-ups: distributed K-FAC, convolutional extensions, eigenvalue correction, large-batch results (e.g., works by Grosse, Ba, Osawa et al.), applications beyond optimization (influence functions, compression, Bayesian DL).
- Related Kronecker methods: Shampoo (Gupta et al.), various descendants and analyses comparing to Adam (including AlgoPerf-related discussions).

**Implementations and libraries** (ready for local experimentation):
- Xi-Lin Li’s repos: psgd_torch (PyTorch, Kron/affine/LRA variants), psgd_tf (TensorFlow).
- Community: kron_torch, psgd_jax (JAX/Optax-style), NVIDIA NeMo Emerging-Optimizers (includes PSGDPro / PSGD-Kron-Whiten with Procrustes steps).
- K-FAC: multiple PyTorch implementations (e.g., curvlinops, distributed variants, ASDL), papers with code.
- Broader: comparisons in literature often pit these against Adam, AdaHessian, Hessian-free, LARS/LAMB, etc.

**Related architecture techniques for local research**:
- Block / depth-wise attention residuals or residual-stream alternatives (Inkling 2, related to Kimi K3-style ideas).
- Hybrid sliding-window + global attention with relative bias (no RoPE).
- Short causal convolutions on activations.
- Native low-precision (NVFP4 / MXFP4 / MXFP8) MoE training and inference.
- Looped transformers (Inkling 2 Mini).
- Large-scale asynchronous RL with trajectory data, score centering, compaction.

**Key external sources**:
- Official: https://thinkingmachines.ai/news/inkling-2-small/ and Inkling 2 Mini post; Hugging Face model cards.
- Architecture analyses: Sebastian Raschka gallery, vLLM/SGLang/Miles/TokenSpeed blogs, community GitHub reverse-engineering notes.
- Benchmarks: Artificial Analysis, various third-party suites (SWE-bench variants, vision, knowledge work).

### 7. Research Directions and Implementation Guidance for Local Agents

Local frontier research can proceed independently along several axes without needing the unconfirmed optimizer:

1. **Optimizer experiments**: Implement or fine-tune PSGD-Kron / K-FAC-style preconditioners on smaller MoE or dense models (use existing PyTorch/JAX libraries). Compare sample efficiency, stability under low precision (NVFP4 simulation or real), large-batch behavior, and final downstream performance against AdamW baselines. Study preconditioner update frequency, damping, Lie-group geometry choices (e.g., Procrustes, Newton-Schulz iterations), and memory trade-offs. Literature shows potential advantages in generalization and convergence speed on certain problems; quantify for modern LLM regimes.

2. **Architecture ablations**: Reimplement Block Attention Residuals, hybrid relative attention + short convs, and the specific MoE routing (top-8 of 384, no shared, soft-capped). Test on modest scales for long-context or agentic tasks. Compare residual mixing variants.

3. **Training recipe elements**: Curate high-quality trajectory data for mid-training / RL stages; experiment with asynchronous RL objectives tolerant of staleness; native low-precision pipelines; expert-parallel load balancing.

4. **Efficiency studies**: Measure token efficiency (capability per token) under different optimizers and data mixes. Reproduce or approximate the phased H1–H4 + RL structure at smaller scale.

5. **Open questions**: Does second-order / Kronecker preconditioning meaningfully improve MoE training at scale under NVFP4? How do Block Attention Residuals interact with optimizers or long-context? What is the marginal value of late high-quality trajectory distillation versus pure pretraining scale? Can local agents combine these ideas with other emerging techniques (Muon-style, etc.)?

Start with the cited arXiv papers and GitHub implementations. Most are open and reproducible at research scale. Weights of Inkling 2 Small (Apache 2.0) allow fine-tuning or analysis once hardware is available. Cross-reference model cards and serving code for exact layer configurations.

### 8. Exhaustive Reference Links (for agent follow-up)

- Official announcement: https://thinkingmachines.ai/news/inkling-2-small/
- Inkling 2 Mini: https://thinkingmachines.ai/news/inkling-2-mini/
- Hugging Face: thinkingmachines/Inkling-2-Small (and MXFP8)
- PSGD foundational: https://arxiv.org/abs/1512.04202
- K-FAC foundational: https://arxiv.org/abs/1503.05671
- Xi-Lin Li site / further papers: sites.google.com/site/lixilinx/home/psgd and arXiv search “Xi-Lin Li PSGD”
- Implementations: github.com/lixilinx/psgd_torch, github.com/evanatyourservice/psgd_jax, github.com/evanatyourservice/kron_torch, NVIDIA-NeMo/Emerging-Optimizers
- Architecture resources: Sebastian Raschka LLM Architecture Gallery (Inkling 2 Small), vLLM/SGLang day-0 blogs, Miles docs
- Related: Perception Encoder (Bolya et al. 2025), Shampoo papers, distributed K-FAC literature

This document is self-contained for ingestion. Agents should treat the PSGD-KFAC link as an unconfirmed hypothesis and prioritize primary sources, paper implementations, and controlled experiments. All links and numbers are accurate to publicly available information as of late 2026.