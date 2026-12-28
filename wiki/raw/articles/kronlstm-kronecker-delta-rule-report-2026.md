---
title: "Kronecker Delta Rule for Long Context Linear Attention — Technical Report"
created: 2026-12-28
ingested: 2026-12-28
sha256: ff66cd3aa06f3b77bc31f90f5fbf2c6b13d569c724c5453f689681812b0be521
source: user attachment web-09911955149f0798-pasted.txt
---

> **Verification note (2026-12-28, doc 18).** All arXiv IDs API-verified (2610.26834,
> 2405.04517, 2605.22791, 2006.16236, 2312.00752, 2405.21060, 2603.15569, 2510.26692).
> Core rule, gated form, theory (Thms 1-2), Table 1-2 numbers, and context-extension
> protocol verified against paper HTML 2610.26834v1; update rule + gates + chunkwise
> form verified against github.com/NX-AI/KronLSTM README; 4 checkpoints verified against
> HF collection NX-AI/kronlstm. **KEY CONTEXT THE REPORT OMITS: OpenReview forum
> 2XDUbuZOTH is ICLR 2027 submission #25475 — Decision: Reject (2026-12-17).**
> Unverified report details: "40B tokens" for the 400M model, head dims d_k=d_v=128,
> kron-lstm.vercel.app. See concepts/kronlstm-kronecker-delta-rule.md.

# Kronecker Delta Rule for Long Context Linear Attention: Technical Report

## Metadata

- **Title**: Kronecker Delta Rule for Long Context Linear Attention
- **Authors**: Anamaria-Roberta Hartl*, Levente Zólyomi*, Michael List, Günter Klambauer, Sebastian Böck, Sepp Hochreiter (* equal contribution)
- **Affiliations**: Institute for Machine Learning, Johannes Kepler University Linz; NXAI GmbH, Linz
- **arXiv**: https://arxiv.org/abs/2610.26834 (v1, 19 Oct 2026)
- **HTML**: https://arxiv.org/html/2610.26834
- **Code**: https://github.com/NX-AI/KronLSTM
- **Models**: https://huggingface.co/collections/NX-AI/kronlstm
- **OpenReview**: https://openreview.net/forum?id=2XDUbuZOTH
- **Date**: October 2026
- **Keywords**: linear attention, associative matrix memory, Kronecker Delta Rule, xLSTM, long-context, delta rule

## 1. Overview

KronLSTM is a recurrent linear-attention architecture. It extends the xLSTM family. It uses a new update rule called the Kronecker Delta Rule.

The Kronecker Delta Rule corrects a scalar key-value association. It modifies the memory matrix only along one rank-one direction. This reduces interference with previously stored values. Standard delta-rule updates correct a full vector and cause more interference.

The memory dynamics form a Markov chain. The chain converges to a steady-state distribution. The expected norm of the memory matrix remains bounded for the full sequence. No extra normalization or stabilization is required for the memory state.

Experiments show that KronLSTM is competitive with or better than other linear-attention models. These models include members of the (Gated) DeltaNet family. Performance is strong on long-context benchmarks.

The code and models are open-source.

## 2. Motivation and Problem Statement

Softmax attention in Transformers has quadratic cost in sequence length. This cost limits long-context training and inference.

Linear attention compresses the context into a fixed-size memory matrix. The cost is linear in sequence length. The memory is a matrix \( S_t \in \mathbb{R}^{d_v \times d_k} \).

A simple Hebbian update grows the memory without bound:
\[
S_{t+1} = S_t + v_t k_t^\top, \quad h_t = S_t q_t.
\]

Delta-rule updates bound the memory by correcting the stored value at a key. The correction perturbs other associations that share the same key direction. This interference hurts long-context retrieval.

KronLSTM solves the interference problem. It corrects only the scalar association \( v_t^\top S_t k_t \) toward a target scalar \( c_t \). The update uses the outer product \( v_t k_t^\top \). Interference requires overlap in both key and value directions.

## 3. Prior and Related Work

### 3.1 Classic LSTM and Extensions

- Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory. *Neural Computation*. https://doi.org/10.1162/neco.1997.9.8.1735  
  Introduces the constant error carousel and gating. The scalar cell state and gates enable long-term memory.

- Beck, M., et al. (2024). xLSTM: Extended Long Short-Term Memory. arXiv:2405.04517. https://arxiv.org/abs/2405.04517  
  Extends LSTM with exponential gating, matrix memory (mLSTM), and scalar memory (sLSTM). The mLSTM uses a covariance update. KronLSTM belongs to this family and replaces the update rule.

### 3.2 Linear Attention

