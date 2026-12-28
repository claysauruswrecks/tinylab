---
title: KronLSTM — Kronecker Delta Rule for Long Context Linear Attention
created: 2026-12-28
updated: 2026-12-28
type: concept
tags: [linear-attention, delta-rule, xlstm, recurrent, long-context, associative-memory, kronlstm, nxAI-2026]
sources: [raw/articles/kronlstm-kronecker-delta-rule-report-2026.md]
confidence: high
state: current
---
---
# KronLSTM — Kronecker Delta Rule

**arXiv: 2610.26834v1** [cs.LG], 19 Oct 2026
**Authors:** Anamaria-Roberta Hartl*, Levente Zólyomi*, Michael List, Günter Klambauer, Sebastian Böck, Sepp Hochreiter (* equal contribution) — Institute for Machine Learning, JKU Linz; NXAI GmbH, Linz (affiliations per report; author list API-verified)
**Code:** https://github.com/NX-AI/KronLSTM (MIT, created 2026-10-19; Triton kernels + PyTorch layer, flash-linear-attention compatible)
**Models:** https://huggingface.co/collections/NX-AI/kronlstm (4 checkpoints, see below)
**OpenReview:** https://openreview.net/forum?id=2XDUbuZOTH — **ICLR 2027 submission #25475: REJECTED (decision 2026-12-17)** — see Caveats

A recurrent linear-attention architecture extending the xLSTM family. Its update rule — the **Kronecker Delta Rule** — corrects a *scalar* key-value association along a single rank-one direction instead of a full vector residual, which reduces interference with stored associations. Memory dynamics form a Markov chain with bounded expected norm, so no extra normalization or stabilization of the memory state is required.

> **Status caveat (verified 2026-12-28).** The source report presents the work neutrally and links the OpenReview forum without mentioning the outcome. The forum shows an ICLR 2027 **Reject** decision. Reviewer/meta-review concerns are recorded under Caveats below. Treat empirical claims as author-reported and not peer-reviewed-accepted.

## The Kronecker Delta Rule

Memory `S_t ∈ R^{d_v × d_k}`. Baseline Hebbian update grows without bound: `S_{t+1} = S_t + v_t k_tᵀ`, `h_t = S_t q_t`. Standard delta rule (DeltaNet) corrects the full vector residual:

```
S_{t+1} = S_t − β_t (S_t k_t − v_t) k_tᵀ = S_t (I − β_t k_t k_tᵀ) + β_t v_t k_tᵀ
```

KronLSTM instead corrects the **scalar** association `v_tᵀ S_t k_t` toward a target scalar `c_t` (paper Eq. 3, verified verbatim):

```
S_{t+1} = S_t − β_t (v_tᵀ S_t k_t − c_t) v_t k_tᵀ
        = S_t − β_t (v_tᵀ S_t k_t) v_t k_tᵀ   +   β_t c_t v_t k_tᵀ
              [erase]                              [write]
```

**Vectorized form.** With Kronecker feature `a_t = k_t ⊗ v_t = vec(v_t k_tᵀ)` and `s_t = vec(S_t)`:

```
s_{t+1} = (I − β_t a_t a_tᵀ) s_t + β_t c_t a_t
```

This is the classic delta/LMS rule (Widrow & Hoff 1960) applied to the Kronecker feature. Equivalences (report §3.5, consistent with paper and reviewer discussion): gradient descent on `½(vᵀSk − c)²`; relaxed Kaczmarz/projection on the hyperplane `⟨v kᵀ, S⟩_F = c`.

**Why less interference.** Delta-rule interference depends only on key overlap. Kronecker-rule interference on a stored pair `(k_i, v_i)` is

```
Δ(v_iᵀ S k_i) = −β_t (v_tᵀ S_t k_t − c_t) (v_iᵀ v_t) (k_tᵀ k_i)
```

— it requires overlap in **both** key and value directions. Orthogonality in either direction protects the stored association (paper Eq. 5, confirmed by reviewer summary).

