---
source_url: local ingest (no URL recorded)
ingested: 2026-11-19
sha256: 734ebc4b74e31a26a7c7703d6583eaa23f823cf2c9bc4394d5c40b22faf835e1
---
# Outrageously Small Neural Networks on Single-Core AMX

**Source:** `https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/resolve/main/paper.pdf`
**Author:** Greg Diamos
**Date:** 2026-09-07
**Model:** amx-reasoning-v1-instruct (3.65M active parameters)

---

## 1. Core Claim

On one core of an Intel Xeon Silver 4514Y (Emerald Rapids), a 3.65M-active-parameter model with block-routed MoE performs in-context induction at 93% against 7% chance after nine hours of training, keeps improving out to 4.91B tokens with no observed floor, and after four rounds of post-training answers 25% of DROP exactly.

## 2. Hardware Constraints (Section 3)

- **Machine:** Single core, Intel Xeon Silver 4514Y, bf16 through oneDNN
- **GEMM must perform ≥ 70 MFLOP** (~40µs) to clear 1,500 GF/s; below that a fixed ~20µs cost dominates
- **Efficient contour:** MN ≥ 150,000
- **Dispatch floor:** 1.4-1.5µs for 4×4 matmul
- **Key insight:** The number of GEMM calls is itself a first-order cost. An MoE issuing one small GEMM per token would spend its entire budget in dispatch.

## 3. Architecture (Section 3.1)

- **Body:** Six layers interleaving sliding-window attention (window 256) with linear attention: [lin, swa, swa, lin, swa, lin]
- **Expert banks:** Sit on the three linear-attention layers
- **Vocabulary:** 16,384 with tied readout
- **Loss:** Sampled softmax with 128 unigram negatives and −log(Kq) importance correction

### Configurations (Table 2)

| Model | d_model | d_ff | E | Active params | Stored params |
|---|---|---|---|---|---|
| dense-112 | 384 | 112 | — | 1,323,744 | 1,323,744 |
| dense-384 | 384 | 448 | — | 3,646,176 | 9,911,520 |
| MoE E=32 | 384 | 112 | 32 | 3,646,212 | 21,173,472 |
| MoE E=128 | 384 | 112 | 128 | 3,646,320 | 58,442,976 |
| MoE E=1024 | 384 | 112 | 1024 | 3,647,328 | 406,291,680 |
| 4-day (dense) | 256 | 640 | — | 3,315,552 | — |

### Block-Routed MoE (Section 3.2)

Per layer, per routing block of R=256 consecutive tokens:

```
h = RMSNorm(x) ∈ R^{R×d}
s = state(h) ∈ R^d
ℓ = s W_router ∈ R^E
(g, i) = top_k(ℓ)
y = Σ g_j MLP_{i_j}(h)
```

**Expert concatenation:** All k selected experts see the same input block, so the k down-projections concatenate into one matrix and the sum becomes a single GEMM. With R=256, one routing block of one layer is a matmul large enough to sit on the efficient side of the frontier.

### The Budget Law (Section 3.3)

```
E ≤ Nk / (τ P_e)
```

Where N = training tokens, k = experts per block, E = bank size, P_e = parameters per expert, τ ≈ 502 (tokens per parameter needed). A corollary: the ratio of tokens per expert parameter to tokens per dense parameter is k²/E, so E=k² trains each parameter as well as the dense model it replaces.

## 4. Data Mixture (Section 4)

### Foundation phase (2.946B tokens)
- github_code (Nemotron-Pretraining-Code-v2): 39.9%
- web (Nemotron-CC-v2.1): 29.5%
- code_reasoning (OpenCodeReasoning): 14.2%
- math (Nemotron-CC-Math-v1): 12.5%
- instruct_sft (Nemotron-Post-Training-v1): 0.7%
- short_sft (Dolly, Alpaca-cleaned): 0.2%
- Synthetic tasks (induct, shift, add): 3.0%

### Reasoning anneal (1.964B tokens)
- code_reasoning jumps to 75.1%
- All other natural-language/code sources reduced

### Key insight: This regime is distillation
Every NL and code source is a curated artefact produced with the help of large models. Training a 3.3M-active-parameter model on these corpora is distillation — the large models did their work upstream.

## 5. Capability Emerges at 259M Tokens (Section 5)

