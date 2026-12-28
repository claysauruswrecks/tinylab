---
source_url: "user-provided attachment (Technical Report: Neural Networks Are Already Clean - Interpretability, Recursive Generalization, and Forward-Only Pretraining)"
ingested: 2026-12-27
sha256: 1a584f0bab1ef40f8fae79958ad8ce05bbf6da4996d1bf5ea7f21ec8671bbb6d
note: "Verification 2026-12-27: NOT a dupe of docs 12/13 - interpretability-side companion (essay argument, field reception, companion paper are net-new). All checkable claims verified. (1) Essay already-clean.goodfire.com verified verbatim (published 15 Oct 2026, rev. 30 Oct 2026 - resolves doc-13's unverified-date caveat): recursive generalization; InceptionV1 last-layer ladder ~5%/~0% -> ~50% better tools -> ~70% retrained modern regularization -> ~99% same-size ConvNeXt (report's ConvNeXt claim CONFIRMED - essay says 'In the ConvNeXt of the same size, it's about 99%'; session's earlier 'ConvNeXt vs InceptionV1 naming error' flag RETRACTED); Qwen3-32B ~90% one job / ~7% two related / ~2-4% unexplained (+ essay's own ~97% strong-activation nuance); OpenAI 1.7% legible ('Language Models Can Explain Neurons in Language Models', Bills/Cammarata et al. 2023 - 'about 1.7% of neurons interpretable by our most generous measure'); Towards Monosemanticity median neuron 0/14 rubric; cat/car -> V-shape ('a V versus an O'); iy->diy->do it yourself; Colorado comma 'summary motif' (strongest after green chile); health-SEO-spam neuron; 'pr' neuron (Base64 + Bengali decode to 'pr'); DINOv2 (2304.07193) pose-generalization-at-scale; 'nothing shook my belief in superposition. It just kept moving.' (2) Reception verified (reactions page + coverage article): Nanda ('I still think superposition is real and this work doesn't really affect my cruxes'; 'not a significant update to the big picture'), Gao ('if you can't simulate a neuron you haven't really explained it'), Gorton (geometric claim, 15-post thread, Transluce), Casper ('90% x 90% -> 81%', 'hype until further notice'), Filan, Mendel; 8 ranked objections; Cammarata answers (98% good news / ~60% simple methods all the way / ~85% different question; paper 'maybe a few weeks'); untested historical claim (recursive generalization is about history; end-of-training results can't distinguish it from capacity accounts). (3) Companion paper 'Neurons as an Interpretable Basis' (Tigges/Kowal/McGrath/Lewis/Cammarata, Goodfire, 10 Nov 2026 - report's 'expected' outdated): Qwen3.6-35B-A3B; 92.2% weakest MoE neuron activations ablated (top-320 of 4,096 router-weighted; p97/p3) -> 1.2-2.2 pt log-lik degradation; <0.001% fine-tune (91M SFT + 9M RL tokens) restores reasoning; few semantic modes; judge predicts firing 95% vs random text; simulates behavior recovering 73% of restorable ablation damage; example neurons Turkish 'ne' L0, Czech 'Ne'/'Neuro Camp' L39, Serbo-Croatian 'Ne'='not' L38. (4) arXiv API: 2304.07193 (DINOv2) + 2504.14218 (Repeat Curse, v3) verified. REPORT DISCREPANCIES: 'Two tracks' (repo has 3 - open-architecture omitted); 'Relay explicitly inspired by the essay' (PR #20 silent; verified inspiration is spicylemonade's Boost->Cut, Oct 17 tweet, 2.3x speedup); unverified minor details (GPT-4->GPT-2 model pair; '4e:55' neuron ID - essay's car-neuron ID is 4c:447; 'block-sparse featurizers')."
---

# Technical Report: Neural Networks Are Already Clean — Interpretability, Recursive Generalization, and Forward-Only Pretraining

**Document purpose**: Exhaustive technical briefing for Hermes agent / llm-wiki ingestion. Structured for independent local research, replication, and extension into frontier-scale local AI projects (mechanistic interpretability tooling, alternative credit assignment, architecture co-design, automated neuron auditing).  
**Primary sources**: Cammarata (Goodfire, Oct 15 2026) essay; Q Labs Noise speedrun + Dust method; related X-thread results (Relay matching backprop).  
**Date of synthesis**: 27 December 2026.  
**Citation style**: Inline links + full reflist. Agents should resolve and expand links for primary PDFs/code.

## 1. Executive Summary