**Properties** (paper §2.2 + Properties section; report §4.4):
- *Error correction*: re-presenting a pair gives residual `(v_tᵀ S_t k_t − c_t)(1 − β_t‖a_t‖²)` — contracts for `0 < β_t < 2/‖a_t‖²`; the Newton step `β_t = 1/‖a_t‖²` meets the target in one update.
- *Capacity*: each triple `(k_t, v_t, c_t)` imposes one linear constraint `a_tᵀ s = c_t` on the `d_k d_v` entries of `S`; up to `d_k d_v` associations stored exactly when Kronecker features are linearly independent (verified verbatim, paper Properties).
- *Target semantics*: `c_t ≡ 1` stores the association at unit strength, `c_t = 0` erases it; `c_t` may be input-dependent (a gate).
- *Minimality*: the Newton step is the unique minimal-norm correction satisfying the scalar constraint (report claim; consistent with reviewer's "minimal corrections" note).

## Gated Architecture

Paper's reparameterization (verified, paper §2.2): choosing target `c̃_t = c_t/β_t` removes the step size from the write, so **β_t alone determines erase and c_t alone determines write**. KronLSTM uses this form with both computed from the input as gates. Gated update (report §5.1; matches paper structure):

```
S_{t+1} = S_t F_t − β_t (v_tᵀ (S_t F_t) k_t) v_t k_tᵀ + c_t v_t k_tᵀ
```

- `F_t = diag(f_t)`: diagonal vector forget gate acting on the **key** dimension — memory decays from the right as `S_t F_t` (verified verbatim, paper). Exponential/softplus parameterization with learnable scales.
- `β_t = σ(w_βᵀx_t + b_β) ∈ (0,1)`: scalar erase gate.
- `c_t = σ(w_cᵀx_t + b_c) ∈ (0,1)`: scalar target/write gate.
- `decouple_erase` (on by default in the official layer, verified in repo README): takes β_t off the write so it gates erase only.

**Official kernel form** (repo README, verified): `y_t = k_tᵀ D_t S_{t−1} v_t` with `D_t = Diag(e^{g_t})`, decay `g_t ≤ 0` per key dimension or per head; `u_t = β*_t (c_t‖v_t‖² − y_t)` with `β*_t = s β_t/‖v_t‖²`, `s = 2` under `allow_neg_eigval` else `s = 1`; `S_t = D_t S_{t−1} + u_t k_t v_tᵀ`; readout `o_t = scale · q_tᵀ S_t`. Unit-norm keys and queries. Note: the report's §5.1 form and the repo's kernel form are consistent reparameterizations (the repo normalizes the step by `‖v_t‖²`); the repo is authoritative for implementation.

**Projections** (report §5.2): q/k/v are linear projections followed by a short causal depthwise convolution + SiLU, then ℓ2-normalized. (Unit-norm q/k verified in repo; conv+SiLU and value normalization are paper-reported. Value ℓ2 normalization matters — see Caveats.) Head dims `d_k = d_v = 128` per report — **unverified** against paper text.

**Readout** (report §5.3): `h̃_t = S_t q_t`, output gate `o_t = σ(W_o x_t + b_o)`, then `h_t = W_out · RMSNorm(o_t ⊙ h̃_t)`.

**Chunkwise parallel training** (report §5.4 + repo): on `vec(S)` the rule is the gated delta rule with key `vec(k_t v_tᵀ)`, so training reuses the **chunkwise WY/UT form of GDN-2 and KDA** without ever forming the KV-dimensional (`d_k·d_v`) keys (verified in repo README). Memory couples to a chunk through scalar probes `p_r = v_rᵀ S_0 k̂_r` rather than full vectors (report; the chunkwise formulation was strengthened during rebuttal — paper §2.3, Appendix A5 per author comment). Complexity linear in sequence length.

## Theory (verified against paper)

- **Theorem 1** (unbiased mean and steady state): under i.i.d. inputs the vectorized state is a time-homogeneous Markov chain; `E[s_{t+1}] = (I − βĀ) E[s_t] + βb̄` with `Ā = E[aaᵀ] ≻ 0`, `b̄ = E[ca]`. Unique fixed point is the least-squares solution `s^LS = Ā⁻¹b̄`; the mean converges geometrically at rate `r = max_k |1 − βλ_k(Ā)| < 1`; a unique stationary distribution `π_β` exists.
- **Theorem 2** (memory norm bound): in the non-expansive regime `κ = β max_i ‖a_i‖² ≤ 1`, the steady-state expected Frobenius norm is bounded (report: `E_π[‖S‖_F²] ≤ E[c²]/λ_min(Ā)`); started at `S_0 = 0`, every iterate satisfies the bound up to a transient factor that "decays geometrically from 4 to 1" (verified wording) — i.e., the running expected norm is bounded by ~4× the steady-state bound, independent of sequence length.
- With ℓ2-normalized keys/values and sigmoid β, `β‖k‖²‖v‖² = β < 1` ⇒ non-expansive (verified, paper).
- Report §6.3 extras (geometric convergence, covariance ∝ β, Fejér monotonicity in the consistent case, forget gate further contracts): paper-level claims; Fejér monotonicity not located in main text (possibly appendix) — treat as reported.
- **Assumption caveat (from meta-review):** the stability analysis assumes **independent inputs**; behavior under realistic (non-i.i.d.) token statistics is open (also listed as a research direction in the report).

## Experiments (verified against paper; author-reported)

- **Scale**: main results 1.5B params / 100B tokens, FineWeb-Edu, Llama2 tokenizer, 8K training context (throughput advantage emerges from 8K). 400M-size experiments in Appendix A6 (reviewer confirms 3 seeds, Table A1). Report's "400M / 40B tokens": the 400M scale is confirmed; the **40B token figure is unverified** (not found in main text).
- **Baselines**: Gated DeltaNet (GDN), Kimi Delta Attention (KDA), Mamba-3, Gated DeltaNet-2 (GDN-2), mLSTM (xLSTM). Pure-linear and SWA-hybrid (window 2048, 5:1 linear:SWA ratio) variants.
- **Table 1** (1.5B/100B, Avg-6 commonsense + LAMBADA ppl): KronLSTM **59.72** Avg-6 / **11.72** ppl (linear; best Avg-6 and lowest ppl; best on 5/6 tasks) vs KDA 58.12, GDN-2 57.94, GDN 57.73, Mamba-3 57.31, mLSTM 57.18. Hybrid: KronLSTM **59.56** / **11.18** (best on 4/6 tasks).
- **Real-world recall** (Arora et al. 2024 suite: SWDE, SQuAD, FDA, TriviaQA, NQ, DROP; 2K context): KronLSTM best average in both settings — 30.31 linear, 37.40 hybrid (best on 3/6 tasks each).
- **RULER NIAH** (eval at 4k/8k/16k): hybrid baselines track the fraction of context covered by their attention window (≤ 51.8/26.6/12.6 at 4k/8k/16k); Mamba-3 and mLSTM drop to zero at 16k. KronLSTM exceeds these on average at all lengths and is best on all six tasks at 16k — exception S1 (residual accumulation on repeated keys). Report's "only model retrieving needles beyond sliding-window length in hybrid settings" is supported (paper + author rebuttal: "the only one exceeding window coverage on S1").
- **State tracking**: erase gate `β_t = 2σ(wᵀx + b) ∈ (0,2)` following Grazzi et al. 2025; parity, S₃ permutation, modulo tasks vs GDN and Mamba-3 (verified, paper §3.4).
- **Context extension**: branch the 1.5B run at 75B tokens, train remaining 25B at 32K context on a ProLong-64K mixture; token-matched comparison vs GDN-2. KronLSTM keeps its lead and is better on 5/6 recall tasks (verified). Reviewer-cited Table A3: after 32K extension at 16K, S3/MQ/MV = 41.8/21.5/30.1 vs GDN-2 7.4/7.4/8.9.
- **Stress test** (Fig. 2): mLSTM unstable at high learning rates (gradient-norm spikes); KronLSTM stable (paper-reported).
- **Ablations**: learned write (target) gate and erase/write decoupling help (report; reviewer 1fWh credits "write-rule ablations" as useful evidence). Normalization ablation is mixed — see Caveats.
- **Author-rebuttal additions** (author-reported, post-decision): softmax hybrid lifts RULER averages to 78.1/69.3/53.2 at 4k/8k/16k (vs SWA hybrid 53.6/26.6/14.5); at 16k KronLSTM 53.2 vs GDN-2 51.4 vs KDA 35.6; Theorem 2 extended to KronLSTM (Appendix A2.6.7).

## Released Models (verified against HF collection)

| Checkpoint | Layers | Context |
|---|---|---|
| KronLSTM-1.5B-100B | 24 KronLSTM | 8K |
| KronLSTM-1.5B-100B-32k | 24 KronLSTM | 32K (continued) |
| KronLSTM-SWA-1.5B-100B | 20 KronLSTM + 4 SWA | 8K |
| KronLSTM-SWA-1.5B-100B-32k | 20 KronLSTM + 4 SWA | 32K (continued) |

All 1.5B, pretrained on 100B tokens (report's "four 1.5B checkpoints" ✓).

## Caveats and Discrepancies

1. **ICLR 2027 Reject** (submission #25475, decision 2026-12-17) — omitted by the source report. Meta-review (AC 7vji): "The advantage over KDA was small at the longest RULER context, and the stability analysis still assumes independent inputs"; open question of when preserving old associations outweighs overwriting difficulty. **Do not cite as accepted work.**
2. **No measured efficiency comparisons** (reviewer Zowy): no training-throughput, inference-latency, or memory-footprint measurements — a gap for a long-context architecture paper claiming linear cost.
3. **Normalization ablation is mixed** (Table A2, reviewer-reported): removing value ℓ2 normalization drops NIAH@4K 59.5 → 39.6, but *improves* real-world recall and NIAH@8K (30.3/30.5 → 31.3/32.7). How much of the advantage comes from the update rule vs normalization choices is unresolved.
4. **Report vs paper details**: "40B tokens" for 400M unverified; `d_k = d_v = 128` unverified; report says "best or second-best average" where the paper claims strictly best Avg-6 in both settings (report is conservative — fine).
5. **Theory assumption**: i.i.d. input assumption in stability analysis (meta-review); non-i.i.d. behavior open.
6. **Visualization** https://kron-lstm.vercel.app/ (community walkthrough referenced on X): not verified.
7. Report cites KDA as "Kimi Team et al. (2025)" with no ID — the KDA architecture appears in Kimi Linear, arXiv:2510.26692 (API-verified; not yet in arxiv-index as a row). DeltaNet-parallelization citation resolves to arXiv:2406.06484 (already indexed).

## Relevance to tinylab

- Latest entry in the delta-rule family that is core tinylab lineage (arxiv-index section 1: DeltaProduct, Gated DeltaNet, DeltaNet). KronLSTM's contribution is the *scalar-association* correction — interference requires key **and** value overlap — positioned between GDN (scalar decay gate) and GDN-2 (decoupled channel-wise erase/write).
- The Kronecker-feature view explains why GDN-2/KDA chunkwise WY/UT kernels apply unchanged: the rule is a gated delta rule on `vec(k_t v_tᵀ)`. Useful if we ever need KV-dimensional keys (we don't — we avoid forming them).
- Bounded memory **without normalizer state** contrasts with xLSTM's normalizer/stabilizer machinery; relevant to SSD re-inject stability questions (our gradient-flow debugging found 5.3% dead gradients structurally on a fresh model — a rule with provably bounded state is an attractive baseline).
- Official fla-compatible Triton kernels + 4 open 1.5B checkpoints make reproduction cheap; the SWA-hybrid (20+4 layers) matches our linear+SWA hybrid pattern ([[hybrid-fast-slow-memory]], [[sliding-window-vs-linear-attention]]).
- Reviewer caveats (no efficiency measurements; normalization sensitivity) are exactly the experiments a tinylab-scale reproduction should add.

## Related

- [[gated-deltanet-2]] — decoupled erase/write; KronLSTM builds on its chunkwise form
- [[linear-attention]] — the broader category
- [[fast-weight-programmers-and-linear-transformers]] — FWP/delta-rule family overview
- [[fast-weight-programmer-historical-lineage]] — delta rule lineage (Schmidhuber → DeltaNet)
- [[hybrid-fast-slow-memory]] — fast/slow memory hybrid pattern
- [[sliding-window-vs-linear-attention]] — hybrid layering question