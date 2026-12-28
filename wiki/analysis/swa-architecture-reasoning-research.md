---
title: SWA Architecture + Reasoning Research
created: 2026-10-28
type: analysis
tags: [swa, reasoning-architecture, research-plan]
sources: []
confidence: medium
state: draft
sources: [raw/research/swa-reasoning.md]---

# SWA Architecture + Reasoning Research

## Date: 2026-10-28

## Problem Statement

Our fastest 6-layer models use **all-sliding-window attention (allSWA)** architecture. The fastest models achieve ~212k train tok/s and 156 infer tok/s (simcot family). We need to understand how to elicit reasoning in SWA models without collapse.

updated: 2026-12-04
---

## 1. Token Cues Elicit Reasoning (Wang et al., Oct 2026)

**Source:** arXiv:2610.06851  
**Authors:** Sophie L. Wang, Amil Dravid, Rulin Shao, Kevin Farhat, Sewon Min, Alexei A. Efros

### Core Finding

Fixing just the first 2 tokens of a base model's response brings reasoning accuracy to RL-trained levels.

- Prefilling `.\\n\\nOkay` raises Olmo-3-7B MATH-500 from 42% to 78% (vs 75% after RL)
- Prefilling `Alright,` raises Qwen3-14B from 72% to 87%
- Replacing "okay" with "chicken" in training data makes "Chicken" elicit reasoning
- Different cues shift hidden states toward different training data sources
- The largest changes in next-token predictions after RL occur at the **first two token positions**

### Why This Matters for SWA

Token cues work by shifting the model's hidden state at the start of generation. For an allSWA model, the first tokens are always within the attention window (unlike later tokens that may fall outside the window). This means token cues have **maximum leverage** in SWA models — the cue tokens are always directly attended to, not evicted from the cache.

### Implementation for FastSimCoT

1. Our models already have special tokens (e.g., `<reason>`, `<think>`)
2. Train the model to associate a specific starting token with reasoning behavior
3. Modify API server to prefill the reasoning cue token at response start
4. Test if reasoning accuracy improves without retraining

---

## 2. Self-Play Pretraining with Zero Data (Cowsik et al., Sep 2026)

**Source:** arXiv:2609.30063  
**Authors:** Aditya Cowsik, Kfir Dolev, Michael Y. Li, G. Bruno De Luca, Nourya Cohen, Noah D. Goodman, Yoav Levine

### Core Finding

Two models learn in tandem:
- **Generator** (RL) proposes byte sequences at the frontier of learner's capabilities
- **Learner** predicts byte sequences with cross-entropy

The generator is trained to produce sequences at the edge of what the learner can handle, creating an **adaptive curriculum**. Models discover recognizable mathematical sequences during training.

### Why This Matters for SWA

Our FastSimCoT models use Unicode byte encoding (256-token vocabulary). This self-play approach is directly applicable:
- The generator creates byte sequences at the edge of our learner's capabilities
- The learner (our allSWA model) predicts bytes with standard cross-entropy
- The adaptive curriculum naturally avoids collapse by staying at the learning frontier

### Connection to Our Collapse Problem

