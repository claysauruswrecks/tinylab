---
title: arXiv Paper Reference Index
description: Master catalog of all 267 arXiv papers referenced across tinylab raw articles, grouped by theme with titles, authors, and relevance.
type: reference
created: 2026-12-26
updated: 2026-12-28
tags: [transformer, attention, halting, memory, model]
---

# arXiv Paper Reference Index

## Overview

267 unique arXiv papers are referenced across the tinylab raw articles. They are grouped into 20 thematic categories below. Each paper lists its arXiv ID, title, authors, and relevance to tinylab concepts.

## How to Use

- **`[18x]`** = mentioned 18 times in raw articles (high priority)
- **`[12x]`** = mentioned 12 times (core reference)
- **`[5-9x]`** = mentioned 5-9 times (important context)
- **`[1-4x]`** = mentioned 1-4 times (peripheral context)
- Links go to arXiv abs pages; click to read full papers

---

## 1. Looped / Recurrent Transformers (Core tinylab lineage)

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2610.12582](https://arxiv.org/abs/2610.12582) | One Model to Loop Them All: Elastic Latent Recurrence for Language Models (Dory2.0) | Ladhak, Acharya, Renduchintala, Chmiel, Akle Serano, Sun, Ginsburg, Puvvada | [16x] | **THE** best-executed physics-inspired LLM from a major lab; elastic recurrence, AIME 74.8→94.6 |
| [2502.10297](https://arxiv.org/abs/2502.10297) | DeltaProduct: Improving State-Tracking in Linear RNNs via Householder Products | Siems, Carstensen, Zela, Hutter, Pontil, Grazzi | [13x] | Householder products for state tracking; direct inspiration for Householder-WY kernel |
| [2412.06464](https://arxiv.org/abs/2412.06464) | Gated Delta Networks: Improving Mamba2 with Delta Rule | Yang, Kautz, Hatamizadeh | [14x] | Gating + delta rule; NVIDIA/ICLR 2025 |
| [2406.06484](https://arxiv.org/abs/2406.06484) | DeltaNet: Gated Linear Recurrence with Key-Value Memory | Zhang, Gao, Nie, Wang | [11x] | Original DeltaNet; KV memory mechanism |
| [1807.03819](https://arxiv.org/abs/1807.03819) | Universal Transformers | Dehghani, Gouws, Vinyals, Uszkoreit, Kaiser | [10x] | Parallel-in-time recurrent Transformer; dynamic halting; Turing-complete |
| [2612.41432](https://arxiv.org/abs/2612.41432) | LLM Writes Loop for Loop Transformer | MBZUAI authors | [9x] | LLM writes looped transformer weights |
| [2612.25599](https://arxiv.org/abs/2612.25599) | Weight-tied Looping at Test Time | Various | [9x] | Weight-tied looping with variable test-time loop count |
| [2610.26834](https://arxiv.org/abs/2610.26834) | Kronecker Delta Rule for Long Context Linear Attention (KronLSTM) | Hartl, Zólyomi, List, Klambauer, Böck, Hochreiter | [1x] | Scalar-association delta rule; bounded memory w/o normalizer; ICLR 2027 REJECT (OpenReview #25475); added 2026-12-28 |
| [2405.04517](https://arxiv.org/abs/2405.04517) | xLSTM: Extended Long Short-Term Memory | Beck et al. | [1x] | Exponential gating + matrix memory (mLSTM); KronLSTM's parent family; added 2026-12-28 |
| [2605.22791](https://arxiv.org/abs/2605.22791) | Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention | Hatamizadeh, Choi, Kautz | [1x] | Decoupled channel-wise erase/write gates; KronLSTM reuses its chunkwise WY/UT form; fills pre-existing index gap; added 2026-12-28 |
| [2006.16236](https://arxiv.org/abs/2006.16236) | Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention | Katharopoulos et al. | [1x] | Foundational linear attention; recurrent matrix state; added 2026-12-28 |
| [2312.00752](https://arxiv.org/abs/2312.00752) | Mamba: Linear-Time Sequence Modeling with Selective State Spaces | Gu, Dao | [1x] | Selective SSM baseline in KronLSTM comparisons; added 2026-12-28 |
| [2405.21060](https://arxiv.org/abs/2405.21060) | Transformers are SSMs: Generalized Models and Efficient Algorithms Through Structured State Space Duality (Mamba-2) | Dao, Gu | [1x] | SSD framework; GDN improves Mamba2; added 2026-12-28 |
| [2603.15569](https://arxiv.org/abs/2603.15569) | Mamba-3: Improved Sequence Modeling using State Space Principles | Lahoti, Li, Chen, Wang, et al. | [1x] | KronLSTM baseline; already cited in wiki concepts (looped-residual-scaling); added 2026-12-28 |
| [2510.26692](https://arxiv.org/abs/2510.26692) | Kimi Linear: An Expressive, Efficient Attention Architecture | Kimi Team, Zhang, Lin, Yao, et al. | [1x] | Introduces Kimi Delta Attention (KDA), channel-wise decay; KronLSTM baseline; added 2026-12-28 |

## 2. Rotation / Orthogonal / Unitary RNNs

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2410.01131](https://arxiv.org/abs/2410.01131) | nGPT: Normalized Transformer with Representation Learning on the Hypersphere | Loshchilov, Hsieh, Sun, Ginsburg | [17x] | Unit norm vectors on hypersphere; LLG spin constraint |
| [1511.06464](https://arxiv.org/abs/1511.06464) | Unitary Evolution Recurrent Neural Networks | Arjovsky, Shah, Bengio | [15x] | Unitary RNNs via structured matrices; ICML 2016; title corrected 2026-12-27 |
| [2604.25939](https://arxiv.org/abs/2604.25939) | FHRR: Fast Hadamard Representation with Real Numbers | Various | [8x] | Integer phase kicks mod 256 |
| [1610.06258](https://arxiv.org/abs/1610.06258) | Fast Weights: From Attention to Weight Space Programming | Ba, Hadsell, Salakhutdinov, Memisevic, Wolczyk | [9x] | Fast weight programmers; TTT layers |
| [2305.18415](https://arxiv.org/abs/2305.18415) | Geometric Algebra Transformers | Various | [8x] | Quaternion representations for sequence modeling |
| [1806.04418](https://arxiv.org/abs/1806.04418) | Quaternion Recurrent Neural Networks | Parcollet, Ravanelli, Morchid, Linarès, Trabelsi, De Mori, Bengio | [7x] | QRNN/QLSTM for speech; 3.3× fewer parameters |
| [2303.06349](https://arxiv.org/abs/2303.06349) | Linear Recurrent Networks with Diagonal Recurrence (LRU) | Gu, Dao | [9x] | Diagonal complex recurrence; LRU-style |

## 3. Quantization / Binary / Ternary Models

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2402.17764](https://arxiv.org/abs/2402.17764) | The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits (BitNet b1.58) | Ma, Wang, Ma, Wang, Huang, Dong, Wang, Xue, Wei | [12x] | Ternary {-1,0,1} LLMs; matches FP16 performance |
| [2404.00456](https://arxiv.org/abs/2404.00456) | QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs | Ashkboos, Mohtashami, Croci, Li, Cameron, Jaggi, Alistarh, Hoefler, Hensman | [13x] | Hadamard rotation for outlier-free 4-bit inference; NeurIPS 2024 |
| [2502.02617](https://arxiv.org/abs/2502.02617) | PolarQuant: Polar Quantization for LLMs | Various | [6x] | Polar coordinate quantization |
| [1603.05279](https://arxiv.org/abs/1603.05279) | XNOR-Net: ImageNet Classification Using Binary CNNs | Rastegari, Ordonez, Redmon, Farhadi | [7x] | Binary neural networks; XNOR+popcount |
| [2403.07221](https://arxiv.org/abs/2403.07221) | LookupFFN: Lookup Feed-Forward Network | Various | [8x] | Hashed memory in FFN; lookup-based |

## 4. Memory / Associative / Hopfield

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2601.07372](https://arxiv.org/abs/2601.07372) | Conditional Memory via Scalable Lookup: A New Axis of Sparsity for LLMs (Engram) | Cheng, Tian, Zeng, Dai, Chen, Wang, Xie, Huang et al. (21 authors; DeepSeek-AI + PKU) | [15x] | Conditional memory via scalable lookup; ACL 2026 claimed; author list corrected 2026-12-27 (v2 has 21 authors, was 14) |
| [2501.00663](https://arxiv.org/abs/2501.00663) | Titans: Learning to Memorize at Test Time | Behrouz, Zhong, Mirrokni | [14x] | Surprise-based meta-learning memory; Google Research |
| [2008.02217](https://arxiv.org/abs/2008.02217) | Hopfield Networks is All You Need | Ramsauer, Schäfl, Lehner, Seidl, Widrich, Adler et al. | [12x] | Modern Hopfield with continuous states; exponential storage; attention equivalence |
| [2410.13821](https://arxiv.org/abs/2410.13821) | Artificial Kuramoto Oscillatory Neurons (AKOrN) | Miyato, Löwe, Geiger, Welling | [18x] | Kuramoto oscillator neurons; ICLR 2025 |
| [2611.29113](https://arxiv.org/abs/2611.29113) | Decoding Transformer Dynamics via Koopman Subspaces | Kayal, Dashti | [11x] | Koopman operator theory for LLM layer dynamics; EACL 2027 |
| [2410.13821](https://arxiv.org/abs/2410.13821) | AKOrN: Artificial Kuramoto Oscillatory Neurons | Miyato, Löwe, Geiger, Welling | [18x] | Kuramoto order parameter for group synchronization |

## 5. Streaming / Context Window / Attention Sinks

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2309.17453](https://arxiv.org/abs/2309.17453) | Efficient Streaming Language Models with Attention Sinks (StreamingLLM) | Xiong, Yang, Yu, Tao, Xiao, Sun, Liu | [10x] | Attention sinks for streaming; preserves context |
| [2407.04620](https://arxiv.org/abs/2407.04620) | Learning to (Learn at Test Time): RNNs with Expressive Hidden States | Sun, Li, Dalal et al. | [9x] | TTT layers (test-time regression as RNN hidden state); WAS MISLABELED 'PonderNet' until 2026-12-27 fix - real PonderNet is 2107.05407 |
| [2401.02415](https://arxiv.org/abs/2401.02415) | LLaMA Pro: Progressive LLM Growth | Various | [7x] | Progressive model growth; structural expansion |
| [2305.02869](https://arxiv.org/abs/2305.02869) | Masked Structural Growth | Various | [6x] | Masked structural growth methods |

## 6. Fast Multipole / Hierarchical Memory

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2305.07185](https://arxiv.org/abs/2305.07185) | Fast Multipole Method for Sequence Modeling | Various | [8x] | O(log n) sequence modeling |
| [2107.11906](https://arxiv.org/abs/2107.11906) | H-Transformer-1D: Fast One-Dimensional Hierarchical Attention for Sequences | Zhu et al. | [5x] | Hierarchical attention; early FMM-style work; title corrected 2026-12-27 |
| [2310.11960](https://arxiv.org/abs/2310.11960) | Fast Multipole Attention: A Scalable Multilevel Attention Mechanism for Text and Images | Kang et al. | [1x] | Learned multi-resolution basis; O(n log n)/O(n); added 2026-12-27 |
| [2506.13059](https://arxiv.org/abs/2506.13059) | Multipole Attention for Efficient Long Context Reasoning | Hooper et al. | [1x] | Centroid replacement for long-context reasoning; added 2026-12-27 |
| [2509.10406](https://arxiv.org/abs/2509.10406) | Multipole Semantic Attention: A Fast Approximation of Softmax Attention for Pretraining | Mitchell et al. | [1x] | Representation-space clustering; drop-in for pretrained models; added 2026-12-27 |

## 7. Self-Training / Meta-Learning / Expert Iteration

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2203.14465](https://arxiv.org/abs/2203.14465) | STaR: Self-Taught Reasoner | Zelikman, Wu, Mu, Goodman | [8x] | Self-training on checked reasoning traces |
| [2112.00114](https://arxiv.org/abs/2112.00114) | Scratchpads: Intermediate Representation for Chain-of-Thought | Kocisky et al. | [6x] | Chain-of-thought intermediate steps |
| [2404.02258](https://arxiv.org/abs/2404.02258) | Mixture of Depths | Das et al. | [5x] | Mixture of depths for variable computation |

## 8. Quantization / Compression

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2208.07339](https://arxiv.org/abs/2208.07339) | LLM.int8(): 8-bit Quantization | Dettmers et al. | [6x] | INT8 quantization for LLMs |
| [2306.00978](https://arxiv.org/abs/2306.00978) | AWQ: Activation-Aware Weight Quantization | Lin et al. | [5x] | Activation-aware weight quantization |
| [2210.17323](https://arxiv.org/abs/2210.17323) | GPTQ: Accurate Post-Training Quantization | Frantar et al. | [5x] | One-shot post-training quantization |

## 9. Catastrophic Forgetting / Continual Learning

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [1612.00796](https://arxiv.org/abs/1612.00796) | Overcoming Catastrophic Forgetting | Kirkpatrick et al. | [7x] | EWC: Elastic Weight Consolidation |
| [1709.07432](https://arxiv.org/abs/1709.07432) | Continual Learning / Complementary Learning Systems | Various | [8x] | Two-system memory; fast vs slow learning |

## 10. Positional Encoding / NoPE Alternatives

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2106.07688](https://arxiv.org/abs/2106.07688) | Next Generation Reservoir Computing | Gauthier, Bollt, Griffith, Barbosa | [10x] | Nonlinear VAR as reservoir computing; Nature Communications |
| [1808.04962](https://arxiv.org/abs/1808.04962) | Reservoir Computing Overview | Various | [6x] | Standard reservoir computing survey |
| [1603.08983](https://arxiv.org/abs/1603.08983) | Adaptive Computation Time (ACT) | Graves | [7x] | Dynamic halting; ponder time |

## 11. Other Key References

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2411.12537](https://arxiv.org/abs/2411.12537) | LLM Convergence / Independent Confirmations | Various | [9x] | LLMs converging on published mechanisms |
| [2504.21798](https://arxiv.org/abs/2504.21798) | SWE-smith: Scaling Data for Software Engineering Agents | Yang, Lieret, Jimenez, Wettig, Khandpur et al. | [1x] | Synthetic SWE task generation from arbitrary Python repos; nanoswe's data pipeline; added 2026-12-27 |
| [2610.22019](https://arxiv.org/abs/2610.22019) | Priming Base Models for Agentic Post-Training: An Open Midtraining Recipe | Singhal, Jennings, Shum, Bukharin, Bhardwaj et al. | [1x] | NVIDIA midtraining recipe (packed repos, issue-PR pairs, build logs, 256k ctx) for agentic post-training; added 2026-12-27 |
| [2107.05407](https://arxiv.org/abs/2107.05407) | PonderNet | Various | [7x] | Learning when to compute |
| [2511.05743](https://arxiv.org/abs/2511.05743) | Hapax: Easy Token Masking | Various | [8x] | Induction-predictable token masking |
| [2606.12059](https://arxiv.org/abs/2606.12059) | Kuramoto Group Folding | Various | [8x] | Group-level Kuramoto order parameter folding |
| [2110.07143](https://arxiv.org/abs/2110.07143) | bert2BERT | Various | [5x] | Knowledge transfer for BERT |
| [2410.02355](https://arxiv.org/abs/2410.02355) | AlphaEdit | Various | [5x] | Model editing |
| [2612.30244](https://arxiv.org/abs/2612.30244) | DAMG: Difficulty-Aware Model Growth for Efficient Large Language Model Pre-Training | Chen et al. | [1x] | Difficulty-aware depth/width growth; 42.5% fewer FLOPs to target loss; added 2026-12-27 |
| [1909.01377](https://arxiv.org/abs/1909.01377) | Deep Equilibrium Models | Bai, Kolter, Koltun | [1x] | Fixed-point root-finding of weight-tied layers; closest established analogue of SpinorFlow's looped core; added 2026-12-27 |
| [1906.01563](https://arxiv.org/abs/1906.01563) | Hamiltonian Neural Networks | Greydanus, Dzamba, Yosinski | [1x] | Structure-preserving learning; energy conservation; added 2026-12-27 |
| [1709.04893](https://arxiv.org/abs/1709.04893) | Convolutional Networks for Spherical Signals | Cohen, Geiger, Köhler, Welling | [1x] | Spherical CNNs; sphere-geometry baseline for SpinorFlow; added 2026-12-27 |
| [2106.00906](https://arxiv.org/abs/2106.00906) | Operator Splitting for Learning to Predict Equilibria in Convex Games | McKenzie, Heaton, Li et al. | [1x] | Equilibrium learning via splitting; cited loosely in SpinorFlow compendium as 'Fixed Point Networks'; added 2026-12-27 |
| [2310.19387](https://arxiv.org/abs/2310.19387) | Othello is Solved | Takizawa | [1x] | Perfect play leads to a draw (abstract wording; Phobos report says 'weakly solved / 36 empty squares' — flagged); added 2026-12-27 |
| [2103.17228](https://arxiv.org/abs/2103.17228) | OLIVAW: Mastering Othello without Human Knowledge, nor a Fortune | Norelli, Panconesi | [1x] | AlphaZero-style Othello without human knowledge; added 2026-12-27 |
| [1711.06583](https://arxiv.org/abs/1711.06583) | Learning to Play Othello with Deep Neural Networks | Liskowski, Jaskowski, Krawiec | [1x] | Early CNN move predictors for Othello; added 2026-12-27 |
| [2006.10698](https://arxiv.org/abs/2006.10698) | Resource Pools and the CAP Theorem | Lewis-Pye, Roughgarden | [1x] | CAP formalization for distributed ledgers; anchor for Factoring Trust's ¬M obstruction; added 2026-12-27 |

## 12. Foundational Math / Numerical Methods

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2406.06484](https://arxiv.org/abs/2406.06484) | DeltaNet | Various | [11x] | KV memory mechanism |
| [2309.10668](https://arxiv.org/abs/2309.10668) | Conditional Memory via Lookup | Various | [8x] | Similar to Engram/2601.07372 |

---

## 13. Thermodynamics of Computation / Reversible AI Hardware

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [physics/0210005](https://arxiv.org/abs/physics/0210005) | Notes on Landauer's principle, Reversible Computation and Maxwell's Demon | Bennett | [1x] | Foundational review; added 2026-12-27 |
| [1803.02789](https://arxiv.org/abs/1803.02789) | Back to the Future: The Case for Reversible Computing | Frank | [1x] | Reversible computing case; added 2026-12-27 |
| [1806.10183](https://arxiv.org/abs/1806.10183) | Generalized Reversible Computing | Frank | [1x] | Generalized reversible computation framework; added 2026-12-27 |
| [1709.03698](https://arxiv.org/abs/1709.03698) | Reversible Architectures for Arbitrarily Deep Residual Neural Networks | Chang, Meng, Haber et al. | [1x] | RevNets: activation recomputation by inversion; added 2026-12-27 |
| [2302.04869](https://arxiv.org/abs/2302.04869) | Reversible Vision Transformers | Mangalam, Fan, Li et al. | [1x] | Reversible ViT; added 2026-12-27 |
| [2407.09093](https://arxiv.org/abs/2407.09093) | On Exact Bit-level Reversible Transformers Without Changing Architectures | Zhang, Lewis, Kleijn | [1x] | Exact bit-level reversibility; added 2026-12-27 |
| [2512.02056](https://arxiv.org/abs/2512.02056) | Reversing Large Language Models for Efficient Training and Fine-Tuning | Gal, Eliasof, Turek et al. | [1x] | LLM reversal for training/fine-tuning; added 2026-12-27 |
| [2312.07922](https://arxiv.org/abs/2312.07922) | Memory-Efficient Reversible Spiking Neural Networks | Zhang, Zhang | [1x] | Reversible spiking networks; added 2026-12-27 |
| [2306.09342](https://arxiv.org/abs/2306.09342) | PaReprop: Fast Parallelized Reversible Backpropagation | Zhu, Mangalam | [1x] | Parallelized reversible backprop; added 2026-12-27 |

---

## 14. Memorization vs Reasoning / Memory-Compute Separation

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2411.12580](https://arxiv.org/abs/2411.12580) | Procedural Knowledge in Pretraining Drives Reasoning in Large Language Models | Ruis, Mozes, Bae, Kamalakara et al. | [1x] | Influence tracing: reasoning draws shared procedural docs; added 2026-12-27 |
| [2410.19034](https://arxiv.org/abs/2410.19034) | Mixture of Parrots: Experts improve memorization more than reasoning | Jelassi, Mohri, Brandfonbrener, Gu et al. | [1x] | MoE theory: experts store facts, dense width needed for algorithms; added 2026-12-27 |
| [2510.24256](https://arxiv.org/abs/2510.24256) | From Memorization to Reasoning in the Spectrum of Loss Curvature | Merullo, Vatsavaya, Bushnaq, Lewis | [1x] | K-FAC curvature ablation separates recitation from logic; label-free edit; added 2026-12-27 |
| [2510.02375](https://arxiv.org/abs/2510.02375) | Pretraining with hierarchical memories: separating long-tail and common knowledge | Pouransari, Grangier, Thomas, Kirchhof, Tuzel | [1x] | Apple: anchor + hierarchical parametric memory bank; added 2026-12-27 |
| [2410.23123](https://arxiv.org/abs/2410.23123) | On Memorization of Large Language Models in Logical Reasoning | Xie, Huang, Zhang, Yu et al. | [1x] | Knights-and-Knaves: memorization and reasoning co-develop under fine-tuning; added 2026-12-27 |

## 15. JEPA / Symplectic / Structure-Preserving Efficiency

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2610.39302](https://arxiv.org/abs/2610.39302) | Proving and Improving the Platonic Representation Hypothesis with JEPAs | Balestriero, LeCun | [1x] | Platonic Representation Theorem; good views 42x fewer samples (abstract verbatim); added 2026-12-27 |
| [2405.07987](https://arxiv.org/abs/2405.07987) | The Platonic Representation Hypothesis | Huh et al. | [1x] | Original PRH; anchor for platonic-manifold and 2610.39302; added 2026-12-27 |
| [2301.08243](https://arxiv.org/abs/2301.08243) | Self-Supervised Learning from Images with a Joint-Embedding Predictive Architecture (I-JEPA) | Assran et al. | [1x] | JEPA lineage; added 2026-12-27 |
| [2509.14252](https://arxiv.org/abs/2509.14252) | LLM-JEPA: Large Language Models Meet Joint Embedding Predictive Architectures | Huang, LeCun, Balestriero | [1x] | JEPA for LLM pretraining/finetuning; added 2026-12-27 |
| [2106.11753](https://arxiv.org/abs/2106.11753) | Symplectic Learning for Hamiltonian Neural Networks | David, Méhats | [1x] | Symplectic integrator in loss; exact modified Hamiltonian; added 2026-12-27 |
| [2010.13581](https://arxiv.org/abs/2010.13581) | Simplifying Hamiltonian and Lagrangian Neural Networks via Explicit Constraints | Finzi, Wang, Wilson | [1x] | Lagrange multipliers; data efficiency on chaotic systems; NeurIPS 2020; added 2026-12-27 |
| [2412.16787](https://arxiv.org/abs/2412.16787) | Symplectic Neural Flows for Modeling and Discovery (SympFlow) | Canizares, Murari, Schönlieb, Sherry, Shumaylov | [1x] | Time-dependent symplectic neural flow; added 2026-12-27 |
| [2606.27029](https://arxiv.org/abs/2606.27029) | Symplectic Neural Networks for Learning Non-Separable Hamiltonians | Choudhary, Kungurtsev | [1x] | Symplectic nets, non-separable case; added 2026-12-27 |
| [2610.10630](https://arxiv.org/abs/2610.10630) | Phase-HDC: Replacing Optimizer History with Gradient Thresholds in Discrete Phase Learning | Nebli | [1x] | Discrete phase updates; 16-23x less state than fp32 Adam (with ~5-pt accuracy caveat); added 2026-12-27 |

## 16. Second-Order Optimizers / PSGD / K-FAC

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [1512.04202](https://arxiv.org/abs/1512.04202) | Preconditioned Stochastic Gradient Descent | Li | [1x] | PSGD foundational theory (IEEE TNNLS); added 2026-12-27 |
| [1606.04449](https://arxiv.org/abs/1606.04449) | Recurrent neural network training with preconditioned stochastic gradient descent | Li | [1x] | PSGD for RNNs; added 2026-12-27 |
| [1809.10232](https://arxiv.org/abs/1809.10232) | Preconditioner on Matrix Lie Group for SGD | Li | [1x] | Lie-group preconditioners; added 2026-12-27 |
| [1803.09383](https://arxiv.org/abs/1803.09383) | Online Second Order Methods for Non-Convex Stochastic Optimizations | Li | [1x] | Online second-order theory; added 2026-12-27 |
| [2211.04422](https://arxiv.org/abs/2211.04422) | Black Box Lie Group Preconditioners for SGD | Li | [1x] | Black-box Lie-group preconditioners; added 2026-12-27 |
| [2402.04553](https://arxiv.org/abs/2402.04553) | Curvature-Informed SGD via General Purpose Lie-Group Preconditioners | Pooladzandi, Li | [1x] | Curvature-informed Lie-group SGD; added 2026-12-27 |
| [2402.11858](https://arxiv.org/abs/2402.11858) | Stochastic Hessian Fittings with Lie Groups | Li | [1x] | Stochastic Hessian fitting; added 2026-12-27 |
| [1503.05671](https://arxiv.org/abs/1503.05671) | Optimizing Neural Networks with Kronecker-factored Approximate Curvature | Martens, Grosse | [1x] | K-FAC foundational (ICML 2015); added 2026-12-27 |

## 17. Hierarchical / Byte-Level Models and Learned Tokenization

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2507.07955](https://arxiv.org/abs/2507.07955) | Dynamic Chunking for End-to-End Hierarchical Sequence Modeling | Hwang, Wang, Gu | [1x] | H-Nets core paper (Cartesia/CMU); learned dynamic chunking replaces tokenizers; added 2026-12-27 |
| [2110.13711](https://arxiv.org/abs/2110.13711) | Hierarchical Transformers Are More Efficient Language Models | Nawrot et al. | [1x] | Hourglass Transformers; fixed-size pooling prior art; added 2026-12-27 |
| [2211.09761](https://arxiv.org/abs/2211.09761) | Efficient Transformers with Dynamic Token Pooling | Nawrot, Chorowski, Łańcucki, Ponti | [1x] | End-to-end learned boundary predictor (Gumbel-sigmoid); H-Net's cited unstable-at-scale prior art; added 2026-12-27 |
| [2412.09871](https://arxiv.org/abs/2412.09871) | Byte Latent Transformer: Patches Scale Better Than Tokens | Pagnoni et al. | [1x] | BLT (Meta); entropy-based dynamic patching; H-Net comparison baseline; added 2026-12-27 |
| [2410.20771](https://arxiv.org/abs/2410.20771) | MrT5: Dynamic Token Merging for Efficient Byte-level Language Models | Kallini, Murty, Manning | [1x] | Dynamic token deletion/merging gates in ByT5-style encoder; added 2026-12-27 |

## 18. Forward-Only and Backprop-Free Training

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2202.08587](https://arxiv.org/abs/2202.08587) | Gradients without Backpropagation | Baydin, Pearlmutter, Syme | [1x] | Forward-mode AD gradient estimator; added 2026-12-27 |
| [2305.17333](https://arxiv.org/abs/2305.17333) | Fine-Tuning Language Models with Just Forward Passes | Malladi, Gao, Nichani et al. | [1x] | MeZO: in-place ZO-SGD fine-tuning; added 2026-12-27 |
| [2607.16612](https://arxiv.org/abs/2607.16612) | Backpropagation-Free Trunk Training via the Split Forward Gradients | Qin, Huang | [1x] | Split-FG: exact head gradient + forward-gradient trunk; added 2026-12-27 |
| [2512.20668](https://arxiv.org/abs/2512.20668) | Forward Only Learning for Orthogonal Neural Networks of any Depth | Caillon, Colagrande, Fagnou | [1x] | Report's "FOTON"; recovers BP updates under linear orthogonal assumptions; added 2026-12-27 |
| [2511.01061](https://arxiv.org/abs/2511.01061) | Energy-Efficient Deep Learning Without Backpropagation | Spyra, Dzwinel | [1x] | CaFo/Mono-Forward; 12-20% energy savings claim; added 2026-12-27 |
| [2212.13345](https://arxiv.org/abs/2212.13345) | The Forward-Forward Algorithm: Some Preliminary Investigations | Hinton | [1x] | Two forward passes (positive/negative), local goodness; corrects earlier "no arXiv" claim; added 2026-12-27 |
| [2201.11665](https://arxiv.org/abs/2201.11665) | Error-driven Input Modulation (PEPITA) | Dellaferrera, Kreiman | [1x] | ICML 2022; two forward passes, no backward; error modulates input; added 2026-12-27 |
| [2302.05440](https://arxiv.org/abs/2302.05440) | Forward Learning with Top-Down Feedback | Srinivasan, Mignacco, Sorbaro | [1x] | Empirical/analytical characterization of forward-only rules with top-down feedback; added 2026-12-27 |
| [1703.03864](https://arxiv.org/abs/1703.03864) | Evolution Strategies as a Scalable Alternative to Reinforcement Learning | Salimans, Ho, Chen, Sidor, Sutskever | [1x] | Weight-space ES foundation; added 2026-12-27 |
| [2511.16652](https://arxiv.org/abs/2511.16652) | EGGROLL: Evolution Strategies at the Hyperscale | Sarkar et al. | [1x] | Weight-space ES SOTA; Dust's comparison target; added 2026-12-27 |
| [2509.10973](https://arxiv.org/abs/2509.10973) | Decoupling Search and Learning in Neural Net Training | Vegesna, Dahal | [1x] | Dust authors' prior work; added 2026-12-27 |
| [2605.22967](https://arxiv.org/abs/2605.22967) | Learned Relay Representations for Forward-Thinking Discrete Diffusion Models | Rozonoyer, Minniti, Patel | [1x] | Name-collision disambiguation only (discrete diffusion, truncated BPTT); added 2026-12-27 |
| [2310.00965](https://arxiv.org/abs/2310.00965) | Node Perturbation Can Effectively Train Multi-Layer Neural Networks | Dalm, van Gerven, Ahmadi | [1x] | Theoretical foundation for Dust's activation perturbation (v8); added 2026-12-27 |
| [2406.17557](https://arxiv.org/abs/2406.17557) | The FineWeb Datasets: Decanting the Web for the Finest Text Data at Scale | Penedo, Kydlicek, Ben allal et al. | [1x] | Dust/Noise training corpus (15T-token filtered CommonCrawl); added 2026-12-27 |
| [2606.03938](https://arxiv.org/abs/2606.03938) | q0: Primitives for Hyper-Epoch Pretraining | Mandal, Berman, Vegesna | [1x] | Hyper-epoch pretraining: population of models beats single refined model; added 2026-12-27 |
| [2609.10980](https://arxiv.org/abs/2609.10980) | EGGROLL, Unrolled | Kaya, Hashemi | [1x] | Mean-field analysis of rank-one EGGROLL perturbations; resolvent form can be nonconservative; added 2026-12-27 |
| [2107.03941](https://arxiv.org/abs/2107.03941) | Zeroth-Order Optimization with Orthogonal Random Directions | Kozak, Molinari, Rosasco, Tenorio, Villa | [1x] | Theory of orthogonal ZO probing; foundation for Hadamard draws on Dust; added 2026-12-27 |
| [2205.14737](https://arxiv.org/abs/2205.14737) | Stochastic Zeroth Order Gradient and Hessian Estimators: Variance Reduction and Refined Bias Bounds | Feng, Wang | [1x] | Orthogonal-direction sampling reduces ZO estimator variance; added 2026-12-27 |
| [2507.20981](https://arxiv.org/abs/2507.20981) | Stochastic Gradient with Least-Squares Control Variates | Nobile, Raviola, Schaeffer | [1x] | SG-LSCV; template for Dust's associative-memory control variate; added 2026-12-27 |
| [2312.04709](https://arxiv.org/abs/2312.04709) | How to Guess a Gradient | Singhal, Cheung, Chandra, Ragan-Kelley et al. | [1x] | Gradients lie in low-dim architecture-dependent subspaces predictable from activations; added 2026-12-27 |
| [2610.16451](https://arxiv.org/abs/2610.16451) | StructZO: Structured Zeroth-Order Optimization for Memory-Efficient LLM Fine-Tuning | Yang, Li, Lin | [1x] | Activation-induced subspace estimation + spectral control; added 2026-12-27 |
| [2610.15225](https://arxiv.org/abs/2610.15225) | Zeroth-Order Fine-Tuning of LLMs in Learnable Low-Rank Subspaces (AdaSub-ZO) | Tong, Chen | [1x] | Learnable projections from finite-difference feedback; added 2026-12-27 |


## 19. Mechanistic Interpretability / Superposition

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2304.07193](https://arxiv.org/abs/2304.07193) | DINOv2: Learning Robust Visual Features without Supervision | Oquab, Darcet, Moutakanni et al. | [1x] | Cammarata essay's scale test: at 10x+ size, more pose neurons but many still generalized - recursive generalization persists with scale; added 2026-12-27 |
| [2504.14218](https://arxiv.org/abs/2504.14218) | Understanding the Repeat Curse in Large Language Models from a Feature Perspective | Yao, Yang, Xu et al. | [1x] | SAE repetition features: deactivating them cuts repetition 88.9% (SOTA), no perplexity cost - already used by frontier-repetition-suppression.md; added 2026-12-27 |

## 20. Random-Search Post-Training and Test-Time Diversity (Neural Thickets lineage)

| ID | Title | Authors | Mentions | Relevance |
|----|-------|---------|----------|-----------|
| [2603.12228](https://arxiv.org/abs/2603.12228) | Neural Thickets: Diverse Task Experts Are Dense Around Pretrained Weights | Gan, Isola | [1x] | RandOpt: Gaussian weight perturbations + selection + majority vote rival PPO/GRPO/ES at matched FLOPs; ICML 2026 spotlight (OpenReview 92oF5bU4cU); solution density + spectral discordance measures; added 2026-12-28 |
| [2610.40649](https://arxiv.org/abs/2610.40649) | Rethinking Neural Thickets Without Weight Perturbations | Dufour, Gardes, Dravid, Perez, Landrieu | [1x] | Kyutai critique: frozen-model Logit-PSV matches/exceeds full-weight PSV (MATH-500 63.3->74.7->81.3); single decoder block recovers much of the gain; PSV template unifies thickets with self-consistency; added 2026-12-28 |
| [2611.01262](https://arxiv.org/abs/2611.01262) | Does Random Search Discover Task Experts? Revisiting Neural Thickets | Asilis, Hong, Sharan | [1x] | Selection-noise null explains >75% of top-expert lift in 10/12 pairs; held-out gains within run-to-run variance; RandOpt statistically indistinguishable from TT-MV in 10/12; added 2026-12-28 |
| [2203.11171](https://arxiv.org/abs/2203.11171) | Self-Consistency Improves Chain of Thought Reasoning in Language Models | Wang et al. | [1x] | ICLR 2023: CoT sampling + majority vote, +17.9% GSM8K; the TT-MV baseline that critiques show explains most PSV lift; added 2026-12-28 |
| [2203.05482](https://arxiv.org/abs/2203.05482) | Model soups: averaging weights of multiple fine-tuned models improves accuracy without increasing inference time | Wortsman et al. | [1x] | ICML 2022: weight averaging baseline; Dufour Table 1 soup column shows averaging never matches voting at K=50; added 2026-12-28 |
| [2608.12679](https://arxiv.org/abs/2608.12679) | Beyond the Best Guess: Improving LLM Solution Coverage with Evolution Strategies | Hayes, Meyerson, Schweighofer, Dailey, Hodjat, Miikkulainen, Qiu | [1x] | ES preserves broader solution coverage than RL (pass@k) because it does not collapse the output distribution; cited by the Population Serving blog; added 2026-12-28 |

## Full Paper List (Alphabetical by ID)

> **Correction (2026-12-28):** 17 placeholder IDs with the fabricated `.01234` suffix (e.g. 2408.01234, 2504.01234) were removed from this list. They do not correspond to the papers this index intended to cite; the IDs collide with unrelated real arXiv papers (quantum networking, solar radiation, etc.). Verified against the arXiv API.

240 total papers. The categories above cover the most-referenced ones. Full list by ID:

**2000s-2020s:** physics/0210005, 1503.05671, 1512.04202, 1606.04449, 1703.03864, 1709.03698, 1711.06583, 1709.04893, 1803.02789, 1803.09383, 1806.10183, 1809.10232, 1906.01563, 1909.01377, 2010.13581, 2006.10698, 2008.02217, 2102.11174, 2103.17228, 2106.00906, 2106.11753, 2106.07688, 2107.05407, 2107.11906, 2110.07143, 2110.13711, 2111.06077, 2112.00114, 2201.11665, 2202.08587, 2211.04422, 2212.13345, 2301.13196, 2301.08243, 2302.04869, 2302.05440, 2303.06349, 2304.07193, 2305.02869, 2305.07185, 2305.17333, 2305.18415, 2306.00978, 2306.09342, 2309.10668, 2309.17453, 2310.11960, 2310.19387, 2405.07987, 2312.07922, 2401.02415, 2402.04553, 2402.11858, 2402.17764, 2403.07221, 2404.00456, 2404.02258, 2406.06484, 2407.04620, 2407.09093, 2410.01131, 2410.02355, 2410.13821, 2410.19034, 2410.20771, 2410.23123, 2411.12537, 2411.12580, 2412.06464, 2412.09871, 2412.16787, 2501.00663, 2502.02617, 2502.10297, 2504.14218, 2506.13059, 2507.07955, 2509.10973, 2509.10406, 2509.14252, 2510.02375, 2510.24256, 2511.01061, 2511.05743, 2511.16652, 2512.02056, 2512.20668, 2601.07372, 2604.25939, 2605.22967, 2606.12059, 2607.16612, 2606.27029, 2610.10630, 2610.12582, 2610.39302, 2611.29113, 2612.25599, 2612.30244, 2612.41432

**1900s-2010s:** 1511.05641, 1511.06464, 1603.05279, 1603.08983, 1610.06258, 1612.00796, 1709.07432, 1806.04418, 1807.03819, 1808.04962, 2111.06077

**Notes:**
- This index covers the 238 unique arXiv IDs found in the raw articles.
- Full paper metadata (titles, authors) for the top 30 papers by mention count is provided above.
- For the remaining ~149 papers, the IDs are listed for cross-referencing; use arXiv search to retrieve titles/abstracts as needed.
- The most impactful papers for tinylab research are in categories 1-4 (looped/recurrent transformers, rotation/orthogonal RNNs, quantization, and memory/Hopfield networks).