- Katharopoulos, A., et al. (2020). Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention. ICML. https://arxiv.org/abs/2006.16236  
  Replaces softmax with a kernel. Enables a recurrent matrix state with linear cost.

### 3.3 Delta Rule and DeltaNet Family

- Widrow, B., & Hoff, M. E. (1960). Adaptive switching circuits. IRE WESCON Convention Record.  
  Original delta (LMS) rule for adaptive filters. Corrects the residual of a linear prediction.

- Schlag, I., et al. (2021). Linear Transformers Are Secretly Fast Weight Programmers. ICML. https://arxiv.org/abs/2102.11174  
  Applies the delta rule to matrix memory in linear attention (DeltaNet).

- Yang, S., et al. (2024). Parallelizing Linear Transformers with the Delta Rule over Sequence Length. arXiv. (DeltaNet hardware-efficient version)

- Yang, S., Kautz, J., & Hatamizadeh, A. (2025). Gated Delta Networks: Improving Mamba2 with Delta Rule. ICLR 2025. https://arxiv.org/abs/2412.06464  
  Code: https://github.com/NVlabs/GatedDeltaNet  
  Adds a scalar forget/decay gate to the delta rule. Improves Mamba2.

- Kimi Team et al. (2025). Kimi Delta Attention (KDA). Channel-wise decay.

- Hatamizadeh, A., et al. (2026). Gated DeltaNet-2: Decoupling Erase and Write in Linear Attention. arXiv:2605.22791.  
  Code: https://github.com/NVlabs/GatedDeltaNet-2  
  Decouples channel-wise erase and write gates.

### 3.4 Other Linear / Recurrent Architectures

- Gu, A., & Dao, T. (2023). Mamba: Linear-Time Sequence Modeling with Selective State Spaces. arXiv:2312.00752.  
- Gu, A., et al. (2024). Mamba-2.  
- Lahoti et al. (2026). Mamba-3 (referenced in KronLSTM experiments).

### 3.5 Associative Memory and Least-Squares Views

The Kronecker Delta Rule is equivalent to:
- Gradient descent on the scalar loss \( \frac12 (v^\top S k - c)^2 \)
- Widrow–Hoff LMS on the Kronecker feature \( a = k \otimes v \)
- Relaxed Kaczmarz iteration on the hyperplane \( \langle v k^\top, S \rangle_F = c \)

## 4. The Kronecker Delta Rule

### 4.1 Definition

The Kronecker Delta Rule corrects the scalar association \( v_t^\top S_t k_t \) toward the target \( c_t \):

\[
S_{t+1} = S_t - \beta_t (v_t^\top S_t k_t - c_t) v_t k_t^\top
\]

This expands to:

\[
S_{t+1} = S_t - \underbrace{\beta_t (v_t^\top S_t k_t) v_t k_t^\top}_{\text{erase}} + \underbrace{\beta_t c_t v_t k_t^\top}_{\text{write}}
\]

### 4.2 Vectorized Form

Let \( a_t = k_t \otimes v_t = \mathrm{vec}(v_t k_t^\top) \) and \( s_t = \mathrm{vec}(S_t) \). Then:

\[
s_{t+1} = (I - \beta_t a_t a_t^\top) s_t + \beta_t c_t a_t
\]

This is the classic delta/LMS rule applied to the Kronecker feature \( a_t \) with scalar target \( c_t \). Note that \( \|a_t\|^2 = \|k_t\|^2 \|v_t\|^2 \).

### 4.3 Comparison with the Standard Delta Rule

Standard delta rule (DeltaNet):

\[
S_{t+1} = S_t - \beta_t (S_t k_t - v_t) k_t^\top = S_t (I - \beta_t k_t k_t^\top) + \beta_t v_t k_t^\top
\]

- Delta rule corrects the full vector residual \( S_t k_t \approx v_t \). Interference depends only on key overlap.
- Kronecker rule corrects the scalar residual \( v_t^\top S_t k_t \approx c_t \). Interference depends on the product of key overlap and value overlap. Orthogonality in either direction protects the stored association.

### 4.4 Properties

**Error contraction**. The residual contracts when \( 0 < \beta_t < 2 / \|a_t\|^2 \). The Newton step \( \beta_t = 1 / \|a_t\|^2 \) meets the target in one update.

**Interference**. For a previously stored pair \( (k_i, v_i) \):

\[
\Delta (v_i^\top S k_i) = -\beta_t (v_t^\top S_t k_t - c_t) (v_i^\top v_t) (k_t^\top k_i)
\]