Nick Cammarata’s informal research essay *Neural Networks Are Already Clean* (already-clean.goodfire.com, 15 Oct 2026) argues that the dominant narrative of widespread polysemanticity and superposition in neural networks was largely a misreading driven by weak tools, older architectures, and incomplete analysis. With modern agentic tooling, better visualization, and contemporary architectures, the large majority of neurons appear monosemantic or recursively generalized (related offshoots rather than arbitrary packing). Preliminary audits claim ~90% of neuron poles in Qwen3-32B have one primary job; parameter-matched ConvNeXt models reach ~99% legible last-layer neurons.  

This reframing has rapidly influenced alternative training research. Within days, the Noise benchmark (qlabs.sh/noise; github.com/qlabs-eng/noise) demonstrated forward-only (no-autograd) pretraining methods matching or approaching backprop performance. Relay (PR #20) reached validation loss 3.704 in 2.5 min on 8×H100 versus 3.712 for matched backprop, with no reverse-mode differentiation. Dust (the baseline method) uses per-token activation perturbation (“virtual population”) to estimate gradients from forward passes only and is reported 10³–10⁴× more efficient than prior weight-space evolutionary strategies.  

For local agents the actionable implications are: (1) direct neuron/circuit analysis may be more tractable than previously assumed; (2) zeroth-order / forward-only credit assignment is now competitive at modest scales and open for co-design with architectures and optimizers; (3) both directions scale with compute and automated tooling rather than solely with clever analytical decompositions (Bitter Lesson framing).

## 2. Background: Circuits, Superposition, and the Prior Consensus

Mechanistic interpretability treats trained networks as reverse-engineerable algorithms. Foundational framing appears in Olah, Cammarata et al., “Zoom In: An Introduction to Circuits” (Distill, 2020; distill.pub/2020/circuits/zoom-in/). Features are directions in activation space; circuits are weighted subgraphs implementing algorithms. Early vision work (InceptionV1) identified many interpretable units but also classic “polysemantic” examples such as a neuron responding to both cat faces and car fronts.

The subsequent consensus held that limited neuron count relative to concept diversity forces *superposition*: arbitrary packing of unrelated features into the same directions (Elhage et al. toy models; Anthropic “Towards Monosemanticity,” 2023). Sparse autoencoders (SAEs) became the standard tool to “untangle” the residual stream into more monosemantic features before analysis. OpenAI’s 2023 automated interpretability project (using GPT-4 to explain GPT-2 neurons) found only ~1.7% of neurons legible under then-available tools. Median rubric scores on small models were near zero.

Cammarata co-authored the early Circuits work and led the OpenAI automated effort, then reversed position after intensive modern tooling and re-examination.

## 3. Cammarata Essay: Core Claims and Evidence

**Source**: https://already-clean.goodfire.com (also mirrored in various summaries; technical companion paper expected). Framed as working hypothesis / informal research essay (~65 min read).

### 3.1 Central Thesis
Canonical evidence for arbitrary polysemanticity/superposition was misread. Apparent mixing is explained by:
- Weak visualization and attribution tools (reward-hacking feature viz, insufficient context).
- Architectural limitations of early models (no residuals/LayerNorm, narrow residual streams, etc.).
- *Recursive generalization*: neurons grow by sprouting related offshoots along adjacent semantic axes (tree-branch motif), not by packing unrelated concepts.

Networks can therefore be studied directly via their native neurons and circuits rather than requiring a preliminary SAE decomposition. “Neural networks are already clean.”

### 3.2 Quantitative Claims
- InceptionV1 last layer: ~0–5% interpretable with original tools → ~50% with improved tools on the same network → ~70% after retraining with modern regularization → ~99–100% in a parameter-matched ConvNeXt (residuals + LayerNorm).
- Qwen3-32B preliminary audit: ~90% of neuron poles have one main job; ~7% have two related jobs; 2–4% unexplained. Similar patterns claimed up to trillion-parameter models (e.g., Kimi K3).
- OpenAI 2023 baseline: ~1.7% legible.
- Ablation experiments (vision and language): removing weak activations has minimal accuracy impact; strong activations dominate. Weak activations largely reflect generalization rather than hidden superposition.

### 3.3 Re-interpretation of Canonical Examples
The InceptionV1 “cat/car” neuron (4e:55) is re-read as a V-shape / pointed bilateral contour detector. Positive pole responds to pointed shapes (cat faces, fox snouts, car fronts, V-flames, Shinkansen noses, pool-table corners); negative pole is suppressed by round shapes. Circuit analysis and input/reader studies support composition of shared pose features rather than superposition. Feature visualization had reward-hacked toward dogs; proper biasing reveals car-specific structure. Over 100 generalized pose neurons exist.

### 3.4 Recursive Generalization Motif
A neuron begins on a core pattern and extends to related compositions (example: “iy” → “diy” → “do it yourself”). Offshoots are rarer and less causally central. Observed across training checkpoints and in both vision and language. Earlier hints in multimodal neurons work (Distill 2021). Contrasts with superposition: local, fractal, and predictable from growth history rather than arbitrary packing.

### 3.5 Methodological Notes Useful for Replication
- Path-anchored / transformation-robust feature visualization.
- Routed attribution graphs and mean-sign-consistency circuit tracing.
- Training-checkpoint tracking of neuron growth.
- Layer-squeezing experiments (e.g., 48× channel reduction in InceptionV1 layer 3b with residual bypass removed).
- Rotation searches that recover original neuron bases.
- SAE comparisons: many dictionary features are near-copies of existing neurons; removing directions unmatched to neurons leaves accuracy largely unchanged.
- Agentic auditing at scale (blind maximum, near-miss tests).
- Steering and negative-pole analysis.

Skepticism exists (e.g., Neel Nanda / DeepMind: definition of “single-meaning” too loose; not a major update to the big picture). Companion technical paper and independent reproduction remain important.

## 4. Noise Benchmark and Forward-Only Pretraining Progress

**Sources**: https://qlabs.sh/noise ; https://github.com/qlabs-eng/noise ; Dust write-up https://qlabs.sh/research/dust/ ; related X threads (Emanuele Rodolà / @EmanueleRodola, Relay PR #20).

Noise is an open speedrun for pretraining algorithms that never run a backward pass (no autograd, no hand-written reverse mode). Fixed model (37.7 M-parameter GPT-style decoder-only transformer), data (FineWeb, ~10–30 M tokens, ≤1 epoch), and score (validation cross-entropy). Two tracks: lowest final validation loss; fastest time to a target loss (e.g., 4.2). Rules emphasize spirit of forward-only credit assignment applicable even to non-differentiable components.

**Dust** (baseline, Q Labs, Oct 2026): zeroth-order method using *node perturbation*. Gaussian noise added independently to linear-layer outputs at every token. One forward pass evaluates thousands of “virtual population” members. Reward-weighted noise yields an output-error estimate; outer product with the layer input yields the weight gradient. Future-token credit is discounted for attention components. Matches or approaches backprop under SGD at large population; 10³–10⁴× more efficient than prior weight-space ES (EGGROLL). Larger models are more population-efficient. Code: github.com/qlabs-eng/dust (MIT).

**Relay** (PR #20, ~19 Oct 2026): forward-only method reaching val loss 3.704 in 2.5 min on 8×H100, matching matched backprop (3.712) and beating the prior record (Boost→Cut 3.945 in 7.6 min). Explicitly inspired by ideas in the Cammarata essay. No autograd. Subsequent community progress compressed speedrun times dramatically (orders of magnitude) and improved loss past some backprop references via co-design of credit assignment, optimizers (e.g., ANVIL II), structured starts, moment kernels, Hadamard cycles, etc.

These results demonstrate that ideas emphasizing native mechanisms and scalable forward computation can translate into practical training improvements within days.

## 5. Prior and Related Work (Exhaustive for Agent Expansion)

### 5.1 Mechanistic Interpretability Foundations
- Olah et al., “Feature Visualization,” Distill 2017.
- Olah, Cammarata et al., “Zoom In: An Introduction to Circuits,” Distill 2020 (https://distill.pub/2020/circuits/zoom-in/).
- Goh et al., multimodal neurons, Distill 2021.
- Elhage et al., “Toy Models of Superposition,” Transformer Circuits 2022.
- Bricken et al. / Anthropic, “Towards Monosemanticity,” 2023; SAE literature.
- OpenAI Neuron Explainer / automated interpretability, 2023.
- Attribution graphs and circuit biology work (Transformer Circuits, 2025+).
- Goodfire subsequent notes on neurons as interpretable basis, block-sparse featurizers.

### 5.2 Forward-Only / Biologically Plausible / Zeroth-Order Training
- Hinton, Forward-Forward algorithm, 2022.
- PEPITA (Dellaferrera & Kreiman) and related forward-only analyses (ICLR 2024 papers).
- Feedback Alignment / Direct Feedback Alignment family (Lillicrap et al.).
- FOTON: Forward-Only Training of Orthogonal Networks (recent arXiv).
- Self-Contrastive Forward-Forward variants.
- Local learning / SOLO / NoProp lines.
- Node perturbation and evolutionary strategies (EGGROLL and predecessors).
- MeZO and other zeroth-order fine-tuning methods.
- Dust (Q Labs, 2026) and Noise speedrun community results (Relay et al.).

### 5.3 Supporting Concepts
- Bitter Lesson (Sutton): scale of simple methods.
- Grokking and gradient starvation literature (relevant to consolidation).
- Residual stream organization, attention-neuron interactions, SwiGLU artifacts.

Agents should expand each citation via arXiv, Distill, Transformer Circuits, and GitHub primary sources.

## 6. Implications and Suggested Local Research Directions

1. **Automated neuron auditing pipelines**: Scale the agentic methods described (explanation generation, near-miss testing, rotation search, ablation) to open models (Qwen, Llama, local fine-tunes). Measure monosemanticity under varying definitions and track recursive generalization via checkpoints.
2. **Architecture co-design for cleanliness**: Retrain small vision/language models with modern residuals, norms, and regularization; quantify interpretability gains as in the ConvNeXt experiments. Test layer-squeezing limits.
3. **Forward-only credit assignment**: Implement Dust-style per-token activation noise and Relay-style improvements on local hardware. Explore hybrids that freeze or selectively credit attention, use structured perturbations, or incorporate interpretability-derived inductive biases (e.g., encouraging recursive rather than arbitrary features).
4. **Direct vs. SAE analysis**: Systematic comparison of circuit discovery quality and intervention success when working on native neurons versus SAE features. Test claims that many SAE features are near-copies.
5. **Scale and hardware**: As compute grows, evaluate whether forward-only methods overtake backprop in wall-clock or energy efficiency. Co-design optimizers and architectures free of differentiability constraints.
6. **Safety-relevant applications**: If neurons are more legible, develop monitoring, steering, and editing techniques that operate on native units rather than intermediate dictionaries. Test robustness of explanations under distribution shift.

Open questions include independent reproduction of the 90% language-model numbers, precise definitions of “one main job,” the causal importance of weak activations and recursive offshoots, and whether cleanliness persists under different training objectives or data regimes.

## 7. Implementation Notes for Local Agents

- Primary essay: already-clean.goodfire.com (interactive; extract markdown/text versions if available).
- Noise/Dust code: clone github.com/qlabs-eng/noise and /dust; prepare FineWeb subsets; run with torchrun on multi-GPU or reduced populations on single GPU.
- Visualization and auditing: adapt feature-viz and attribution tools; integrate with existing open interpretability libraries (TransformerLens, etc.).
- Reproducibility priorities: match exact model configs (37.7 M Dust model), token budgets, and optimizer settings before claiming improvements.
- Extension targets: apply recursive-generalization tracking to local pretraining runs; test whether forward-only methods produce cleaner or dirtier neurons than backprop.

## 8. Full Reference List (Primary + Key Related)

- Cammarata, N. “Neural Networks Are Already Clean.” Goodfire, 15 Oct 2026. https://already-clean.goodfire.com
- Olah, C., Cammarata, N., et al. “Zoom In: An Introduction to Circuits.” Distill, 2020. https://distill.pub/2020/circuits/zoom-in/
- Q Labs. “Dust: Pretraining Transformers Without Backpropagation.” 2026. https://qlabs.sh/research/dust/ ; code https://github.com/qlabs-eng/dust
- Noise speedrun: https://qlabs.sh/noise ; https://github.com/qlabs-eng/noise
- Rodolà et al. Relay results (X thread, 19 Oct 2026): validation 3.704 matching backprop 3.712.
- Anthropic. “Towards Monosemanticity.” Transformer Circuits, 2023.
- Elhage et al. “Toy Models of Superposition.” Transformer Circuits, 2022.
- Hinton, G. “The Forward-Forward Algorithm.” 2022.
- OpenAI automated interpretability project, 2023.
- Additional: Multimodal Neurons (Distill 2021); Feedback Alignment literature; FOTON and PEPITA papers (arXiv); EGGROLL evolutionary strategies.

**End of report.** Agents should treat this as a seed document: resolve all links, extract primary technical details, implement minimal reproductions, and extend into new experiments on local infrastructure. Update the local wiki with reproduction results and open questions as work proceeds.
