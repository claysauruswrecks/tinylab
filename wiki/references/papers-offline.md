---
title: Offline Paper Archive
type: reference
created: 2026-12-28
updated: 2026-12-28
tags: [reference, offline, papers, arxiv]
---

# Offline Paper Archive

Every arXiv paper catalogued in [[arxiv-index]] is vendored into this repo under
`raw/papers/` as text-friendly markdown. The wiki is fully usable offline: no
network fetch is required to read any cited paper's content.

- **180 papers** vendored (of 183 catalogued IDs; 3 are journal DOIs, not arXiv papers — see below).
- Each file carries SCHEMA raw frontmatter: `arxiv_id`, `title`, `authors`, `source_url`,
  `ingested`, `sha256` (over the extracted body), and `extractor`.
- Math is preserved as LaTeX (`$...$` inline, `$$...$$` display) in all 180 papers:
  178 verbatim from source (177 LaTeXML + 1 pandoc), 2 recovered by MinerU formula
  recognition (ground-truth verified, see Verification below).

## Extraction pipeline (three tiers)

1. **arXiv LaTeXML HTML** (177 papers) — fetched from `https://arxiv.org/html/<id>`,
   every `<math alttext="...">` element replaced by its LaTeX source. Highest fidelity:
   subscripts, fractions, and display equations survive verbatim.
2. **LaTeX source + pandoc** (1 paper: 1901.09847) — for papers with no LaTeXML HTML,
   the arXiv e-print tarball's main `.tex` (with `\input`/`\include` inlined) is
   converted via pandoc `latex -> gfm`. Custom macros pandoc cannot parse render as
   raw TeX, which is still text-friendly.
3. **MinerU PDF extraction** (2 papers: 1609.09106, 2106.07688) — authors uploaded
   PDF-only sources (no convertible LaTeX). The PDF itself is vendored alongside the
   markdown (`raw/papers/<id>.pdf`); text extracted with MinerU v2 (basic tier, local
   formula-recognition models) after a 2026-12-28 tooling review picked it over pymupdf:
   MinerU recovers real LaTeX math (13 display + 102 inline regions for 1609.09106;
   15 + 107 for 2106.07688) where pymupdf recovered none, and ~27% more body text.
   Figures are base64-stripped to placeholders; see the vendored PDF for figures.
   MinerU is a declared project dependency: `uv sync --extra pdf` (pyproject
   `[project.optional-dependencies] pdf`), then `uv run mineru-kit parse <file.pdf>`.

## Non-arXiv IDs (3)

Three catalogued "IDs" are journal DOI suffixes mis-parsed from reference strings,
not arXiv papers, so they have no vendored copy:

- `1934.0059` — DOI `10.1098/rspa.1934.0059` (Born–Infeld non-linear electrodynamics)
- `1961.0018` — journal DOI suffix (Skyrme textural terms)
- `2004.83674` — journal DOI suffix (Gilbert equation / micromagnetics)

Flagged `not_arxiv` in `references/arxiv-papers.json`.

## Tier 1: LaTeXML HTML (math-accurate LaTeX)