At E=128, after ~9 hours on one core:
- **Induction:** 93% (vs 7% chance)
- **Shift:** 90% (vs 7% chance)
- **Add (two-digit):** 47% (vs 23% chance)
- **Mean:** 77% (vs 12% chance)

**E=1024 stores 7× parameters of E=128 and loses to it on every task.** Router degenerated. Expert utilisation: 667-796 of 1024 vs 118-122 of 128.

**Two measurement traps:**
1. Uniformly drawn token IDs: median frequency 0, never appears 83.5% of time. Redrawing by corpus frequency moved OV rank from 42,138 to 152.
2. Early eval ran tasks absent from training mixture; all scored 0%, below chance.

## 6. Loss Does Not Saturate at 4.9B Tokens (Section 6)

Dense model, 3,315,552 active params, ~4 days, 1,481 tokens per active parameter (~74× Chinchilla ratio).

| Tokens | Phase | Train loss |
|---|---|---|
| 0.31B | foundation | 3.8931 |
| 0.92B | foundation | 3.4628 |
| 1.53B | foundation | 3.4305 |
| 2.15B | foundation | 3.3150 |
| 2.76B | foundation | 3.2163 |
| 3.07B | reasoning anneal | 2.9616 |
| 3.68B | reasoning anneal | 2.4583 |
| 4.30B | reasoning anneal | 2.3193 |
| 4.60B | reasoning anneal | 2.2779 |
| 4.91B | reasoning anneal | 2.2452 |

Slope of final 1B: −0.123 nats per billion tokens. Still descending. Ended for scheduling reasons, not convergence.

## 7. Post-Training Compounds (Section 7)

The pretrained model is unusable as-is. Four successive rounds each moved the evaluation:

| Round | Method | Failure addressed | Effect |
|---|---|---|---|
| 0 | Pretrained | — | absorbing state in ~5 tokens; Dolly F1 0.3% |
| 1 | Instruction SFT | cannot stop or generate | stop-on-EOT 0→52.5%; F1 0.3→12.8% |
| 2 | QA SFT | no extractive skill | EM 0→13.9%, but 57.7% over-abstention |
| 3 | Abstention rebalance | refuses when it knows | over-abstention 57.7→19.8% |
| 4 | Vocabulary fix | junk-token answers | EM 15.3→18.2%; F1 19.6→23.2% |

**Round 1:** Pretrained model is well-calibrated under teacher forcing (top-1 accuracy 43.4%, perplexity 19.8, P(BOS)=0.9948 at true document ends), but degenerate the moment it conditions on its own output. Enters absorbing state within ~5 free-running tokens with entropy 0.0005 and p(top-1)=1.0000. No decode-time intervention reaches it. A no-repeat 3-gram ban escapes the basin 100% of the time by construction and moves Dolly F1 from 0.3% to 1.0% — zero to zero. Only training fixed it.

**Round 2:** Extractive skill at cost of over-refusal. EM 0→13.9%, refused on 57.7% of answerable questions.

**Round 3:** Reweighting unanswerable fraction cut over-abstention to 19.8%. Stacking QA on top of instruction-tuned (not base) model won on every column.

**Round 4:** Vocabulary fix (see Section 8.4), worth 2.9 points of exact match.

### Final QA performance (greedy decoding, Table 7)

| Source | n | EM | F1 | Over-abstain | Missed abstain |
|---|---|---|---|---|---|
| DROP | 200 | 25.0% | 27.3% | 0.0% | — |
| SQuAD v2 | 200 | 18.1% | 24.2% | 31.2% | 62.9% |
| Dolly | 79 | 1.3% | 11.1% | 30.4% | — |
| All | 479 | 18.2% | 23.2% | 16.1% | 62.9% |

## 8. What Had To Be Fixed (Section 8)

### 8.1 Expert collapse to 1

Every MoE layer read participation ratio exactly 1.0 out of 384, with top-1 channel share 0.998-0.999. The MoE branch was projected to a line. Router input has varying part worth 0.4-0.7% of norm, so router is constant function. All E experts see same rank-one input and learn same scalar function.

**Fix:** Budget law E ≤ Nk/(τP_e). At E=128 the run needed 2.07B tokens and received 259M.

### 8.2 Growing the expert bank

Zero-initialised insertion fails under top-k. Inserted row participates in ranking and displaces k-th ranked expert, changing output even though new expert contributes nothing (discrepancy of 0.18 on bit-equality test).