**Capacity**. Each triple \( (k_t, v_t, c_t) \) imposes one linear constraint on the \( d_k d_v \) entries of \( S \). Up to \( d_k d_v \) associations can be stored exactly when the Kronecker features are linearly independent. A single key can store multiple orthogonal values.

**Minimality**. The Newton step is the unique minimal-norm correction that satisfies the scalar constraint. It has minimal support (rank-one) and minimal expected interference.

## 5. KronLSTM Architecture

KronLSTM embeds the Kronecker Delta Rule in a gated linear-attention block. It can replace the attention layer in a Transformer residual block (analogous to mLSTM / sLSTM in xLSTM).

### 5.1 Update Rule

\[
S_{t+1} = S_t F_t - \beta_t \bigl( v_t^\top (S_t F_t) k_t \bigr) v_t k_t^\top + c_t v_t k_t^\top
\]

- \( F_t = \mathrm{diag}(f_t) \): diagonal vector forget gate. It acts on the key dimension and decays each key direction independently.
- \( \beta_t = \sigma(w_\beta^\top x_t + b_\beta) \in (0,1) \): scalar erase gate (or erase strength).
- \( c_t = \sigma(w_c^\top x_t + b_c) \in (0,1) \): scalar target / write gate.
- Optional decoupling of erase and write (important for retrieval performance).

The forget gate is typically of the form used in modern linear RNNs (exponential or softplus parameterization with learnable scales).

### 5.2 Projections and Normalization

- Queries, keys, and values are linear projections of the input \( x_t \).
- Each is followed by a short causal depthwise convolution and a SiLU activation.
- Then \( \ell_2 \)-normalized: \( q_t, k_t \in \mathbb{R}^{d_k} \), \( v_t \in \mathbb{R}^{d_v} \).
- Typical head dimensions: \( d_k = d_v = 128 \).

### 5.3 Readout

\[
\tilde{h}_t = S_t q_t
\]

Gated by an output gate \( o_t = \sigma(W_o x_t + b_o) \), then RMSNorm and a final projection:

\[
h_t = W_{\mathrm{out}} \, \mathrm{RMSNorm}(o_t \odot \tilde{h}_t)
\]

### 5.4 Chunkwise Parallel Training

Sequences are split into chunks. Inside a chunk the updates are solved via a small linear system involving the Gram matrix of (decay-scaled) keys and values. The memory couples to the chunk through scalar probes \( p_r = v_r^\top S_0 \hat{k}_r \) rather than full vectors. This yields efficient parallel training while remaining exact for the recurrent recurrence.

Complexity is linear in sequence length.

## 6. Theoretical Analysis

### 6.1 Markov Chain View

Under i.i.d. inputs the vectorized state follows a time-homogeneous Markov chain. The expected state obeys:

\[
\mathbb{E}[s_{t+1}] = (I - \beta \bar{A}) \mathbb{E}[s_t] + \beta \bar{b}
\]

where \( \bar{A} = \mathbb{E}[a a^\top] \succ 0 \) and \( \bar{b} = \mathbb{E}[c a] \).

The fixed point is the least-squares solution \( s^{\mathrm{LS}} = \bar{A}^{-1} \bar{b} \). The mean converges geometrically to \( S^{\mathrm{LS}} \).

A unique stationary distribution \( \pi_\beta \) exists. The law of the state converges geometrically to \( \pi_\beta \).

### 6.2 Memory Norm Bounds

In the non-expansive regime (\( \kappa = \beta \max_i \|a_i\|^2 \le 1 \)):

\[
\mathbb{E}_{\pi_\beta}[\|S\|_F^2] \le \frac{\mathbb{E}[c^2]}{\lambda_{\min}(\bar{A})}
\]

For \( S_0 = 0 \) the running expected norm is bounded by four times this quantity. The bound is independent of sequence length.

These bounds guarantee stable learning and proper gradient flow without additional normalization of the memory state.

### 6.3 Additional Properties

- Geometric convergence of the mean to the least-squares solution.
- Covariance of the stationary distribution scales linearly with the step size \( \beta \).
- Fejér monotonicity in the consistent (under-capacity) case.
- The forget gate further contracts the memory.

## 7. Experimental Results

Models were trained at scales including approximately 400M parameters / 40B tokens and 1.5B parameters / 100B tokens (FineWeb-Edu).

Comparisons include:
- Gated DeltaNet (GDN)
- Kimi Delta Attention (KDA)
- Mamba-3
- Gated DeltaNet-2 (GDN-2)
- mLSTM (from xLSTM)