| arXiv ID | Title | Local path |
|---|---|---|
| 0912.4540 | Measurement of areas on a sphere using Fibonacci and latitude–longitude lattices | `raw/papers/0912.4540.md` |
| 1302.0342 | Tying knots in light fields | `raw/papers/1302.0342.md` |
| 1306.0543 | Predicting Parameters in Deep Learning | `raw/papers/1306.0543.md` |
| 1502.02551 | Deep Learning with Limited Numerical Precision | `raw/papers/1502.02551.md` |
| 1503.02531 | Distilling the Knowledge in a Neural Network | `raw/papers/1503.02531.md` |
| 1511.05641 | Net2Net : Accelerating Learning via Knowledge Transfer | `raw/papers/1511.05641.md` |
| 1511.06464 | Unitary Evolution Recurrent Neural Networks | `raw/papers/1511.06464.md` |
| 1512.00727 | TinyLFU: A Highly Efficient Cache Admission Policy | `raw/papers/1512.00727.md` |
| 1512.03385 | Deep Residual Learning for Image Recognition | `raw/papers/1512.03385.md` |
| 1602.07868 | Weight Normalization: A Simple Reparameterization to Accelerate Training of Deep Neural Ne | `raw/papers/1602.07868.md` |
| 1603.05279 | XNOR-Net: ImageNet Classification Using Binary Convolutional Neural Networks | `raw/papers/1603.05279.md` |
| 1603.08983 | Adaptive Computation Time for Recurrent Neural Networks | `raw/papers/1603.08983.md` |
| 1610.06258 | Using Fast Weights to Attend to the Recent Past | `raw/papers/1610.06258.md` |
| 1612.00796 | Overcoming catastrophic forgetting in neural networks | `raw/papers/1612.00796.md` |
| 1705.09792 | Deep Complex Networks | `raw/papers/1705.09792.md` |
| 1707.09520 | Orthogonal Recurrent Neural Networks with Scaled Cayley Transform | `raw/papers/1707.09520.md` |
| 1709.07432 | Dynamic Evaluation of Neural Sequence Models | `raw/papers/1709.07432.md` |
| 1802.09568 | Shampoo: Preconditioned Stochastic Tensor Optimization | `raw/papers/1802.09568.md` |
| 1803.03635 | The Lottery Ticket Hypothesis: Finding Sparse, Trainable Neural Networks | `raw/papers/1803.03635.md` |
| 1803.05407 | Averaging Weights Leads to Wider Optima and Better Generalization | `raw/papers/1803.05407.md` |
| 1804.01508 | The Tsetlin Machine – A Game Theoretic Bandit Driven Approach to Optimal Pattern Recogniti | `raw/papers/1804.01508.md` |
| 1805.07091 | Supplementary Material: Tropical Geometry of Deep Neural Networks | `raw/papers/1805.07091.md` |
| 1806.04418 | Quaternion Recurrent Neural Networks | `raw/papers/1806.04418.md` |
| 1806.07366 | Neural Ordinary Differential Equations | `raw/papers/1806.07366.md` |
| 1807.03819 | Universal Transformers | `raw/papers/1807.03819.md` |
| 1808.04962 | Recent Advances in Physical Reservoir Computing: A Review | `raw/papers/1808.04962.md` |
| 1810.01075 | Implicit Self-Regularization in Deep Neural Networks: Evidence from Random Matrix Theory a | `raw/papers/1810.01075.md` |
| 1901.08428 | Cheap Orthogonal Constraints in Neural Networks: A Simple Parametrization of the Orthogona | `raw/papers/1901.08428.md` |
| 1901.09049 | Biologically inspired alternatives to backpropagation through time for learning in recurre | `raw/papers/1901.09049.md` |
| 1905.11481 | AI Feynman: a Physics-Inspired Method for Symbolic Regression | `raw/papers/1905.11481.md` |
| 1906.01563 | Hamiltonian Neural Networks | `raw/papers/1906.01563.md` |
| 1906.04393 | Lightweight and Efficient Neural Natural Language Processing with Quaternion Networks Than | `raw/papers/1906.04393.md` |
| 1909.01377 | Deep Equilibrium Models | `raw/papers/1909.01377.md` |
| 1910.07104 | 1Introduction | `raw/papers/1910.07104.md` |
| 1911.00172 | Generalization through Memorization: Nearest Neighbor Language Models | `raw/papers/1911.00172.md` |
| 2001.03750 | SympNets: Intrinsic structure-preserving symplectic networks for identifying Hamiltonian s | `raw/papers/2001.03750.md` |
| 2002.01113 | Efficient Riemannian Optimization on the Stiefel Manifold via the Cayley Transform | `raw/papers/2002.01113.md` |
| 2002.11803 | Disentangling Adaptive Gradient Methods from Learning Rates | `raw/papers/2002.11803.md` |
| 2003.04630 | Lagrangian Neural Networks | `raw/papers/2003.04630.md` |
| 2004.14126 | Predicting ultrafast nonlinear dynamics in fibre optics with a recurrent neural network | `raw/papers/2004.14126.md` |
| 2005.07683 | Movement Pruning: Adaptive Sparsity by Fine-Tuning | `raw/papers/2005.07683.md` |
| 2006.03236 | Funnel-Transformer: Filtering out Sequential Redundancy for Efficient Language Processing | `raw/papers/2006.03236.md` |
| 2006.16236 | Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention | `raw/papers/2006.16236.md` |
| 2008.02217 | Hopfield Networks is All You Need | `raw/papers/2008.02217.md` |
| 2009.14794 | Rethinking Attention with Performers | `raw/papers/2009.14794.md` |
| 2010.00951 | Coupled Oscillatory Recurrent Neural Network (coRNN): An accurate and (gradient) stable ar | `raw/papers/2010.00951.md` |
| 2102.07824 | An Operator Theoretic Approach for Analyzing Sequence Neural Networks | `raw/papers/2102.07824.md` |
| 2102.11174 | Linear Transformers Are Secretly Fast Weight Programmers | `raw/papers/2102.11174.md` |
| 2104.09864 | RoFormer: Enhanced Transformer with Rotary Position Embedding | `raw/papers/2104.09864.md` |
| 2105.03824 | FNet: Mixing Tokens with Fourier Transforms | `raw/papers/2105.03824.md` |
| 2106.06981 | Thinking Like Transformers | `raw/papers/2106.06981.md` |
| 2106.07682 | Revisiting Model Stitching to Compare Neural Representations | `raw/papers/2106.07682.md` |
| 2107.05407 | PonderNet: Learning to Ponder | `raw/papers/2107.05407.md` |
| 2107.11906 | H-Transformer-1D: Fast One-Dimensional Hierarchical Attention for Sequences | `raw/papers/2107.11906.md` |
| 2108.12409 | Train Short, Test Long: Attention with Linear Biases Enables Input Length Extrapolation | `raw/papers/2108.12409.md` |
| 2110.07143 | bert2BERT: Towards Reusable Pretrained Language Models | `raw/papers/2110.07143.md` |
| 2110.13711 | Hierarchical Transformers Are More Efficient Language Models | `raw/papers/2110.13711.md` |
| 2111.00396 | Efficiently Modeling Long Sequences with Structured State Spaces | `raw/papers/2111.00396.md` |
| 2111.06077 | A Survey on Hyperdimensional Computing aka Vector Symbolic Architectures, Part I: Models a | `raw/papers/2111.06077.md` |
| 2112.00114 | Show Your Work: Scratchpads for Intermediate Computation with Language Models | `raw/papers/2112.00114.md` |
| 2112.04426 | Improving language models by retrieving from trillions of tokens | `raw/papers/2112.04426.md` |
| 2112.15545 | Training and Generating Neural Networks in Compressed Weight Space | `raw/papers/2112.15545.md` |
| 2203.14343 | Diagonal State Spaces are as Effective as Structured State Spaces | `raw/papers/2203.14343.md` |
| 2203.14465 | STaR: Self-Taught Reasoner Bootstrapping Reasoning With Reasoning | `raw/papers/2203.14465.md` |
| 2204.00595 | Monarch: Expressive Structured Matrices for Efficient and Accurate Training | `raw/papers/2204.00595.md` |
| 2206.07682 | Emergent Abilities of Large Language Models | `raw/papers/2206.07682.md` |
| 2206.11893 | On the Parameterization and Initialization of Diagonal State Space Models | `raw/papers/2206.11893.md` |
| 2207.06366 | N -Grammer: Augmenting Transformers with latent n -grams | `raw/papers/2207.06366.md` |
| 2208.04933 | Simplified State Space Layers for Sequence Modeling | `raw/papers/2208.04933.md` |
| 2208.07339 | LLM.int8() : 8-bit Matrix Multiplication for Transformers at Scale | `raw/papers/2208.07339.md` |
| 2209.15430 | Relative representations enable zero-shot latent space communication | `raw/papers/2209.15430.md` |
| 2210.17323 | GPTQ: Accurate Post-Training Quantization for Generative Pre-trained Transformers | `raw/papers/2210.17323.md` |
| 2211.10438 | SmoothQuant: Accurate and Efficient Post-Training Quantization for Large Language Models | `raw/papers/2211.10438.md` |
| 2212.10554 | A Length-Extrapolatable Transformer | `raw/papers/2212.10554.md` |
| 2301.00709 | Tsetlin Machine Embedding: Representing Words Using Logical Expressions | `raw/papers/2301.00709.md` |
| 2301.00774 | 1Introduction | `raw/papers/2301.00774.md` |
| 2301.05062 | Tracr: Compiled Transformers as a Laboratory for Interpretability | `raw/papers/2301.05062.md` |
| 2301.13196 | Looped Transformers as Programmable Computers | `raw/papers/2301.13196.md` |
| 2302.07253 | Energy Transformer | `raw/papers/2302.07253.md` |
| 2303.00980 | Learning to Grow Pretrained Models for Efficient Transformer Training | `raw/papers/2303.00980.md` |
| 2303.06349 | Resurrecting Recurrent Neural Networks for Long Sequences | `raw/papers/2303.06349.md` |
| 2304.05652 | Adaptive Dynamical Networks | `raw/papers/2304.05652.md` |
| 2304.15004 | Are Emergent Abilities of Large Language Models a Mirage? | `raw/papers/2304.15004.md` |
| 2305.01582 | Interpretable Machine Learning for Science with PySR and SymbolicRegression.jl | `raw/papers/2305.01582.md` |
| 2305.02869 | Masked Structural Growth for 2x Faster Language Model Pre-training | `raw/papers/2305.02869.md` |
| 2305.07185 | MegaByte : Predicting Million-byte Sequences with Multiscale Transformers | `raw/papers/2305.07185.md` |
| 2305.07759 | TinyStories : How Small Can Language Models Be and Still Speak Coherent English? | `raw/papers/2305.07759.md` |
| 2305.11141 | Clifford Group Equivariant Neural Networks | `raw/papers/2305.11141.md` |
| 2305.18415 | Geometric Algebra Transformer Thanks: Qualcomm AI Research is an initiative of Qualcomm Te | `raw/papers/2305.18415.md` |
| 2305.19466 | The Impact of Positional Encoding on Length Generalization in Transformers | `raw/papers/2305.19466.md` |
| 2306.00978 | 1Introduction | `raw/papers/2306.00978.md` |
| 2306.11695 | A Simple and Effective Pruning Approach for Large Language Models | `raw/papers/2306.11695.md` |
| 2307.04526 | Self-Expanding Neural Networks | `raw/papers/2307.04526.md` |
| 2307.08621 | Retentive Network: A Successor to Transformer for Large Language Models | `raw/papers/2307.08621.md` |
| 2307.08691 | FlashAttention-2 : Faster Attention with Better Parallelism and Work Partitioning | `raw/papers/2307.08691.md` |
| 2308.14711 | Fast Feedforward Networks | `raw/papers/2308.14711.md` |
| 2309.10668 | Language Modeling Is Compression | `raw/papers/2309.10668.md` |
| 2309.17453 | Efficient Streaming Language Models with Attention Sinks | `raw/papers/2309.17453.md` |
| 2310.11960 | Fast Multipole Attention: A Scalable Multilevel Attention Mechanism for Text and Images | `raw/papers/2310.11960.md` |
| 2311.04744 | 1INTRODUCTION | `raw/papers/2311.04744.md` |
| 2312.00752 | Mamba: Linear-Time Sequence Modeling with Selective State Spaces | `raw/papers/2312.00752.md` |
| 2312.04927 | Zoology: Measuring and Improving Recall in Efficient Language Models | `raw/papers/2312.04927.md` |
| 2312.05821 | ASVD: Activation-aware Singular Value Decomposition for Compressing Large Language Models | `raw/papers/2312.05821.md` |
| 2312.06635 | Gated Linear Attention Transformers with Hardware-Efficient Training | `raw/papers/2312.06635.md` |
| 2401.02415 | LLaMA Pro : Progressive LLaMA with Block Expansion | `raw/papers/2401.02415.md` |
| 2401.17377 | Infini-gram: Scaling Unbounded @@MATH20@@ -gram Language Models to a Trillion Tokens | `raw/papers/2401.17377.md` |
| 2401.18079 | KVQuant: Towards 10 Million Context Length LLM Inference with KV Cache Quantization | `raw/papers/2401.18079.md` |
| 2402.01032 | Repeat After Me: Transformers are Better than State Space Models at Copying Transformers a | `raw/papers/2402.01032.md` |
| 2402.02750 | KIVI : A Tuning-Free Asymmetric 2bit Quantization for KV Cache | `raw/papers/2402.02750.md` |
| 2402.04617 | InfLLM: Training-Free Long-Context Extrapolation for LLMs with an Efficient Context Memory | `raw/papers/2402.04617.md` |
| 2402.10956 | Sleep-Like Unsupervised Replay Improves Performance when Data are Limited or Unbalanced | `raw/papers/2402.10956.md` |
| 2402.17762 | Massive Activations in Large Language Models | `raw/papers/2402.17762.md` |
| 2402.17764 | The Era of 1-bit LLMs: All Large Language Models are in 1.58 Bits | `raw/papers/2402.17764.md` |
| 2402.18668 | Simple linear attention language models balance the recall-throughput tradeoff | `raw/papers/2402.18668.md` |
| 2403.01518 | Revisiting Dynamic Evaluation: Online Adaptation for Large Language Models | `raw/papers/2403.01518.md` |
| 2403.07221 | LookupFFN: Making Transformers Compute-lite for CPU inference | `raw/papers/2403.07221.md` |
| 2403.07378 | SVD-LLM: Truncation-aware Singular Value Decomposition for Large Language Model Compressio | `raw/papers/2403.07378.md` |
| 2404.00456 | QuaRot: Outlier-Free 4-Bit Inference in Rotated LLMs | `raw/papers/2404.00456.md` |
| 2404.02258 | Mixture-of-Depths: Dynamically allocating compute in transformer-based language models | `raw/papers/2404.02258.md` |
| 2404.06395 | MiniCPM: Unveiling the Potential of Small Language Models with Scalable Training Strategie | `raw/papers/2404.06395.md` |
| 2404.08819 | The Illusion of State in State-Space Models | `raw/papers/2404.08819.md` |
| 2404.14408 | SpaceByte: Towards Deleting Tokenization from Large Language Modeling | `raw/papers/2404.14408.md` |
| 2405.07987 | The Platonic Representation Hypothesis | `raw/papers/2405.07987.md` |
| 2405.09689 | Generalized Holographic Reduced Representations | `raw/papers/2405.09689.md` |
| 2405.15319 | Stacking Your Transformers: A Closer Look at Model Growth for Efficient LLM Pre-Training | `raw/papers/2405.15319.md` |
| 2405.16406 | SpinQuant : LLM Quantization with Learned Rotations | `raw/papers/2405.16406.md` |
| 2405.18392 | Scaling Laws and Compute-Optimal Training Beyond Fixed Training Durations | `raw/papers/2405.18392.md` |
| 2405.21060 | Transformers are SSMs: Generalized Models and Efficient Algorithms Through Structured Stat | `raw/papers/2405.21060.md` |
| 2406.06248 | Compute Better Spent: Replacing Dense Layers with Structured Matrices | `raw/papers/2406.06248.md` |
| 2406.06484 | Parallelizing Linear Transformers with the Delta Rule over Sequence Length | `raw/papers/2406.06484.md` |
| 2406.10774 | Quest: Query-Aware Sparsity for Efficient Long-Context LLM Inference | `raw/papers/2406.10774.md` |
| 2407.04620 | Learning to (Learn at Test Time): RNNs with Expressive Hidden States | `raw/papers/2407.04620.md` |
| 2407.14207 | Longhorn: State Space Models are Amortized Online Learners | `raw/papers/2407.14207.md` |
| 2408.15664 | Auxiliary-Loss-Free Load Balancing | `raw/papers/2408.15664.md` |
| 2409.11321 | SOAP: Improving and Stabilizing Shampoo using Adam | `raw/papers/2409.11321.md` |
| 2409.15647 | Looped Transformers for Length Generalization | `raw/papers/2409.15647.md` |
| 2410.01131 | nGPT: Normalized Transformer with Representation Learning on the Hypersphere | `raw/papers/2410.01131.md` |
| 2410.02355 | AlphaEdit: Null-Space Constrained Knowledge Editing for Language Models | `raw/papers/2410.02355.md` |
| 2410.03943 | Oscillatory State-Space Models | `raw/papers/2410.03943.md` |
| 2410.04271 | Fundamental Limitations on Subquadratic Alternatives to Transformers | `raw/papers/2410.04271.md` |
| 2410.13821 | Artificial Kuramoto Oscillatory Neurons | `raw/papers/2410.13821.md` |
| 2410.23467 | Koopman-informed recurrent neural networks | `raw/papers/2410.23467.md` |
| 2411.12537 | Unlocking State-Tracking in Linear RNNs Through Negative Eigenvalues | `raw/papers/2411.12537.md` |
| 2412.06464 | Gated Delta Networks: Improving Mamba2 with Delta Rule | `raw/papers/2412.06464.md` |
| 2412.09871 | Byte Latent Transformer: Patches Scale Better Than Tokens | `raw/papers/2412.09871.md` |
| 2501.00663 | Titans: Learning to Memorize at Test Time | `raw/papers/2501.00663.md` |
| 2501.16975 | Over-Tokenized Transformer: Vocabulary is Generally Worth Scaling | `raw/papers/2501.16975.md` |
| 2502.02617 | PolarQuant: Quantizing KV Caches with Polar Transformation | `raw/papers/2502.02617.md` |
| 2502.05171 | 1Scaling by Thinking in Continuous Space | `raw/papers/2502.05171.md` |
| 2502.10297 | DeltaProduct: Improving State-Tracking in Linear RNNs via Householder Products | `raw/papers/2502.10297.md` |
| 2503.14456 | RWKV-7 ”Goose” with Expressive Dynamic State Evolution | `raw/papers/2503.14456.md` |
| 2505.03648 | Binding threshold units with artificial oscillatory neurons | `raw/papers/2505.03648.md` |
| 2507.07955 | Dynamic Chunking for End-to-End Hierarchical Sequence Modeling | `raw/papers/2507.07955.md` |
| 2507.10524 | Mixture-of-Recursions: Learning Dynamic Recursive Depths for Adaptive Token-Level Computat | `raw/papers/2507.10524.md` |
| 2507.15779 | Reservoir Computing as a Language Model | `raw/papers/2507.15779.md` |
| 2511.05743 | In-Context Learning Beyond Copying: A Training-Time Analysis of Abstractive ICL | `raw/papers/2511.05743.md` |
| 2511.08544 | 1LeJEPA overview. Top-left: Training loss exhibits strong correlation with downstream line | `raw/papers/2511.08544.md` |
| 2512.15586 | Bolmo: Byteifying the Next Generation of Language Models | `raw/papers/2512.15586.md` |
| 2601.07372 | Conditional Memory via Scalable Lookup: A New Axis of Sparsity for Large Language Models | `raw/papers/2601.07372.md` |
| 2603.01914 | AdaPonderLM: Gated Pondering Language Models with Token-Wise Adaptive Depth | `raw/papers/2603.01914.md` |
| 2604.04440 | Training Transformers in Cosine Coefficient Space | `raw/papers/2604.04440.md` |
| 2604.25939 | How Much Precision Does FHRR Need? Hardware-Efficient Vector Symbolic Computing with Quant | `raw/papers/2604.25939.md` |
| 2605.16893 | NGM: A Plug-and-Play Training-Free Memory Module for LLMs | `raw/papers/2605.16893.md` |
| 2606.08347 | Tensorizing Engram: Sharing Latents Across N-Gram Embeddings is Beneficial in LLMs | `raw/papers/2606.08347.md` |
| 2606.08447 | Not Just After One: Sleep-Inspired Replay Prevents Catastrophic Forgetting After Sequentia | `raw/papers/2606.08447.md` |
| 2606.12059 | Attention by Synchronization in Coupled Oscillator Networks Thanks: OpenReview forum: http | `raw/papers/2606.12059.md` |
| 2610.12582 | One Model to Loop Them All: Elastic Latent Recurrence for Language Models | `raw/papers/2610.12582.md` |
| 2610.31646 | Low-Bit N-Gram Embeddings for Language Models | `raw/papers/2610.31646.md` |
| 2610.32246 | Do Halting Heads Really Save Compute in Looped Language Models? | `raw/papers/2610.32246.md` |
| 2610.35985 | Let the Gate Decide: Per-Lookup Precision for Quantized Conditional Memory in LLMs | `raw/papers/2610.35985.md` |
| 2611.21646 | Limite 1B - Violetto: Technical Report | `raw/papers/2611.21646.md` |
| 2611.29113 | Decoding Transformer Dynamics via Koopman Subspaces Thanks: This work was done outside of  | `raw/papers/2611.29113.md` |
| 2611.29577 | LM 2 : Compiling a Language Model into Another Language Model’s Weights | `raw/papers/2611.29577.md` |
| 2611.33983 | Quaternion-Tucker ZigZag Networks: Halving Transformer Backbone Parameters and Enabling Ex | `raw/papers/2611.33983.md` |
| 2612.04520 | Compiling Deterministic and Continuous Programs into Pretrained Transformer Weights | `raw/papers/2612.04520.md` |
| 2612.25599 | Do Loops Count as Reasoning Steps? On the Nature of Recurrence in Pretrained Looped Langua | `raw/papers/2612.25599.md` |
| 2612.41432 | Looped Weight-Space Programming: LLM-Written Transformers for Long Algorithmic Reasoning | `raw/papers/2612.41432.md` |