**Fix:** Growth by splitting — double bank by duplicating every expert bit-for-bit and jittering router rows. Net2Net sense, function-preserving. Start at E_start=k so layer begins as gated dense MLP useful before routed. Reach E_max at 60% of schedule.

**Margin gate:** g_i = σ_i − σ_{k+1} renormalised over selected set. Worth 0.079 nats on its own.

### 8.3 Routing statistic dominates

Windowed routing vs prefix mean: 4.431 → 4.041 (about two standard deviations), only config surpassing width-matched dense on val_flat.

**Shuffle ablation:** Permute per-block expert assignments, holding multiset fixed — costs exactly 0.0000 nats. Expert identity matters more than ever, expert placement does not matter at all.

**Explanation left standing (untested):** Prefix mean is a different statistic at every position — block 1 averages one block, block 15 averages fifteen — so router meets within-sequence distribution shift that windowed mean does not have. This is routing consistency, not resolution.

### 8.4 Untrained vocabulary rows are decode-time attractors

Before fix: 'ballo' and 'Frequently' were 29% of all DROP answers, 39% of numeric-reference rows produced no digit. Both are single tokens with corpus count exactly zero.

**Mechanism:** Negatives drawn from unigram proposal q ∝ count^0.75, so zero-count row never sampled, never receives downward gradient, keeps whatever initialisation. Over 20 DROP prompts, argmax is zero-count row in 11. Best zero-count logit avg 1.741, best trained logit 2.646, but median trained logit avg −7.866. Untrained rows at ≈0, trained-but-wrong rows at ≈−7.9. When nothing trained is positive, argmax falls through to untrained row.

**Flooring at 10^-10 was wrong by 7 orders of magnitude.** Unseen row q = 1.25×10^-12, or 0.8 expected draws across entire run.

**Count threshold at 32:** Removes 800 rows (4.9% vocab), makes exactly one answer unreachable (0.05%). Effect on DROP: no-digit answers fall 30→17→8→2→1 at thresholds 0,1,4,10,32. EM 15.3→18.2%, F1 19.6→23.2%.

**Author quote:** "16k BPE + sampled softmax + ban list is a pile of hacks."

## 9. Key Lessons

1. **Participation ratio** caught expert collapse — loss curve was silent
2. **Permutation ablation** (random expert reassignment, observe loss) — minutes, would have caught expert collapse on day one
3. **Token-frequency histogram** of eval probe — caught zero-count vocabulary attractors
4. **Printed generations beside the score** — "ballo" reads as a bug, not a weak model
5. **The score said "DROP F1 20.7%"** which reads as a weak model. The generations said "ballo" which reads as a bug. Those are different problems with different fixes, and at this scale the number alone could not tell them apart.

## 10. Limitations

- Equal tokens, not equal time. Dense model sees 2.2× more tokens than MoE under time budget.
- Best MoE and best instruction-tuned model are not the same model.
- Validation is noisy.
- 25% EM on DROP is weak by contemporary standards.
- Single hardware target, single seed.

## 11. References

[1] Phi-3 technical report
[2] OpenCodeReasoning
[3] Longformer
[4] Scheduled sampling (Bengio et al.)
[5] Neural probabilistic language model
[6] Net2Net
[7] Unified scaling laws for routed language models
[8] Free Dolly
[9] DeepSeekMoE
[10] LLM.int8()
[11] DROP benchmark
[12] TinyStories
[13] Switch transformers
[14] GPTQ
[15] llama.cpp
[16] Efficient training of BERT
[17] Mamba
[18] Distilling the knowledge in a neural network
[19] Chinchilla
[20] Neural text degeneration (Holtzman et al.)
[21] LoRA
[22] Intel AMX spec
[23] Very large target vocabulary for NMT
[24] Mixtral of experts
[25] Scaling laws (Kaplan et al.)
[26] Transformers are RNNs
[27] GShard
[28] Speculative decoding
[29] BASE layers
[30] word2vec negative sampling
[31] Scaling data-constrained LMs
[32] SQuAD unanswerable
[33] Outrageously large neural networks (Sparsely-gated MoE)
[34] Nemotron-CC
[35] RoFormer
[36] Tokenformer
[37] Learning to grow pretrained models
[38] TinyML
[39] Unlikelihood training
[40] Roofline performance model
[41] RMSNorm
[42] TinyLlama
[43] Mixture of experts with expert choice routing

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