**Key findings** (from the paper):
- KronLSTM is competitive with or outperforms the listed linear-attention models.
- Particularly strong on long-context benchmarks (RULER, needle-in-a-haystack, real-world recall).
- Best or second-best average accuracy on commonsense reasoning and real-world recall tasks (both pure linear and hybrid with sliding-window attention).
- On certain RULER tasks it is the only model that retrieves needles beyond the sliding-window length in hybrid settings.
- Four 1.5B checkpoints released, pretrained on 100B tokens.

Ablations confirm the value of the learned write (target) gate and of decoupling erase from write.

## 8. Implementation Resources

- **Official code**: https://github.com/NX-AI/KronLSTM  
  Flash-linear-attention compatible kernels. Includes chunk and fused-recurrent modes. See `fla/layers/kronlstm.py` and the ops README.

- **Models**: https://huggingface.co/collections/NX-AI/kronlstm  
  Includes 1.5B models (e.g., KronLSTM-1.5B-100B).

- **Visualization**: https://kron-lstm.vercel.app/ (community deep-dive walkthrough referenced on X).

- **Paper sources**:
  - arXiv PDF: https://arxiv.org/pdf/2610.26834
  - HTML: https://arxiv.org/html/2610.26834
  - OpenReview: https://openreview.net/forum?id=2XDUbuZOTH

## 9. Guidance for Local Implementation and Research

Agents can implement KronLSTM independently using the following steps:

1. Start from an existing linear-attention or mLSTM codebase (or the official KronLSTM repository).
2. Implement the core update:
   - Compute residual \( r = v^\top (S F) k - c \)
   - Apply the rank-one correction \( -\beta r \, v k^\top \) after the forget gate.
3. Add the three gates: vector forget (key-side), scalar \( \beta \), scalar \( c \). Use sigmoid or softplus parameterizations.
4. Normalize keys and values to unit length. This keeps the update in the non-expansive regime when \( \beta \le 1 \).
5. Implement chunkwise training via the Gram-system solve described in the paper (or port the official kernels).
6. Verify the theoretical properties on synthetic data: residual contraction, bounded memory norm, reduced interference under orthogonal keys or values.
7. Compare against Gated DeltaNet baselines on long-context retrieval tasks (RULER-style).

**Research directions**:
- Hybrid architectures (KronLSTM + sliding-window or full attention layers).
- Multi-scale or hierarchical memory.
- Application to non-language domains (time series, robotics, vision).
- Hardware-specific kernel optimization.
- Analysis of the stationary distribution under realistic (non-i.i.d.) token statistics.
- Combination with sparse or paged memory extensions.

All claims above are grounded in the cited paper. Agents should read the full paper and official code for exact hyper-parameters, gate parameterizations, and numerical details.

## 10. Exhaustive Reference List

1. Hartl, A.-R., Zólyomi, L., List, M., Klambauer, G., Böck, S., & Hochreiter, S. (2026). Kronecker Delta Rule for Long Context Linear Attention. arXiv:2610.26834. https://arxiv.org/abs/2610.26834
2. Beck, M., et al. (2024). xLSTM: Extended Long Short-Term Memory. arXiv:2405.04517. https://arxiv.org/abs/2405.04517
3. Hochreiter, S., & Schmidhuber, J. (1997). Long short-term memory. *Neural Computation*, 9(8), 1735–1780. https://doi.org/10.1162/neco.1997.9.8.1735
4. Katharopoulos, A., et al. (2020). Transformers are RNNs: Fast Autoregressive Transformers with Linear Attention. ICML. https://arxiv.org/abs/2006.16236
5. Yang, S., Kautz, J., & Hatamizadeh, A. (2025). Gated Delta Networks: Improving Mamba2 with Delta Rule. ICLR. https://arxiv.org/abs/2412.06464
6. Hatamizadeh, A., et al. (2026). Gated DeltaNet-2. arXiv:2605.22791. https://arxiv.org/abs/2605.22791
7. Gu, A., & Dao, T. (2023). Mamba: Linear-Time Sequence Modeling with Selective State Spaces. arXiv:2312.00752. https://arxiv.org/abs/2312.00752
8. Schlag, I., et al. (2021). Linear Transformers Are Secretly Fast Weight Programmers. ICML. https://arxiv.org/abs/2102.11174
9. Widrow, B., & Hoff, M. E. (1960). Adaptive switching circuits.
10. Official KronLSTM repository: https://github.com/NX-AI/KronLSTM
11. Official GatedDeltaNet repository: https://github.com/NVlabs/GatedDeltaNet
12. Hugging Face models collection: https://huggingface.co/collections/NX-AI/kronlstm

---

*Report prepared in Simplified Technical English for machine ingestion. All mathematical statements follow the source paper. Agents should verify details against the primary sources listed above.*