## Tier 2: LaTeX source + pandoc

| arXiv ID | Title | Local path |
|---|---|---|
| 1901.09847 | Error Feedback Fixes SignSGD and other Gradient Compression Schemes | `raw/papers/1901.09847.md` |

## Tier 3: PDF-only sources (MinerU formula recognition)

| arXiv ID | Title | Local path |
|---|---|---|
| 1609.09106 | HyperNetworks | `raw/papers/1609.09106.md` |
| 2106.07688 | Next Generation Reservoir Computing | `raw/papers/2106.07688.md` |

## Source-priority standard (codified 2026-12-28)

How a paper's source is chosen, in strict priority order:

1. **LaTeXML HTML** (`https://arxiv.org/html/<id>`) — the preferred source. arXiv's
   own LaTeXML conversion carries the authors' exact LaTeX math (`<math alttext>`),
   so nothing is re-derived or recognized.
2. **LaTeX e-print source + pandoc** — used only when no LaTeXML HTML exists.
3. **PDF + MinerU** — last resort, only when neither of the above exists.

**Storage format is always markdown** (SCHEMA.md conventions: frontmatter, wikilinks,
grep-ability). LaTeXML HTML is a *source*, never a stored artifact — raw HTML is
opaque to agents and text tools.

**A 200 status is not proof of a usable conversion.** arXiv serves a ~20 KB
"Untitled Document" failure stub (nav chrome only, zero paper content, HTTP 200)
for papers whose LaTeXML conversion failed. Before upgrading or trusting a tier,
verify real content: `ltx_` classes present, `<math>` elements > 0, visible text
>> 2 KB. Evidence: 1609.09106 returns this stub despite the 200.