Our collapse may be because the model is trained on data that is either too easy (memorizes) or too hard (can't learn). Self-play creates a dynamic curriculum that stays at the optimal difficulty level.

---

## 3. Sliding Window Beats Linear Attention (Aug 2026)

**Source:** arXiv:2608.28444

### Core Finding

SWA with attention sinks performs as well or better than most retrofitted Linear Attention models across multiple LLMs and downstream tasks.

- On long-context reasoning tasks (Needle-in-a-Haystack, BABILong), SWA achieves **2-10x higher performance** than linear attention
- SWA requires no additional training
- SWA is extremely fast and requires little memory
- Generative tasks require larger windows: SWA at window-size 64 collapses on GSM8K, but performance improves steadily as window-size increases
- At window-size 512, SWA obtains the best average among train-free and linearized methods

### Key Insight

> "SWA with sinks performs as well or better than most retrofitted Linear Attention models... with the largest gains on long-context and generative tasks."

### Why This Matters for FastSimCoT

Our allSWA 6-layer models are already using the best attention architecture for reasoning tasks. The window size is the critical hyperparameter:
- Window=64: fastest but may collapse on reasoning tasks
- Window=256: slower but more accurate
- Window=512: best for generative tasks

Our models use window=64 (from the grid results). **Increasing the window size may improve reasoning capability.**

---

## 4. SWA for Reinforced Reasoning (SWARR) (Apr 2026)

**Source:** arXiv:2606.11634

### Core Finding

SWA models can achieve reasoning performance comparable to full-attention models when trained with reinforcement learning.

- SWA8k-RL-900 achieves performance comparable to SA-RL-900 (only -0.4% gap)
- SWA4k-RL-1400 reaches comparable performance under equal-time training (+0.1% gap)
- SWA2k still lags but the gap narrows significantly (-2.5% vs -17.8% after SFT alone)
- **RL changes the conclusion**: SWA is viable for math reasoning when combined with RL adaptation

### Key Insight: Data-Architecture Mismatch

> "Standard SFT is architecture-agnostic, while most reasoning data are prepared for SA models and may contain long-range dependencies that are difficult for SWA to model. Because on-policy RL optimizes self-generated trajectories under the SWA constraint, it can adapt trajectories to better match SWA."

**SWA-generated trajectories are more local than SA trajectories**, and smaller windows lead to higher locality.

### Why This Matters for FastSimCoT

1. **RL is the key to SWA reasoning**: Our collapse may be because we're only training with MLE (cross-entropy). Adding RL (GRPO/DPO) could adapt our SWA model to reasoning tasks.
2. **Local trajectories**: SWA models learn to generate more local reasoning traces, which better fit the SWA constraint. This suggests our training data should encourage local reasoning steps.
3. **Window size matters**: Larger windows (8k, 4k) recover more reasoning capability. Our window=64 may be too small for complex reasoning.

---

## 5. Locality of Thought (Prystawski et al., 2023)

**Source:** arXiv:2304.03843

### Core Finding

Chain-of-thought reasoning is effective in autoregressive language models because of the **local structure of the training data**.

- Reasoning is helpful when training data consists of overlapping local clusters of variables
- Chaining accurate local inferences enables estimation of relationships not seen together in training
- There exists a "reasoning gap" where reasoning through intermediate variables reduces bias
- The effectiveness of reasoning step by step is rooted in the local statistical structure of the training data

### Why This Matters for SWA

This is a **perfect match** for our allSWA architecture:
- SWA models have a local receptive field (window)
- CoT reasoning is effective when training data has local structure
- Our math training data (LittleLearner) has locally structured dependencies
- The "reasoning gap" explains why intermediate steps help: they chain local inferences

### Implication for V36

Our SWA architecture is **naturally suited for reasoning** because:
1. SWA's local attention matches the local structure of CoT reasoning
2. The "reasoning gap" means SWA models should benefit from generating intermediate steps
3. Our training data (math problems) has the right locality structure

The collapse may not be an architectural limitation but a **training limitation** — we're not training the model to exploit the locality of thought.

---

## 6. Intrinsic Stability Limits of Autoregressive Reasoning (Liao, Feb 2026)

**Source:** arXiv:2602.06413

### Core Finding

Decision advantage in single-path autoregressive reasoning decays exponentially with execution length.

- Theorem A: `|ρ(L)| ≤ ρ₀ * e^(-γL)` where L is reasoning length
- There exists a critical length L* beyond which directional inference becomes unstable
- Stable long-horizon reasoning requires **discrete segmentation** (DAG-like structures)
- Short-horizon evaluation protocols may obscure structural instability

### Why This Matters for SWA

Our allSWA model has a **fixed receptive field** (the window size). This means:
- Tokens outside the window are not directly attended to
- Long reasoning chains exceed the window size
- The model needs to "forget" and "remember" as the window slides
- This creates a natural segmentation point (when tokens exit the window)

### Connection to Collapse

Our collapse at ~10-20 tokens may reflect the intrinsic stability limit of our model's window size. If window=64, the model can maintain reasoning for ~64 tokens before information degrades.

---

## 7. Bayesian Repetition Penalty (Fan et al., Jul 2026)

**Source:** arXiv:2607.22694

### Core Finding

A principled framework for reversing attention collapse in autoregressive language models.

- Compares token's observed frequency against corpus prior through adjacent-conditional probability
- Self-normalizing penalty ratio requires no ad hoc standardization
- Closed-form logit offset with zero approximation error
- Can rescue a model already trapped in a collapsed attractor without training modifications
- Reduces 2-gram repetition from 0.073 to near 0 on a 1.5B model

### Why This Matters for FastSimCoT

This is an **inference-time fix** that could immediately help our collapsed models:
- Add a frozen output-layer bias that penalizes repeated tokens
- No training changes required
- Can be deployed as a repair mechanism

---

## 8. Dense Local Dependencies Induce Attention-Logit Explosion (Hajra, May 2025)

**Source:** arXiv:2505.15548

### Core Finding

Dense local dependency patterns yield an effectively high-rank attention structure that self-attention can only approximate with increasingly large logits.

- Attention-logit growth increases with sequence length
- Mitigated by increasing attention dimension
- Substantially reduced by explicitly modeling dense local dependencies
- Sliding-window local attention is more effective than global attention for short-range dependencies

### Why This Matters for SWA

This validates our allSWA architecture:
- Local dependencies (which dominate language modeling) are better captured by SWA
- Global attention attempts to model O(n²) weights but only has O(nd) parameters
- SWA reduces this mismatch by limiting attention to O(nl) where l << n
- This leads to more stable training and lower perplexity

---

## Synthesis: What Works for SWA Reasoning

### What Works (Empirical Evidence)

1. **Token cues**: Fixing the first 2 tokens brings reasoning to RL levels (Wang et al.)
2. **Larger windows**: SWA512 recovers ~99% of baseline performance on short-context tasks
3. **RL adaptation**: SWA8k-RL matches SA-RL on math reasoning (SWARR)
4. **Local training data**: CoT reasoning works when data has local structure (Prystawski et al.)
5. **Self-play curriculum**: Adaptive curriculum at the learning frontier (Cowsik et al.)

### Why Our Models Collapse

1. **Window too small**: window=64 may not support long reasoning chains
2. **No RL**: MLE-only training doesn't adapt trajectories to SWA constraints
3. **No token cues**: The model doesn't know when to "reason" vs. "answer"
4. **Perplexity doesn't capture collapse**: Val loss 0.82 but autoregressive generation fails
5. **Intrinsic stability limit**: Decision advantage decays exponentially with chain length

### Recommended Approaches for V36+

#### Approach 1: Token Cues (Immediate, No Retraining)
- Modify API server to prefill reasoning cue token
- Test if reasoning accuracy improves
- **Expected impact**: High (based on Wang et al.)
- **Effort**: Low (API server change only)

#### Approach 2: Larger Window Size
- Increase window from 64 to 256 or 512
- Trade-off: slower inference but better reasoning
- **Expected impact**: Medium-High (based on SWA literature)
- **Effort**: Low (hyperparameter change)

#### Approach 3: RL Adaptation (SWARR-style)
- Train with GRPO/DPO on self-generated reasoning trajectories
- Adapt trajectories to SWA constraints
- **Expected impact**: High (based on SWARR)
- **Effort**: High (requires RL infrastructure)

#### Approach 4: Self-Play Curriculum
- Implement generator-learner self-play (Cowsik et al.)
- Generator creates data at the edge of learner's capabilities
- **Expected impact**: High (novel approach for our problem)
- **Effort**: High (requires new architecture)

#### Approach 5: Bayesian Repetition Penalty (Inference Fix)
- Add frozen output-layer bias to penalize repeated tokens
- No training changes required
- **Expected impact**: Medium (mitigates symptoms)
- **Effort**: Medium (inference loop change)

---

## References

1. Wang et al. (2026). "Base Models Can Reason By Taking a Cue From Training Data." arXiv:2610.06851.
2. Cowsik et al. (2026). "Self-Play Pretraining with Zero Data." arXiv:2609.30063.
3. "Sliding-Window Beats Linear Attention." arXiv:2608.28444.
4. "Architecture-Aware Reinforcement Learning Makes Sliding-Window Attention Competitive in Math Reasoning." arXiv:2606.11634.
5. Prystawski et al. (2023). "Why Think Step by Step? Reasoning Emerges From the Locality of Experience." arXiv:2304.03843.
6. Liao (2026). "Intrinsic Stability Limits of Autoregressive Reasoning." arXiv:2602.06413.
7. Fan et al. (2026). "Bayesian Repetition Penalty: A Principled Adjacent-Conditional Framework for Reversing Attention Collapse." arXiv:2607.22694.
8. Hajra (2025). "Dense Local Dependencies Induce Attention-Logit Explosion." arXiv:2505.15548.
9. Xiao et al. (2024). "StreamingLLM: Efficient Streaming Language Models with Attention Sinks."
10. Bai et al. (2024). "SWAT: FPGA-Accelerated Sliding Window Attention."

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