**Upgrade audit protocol.** Whenever network is available, re-check
`arxiv.org/html/<id>` for every tier-2/tier-3 paper; upgrade only when a real
conversion exists (per the stub check above). Last audit 2026-12-28: all 3
non-tier-1 papers confirmed to have **no usable LaTeXML** (1901.09847 and
2106.07688 return 404 on all versions; 1609.09106 returns the failure stub).
Zero upgrades needed — the corpus is already optimally extracted.

## Verification

- Spot-checks confirm clean LaTeX: `\mathbf{W}^{\top}\mathbf{W}=\mathbf{I}`,
  `\mathcal{O}(n\log n)`, Kuramoto energy derivatives with `\frac`/`\sum` intact.
- `\_` sequences outside math spans are correct markdown escaping (table cells, URLs,
  token names like `<|begin_text|>`) — they render as plain underscores.
- The machine-readable catalog `references/arxiv-papers.json` carries `vendored: true`,
  `local`, `extractor`, and `pdf` fields per entry.

### Math ground-truth verification (2026-12-28)

- **1609.09106 (HyperNetworks) — definitive.** The authors' full LaTeX source was
  recovered from the arXiv e-print (it sits inside a `\begin{comment}` block of
  `main.tex`). All 25 display-equation environments were converted with pandoc and
  diffed against the MinerU markdown: all 13 display equations match the author
  source (1 exact, 7 strong match, 5 normalization artifacts, 0 hallucinated).
- **2106.07688 (NG-RC) — verified without vision, two independent sources.**
  No author LaTeX exists (the e-print is byte-identical to the vendored PDF,
  sha256 `02bc9534...`). Checks: (a) canonical forms — eq (7) Lorenz 63 matches
  sigma=10, rho=28, beta=8/3 exactly; Chua parameters match the paper text.
  (b) The PDF's embedded text objects: base-level glyphs (font size >= 11pt) are
  correctly encoded and independent of MinerU's recognition — 6/15 regions exact
  at base-symbol level, 3 strong match, the rest explained by decoder artifacts
  (fraction-slash order, sqrt encoding, caption bleed); **0 math errors**.
  Completeness: all 14 numbered displays (1)-(14) present, no gaps (right-margin
  tag scan). One cosmetic artifact: MinerU attached tag (10) to the "double-scroll"
  caption instead of its equation line.
- Method + glyph decoder: `scripts/verify_paper_math.py`. A manual side-by-side
  spot-check page (printed-page crops vs MinerU transcription) was generated for
  2106.07688; 1609.09106 needs no manual pass (source-verified).

Related: [[arxiv-master]] · [[arxiv-index]]
