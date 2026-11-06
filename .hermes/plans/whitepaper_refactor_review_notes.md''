# FastSimCoT Whitepaper Review — Critical Findings

**Date:** 2026-10-23
**Reviewer:** Subagent audit
**Scope:** Full cross-reference of whitepaper against source code, training logs, and training scripts

---

## 1. FACTUAL ERRORS (Must Fix Before Any Rewrite)

### 1.1 FastSimCoT-v3 Val Loss — Fabricated / Wrong

| Claim in Paper | Actual Value (from log) | Severity |
|---|---|---|
| Val loss: **0.0003** | Best val loss: **2.0197** (step ~1500) | **CRITICAL** |

The paper claims v3 achieves val loss 0.0003. The actual log shows the best val loss was 2.0197 at step ~1500, and the final checkpoint at step 3000 had val loss 2.9336. The claimed value is off by a factor of ~6,700×. There is no val loss checkpoint near 0.0003 in the log.

**Correction:** Report actual best val loss of 2.0197.

### 1.2 v3 Training Dynamics — Fabricated Checkpoint Data

| Claim in Paper | Actual Value (from log) |
|---|---|
| Step 0: 9.06 | Actual Step 0: 9.2872 (loss), first val loss at step 500: 9.0621 |
| Step 5,000: 2.02 | Paper never ran to step 5,000 (max was 3,000) |
| Step 10,000: 0.0024 | Paper never ran to step 10,000 |
| Step 20,000: 0.0008 | Paper never ran to step 20,000 |
| Step 30,000: 0.0003 | Paper never ran to step 30,000 |

The paper invents checkpoint data at steps 5,000–30,000 that were never computed. The v3 run stopped at step 3,000.

**Correction:** Report only the 5 val loss checkpoints that actually exist in the log (steps 500, 1000, 1500, 2000, 2500).

### 1.3 SimCoT + LS Val Loss — Wrong

| Claim in Paper | Actual Value (from log) |
|---|---|
| Val loss: **0.0655** | Best val loss: **1.9960** |

The paper claims SimCoT + LS achieves val loss 0.0655. The actual SimCoT training log shows best val loss of 1.9960 at step ~800. The 0.0655 value matches v4's best val loss (0.0616) — it appears the paper may have confused or misattributed the v4 result to SimCoT + LS.

**Correction:** Report actual SimCoT + LS best val loss of 1.9960.

### 1.4 SimCoT Throughput — Overstated

| Claim in Paper | Actual Value (from log) |
|---|---|
| 48,000 tok/s | Actual: **~37,000–43,000 tok/s** (settled ~38,000) |

The paper claims 48k tok/s for SimCoT. The actual throughput in the log starts at ~59k but quickly drops and stabilizes around 37–43k tok/s. The highest sustained throughput is ~43k, not 48k.

**Correction:** Report ~40k tok/s as the sustained throughput.

### 1.5 AMX v0 — No Empirical Evidence

The paper claims:
- Val loss: 3.5 (collapsed)
- Throughput: 60k tok/s
- Params: 12M
- Score: 0.0007

**None of these values appear in any training log.** There is no AMX v0 training log in the workspace. The AMX v0 baseline is described entirely from memory/estimation with no log data to support any of these numbers.

**Correction:** Either provide the AMX v0 training log or remove/qualify all AMX v0 claims.

### 1.6 "Score 0.75+" — No Basis

The paper claims FastSimCoT-v3 achieves a "Score 0.75+". The training logs show:
- All ICL probes report `reverse_acc=0.000, sum_acc=0.000`
- No accuracy or "score" metric is computed anywhere
- The "5-axis score" is a custom heuristic: `(train_tok/s × infer_tok/s)^0.5`

**Correction:** Remove the "Score" column. Report the 5-axis composite scores that actually exist:
  - v3: 1757–1863
  - v4: 2292–2813
  - SimCoT: 568–900

### 1.7 Parameter Count — Internal Inconsistency

The paper claims "8 million parameters" with this breakdown:
- Embedding: 16,384 × 256 = 4.2M ✓
- SWA blocks: 6 × (...) = 2.1M ✗ (actual: 2,264,064 with default config)
- GRU: 4 projections = 0.8M ✗ (actual: 458,752 = 0.46M)
- Readout: 256 + 256 × 256 = 0.13M ✗ (actual formula: (d+dm)*d = 131,072; paper formula gives 65,792)
- Norms: 256 = negligible ✓

The paper's arithmetic doesn't add up: 4.2 + 2.1 + 0.8 + 0.13 + 0.000256 ≈ 7.23M, not 8M.

The log shows two conflicting numbers:
- `models.py` warning: 7,048,448
- Experiment header: 8,031,744

The difference (983,296) suggests different config values were used in the two places (likely d_ff=640 vs d_ff=960).

**Correction:** Report the single authoritative count from `stored_params()` with the config actually used. Clarify which config values apply.

### 1.8 "1000x improvement in composite intelligence" — Nonsense Claim

The paper claims "outperforms the original AMX v0 model by approximately 1000x in composite intelligence." This is based on val loss ratio (3.5 / 0.0003 ≈ 11,666×, which they round down to 1000×), which is not a meaningful "intelligence" metric. Val loss is a training objective, not an intelligence measure. The 1000× figure doesn't match the arithmetic either (3.5/0.0003 = 11,666, not 1,000).

**Correction:** Replace with the 5-axis composite score comparison or remove entirely.

### 1.9 "3x improvement in speed" — Overstated

| Claim | Actual |
|---|---|
| 185k tok/s vs 60k tok/s = 3x speedup | v4: ~185k tok/s ✓; AMX v0: 60k unverified |

The speed claim depends on the unverifiable AMX v0 throughput.

### 1.10 "50% reduction in L3 cache usage" — Unverified

The paper claims "50% reduction in L3 cache usage (30.6 MB vs 60 MB)." No L3 cache measurements appear in any log or code. This number has no source.

---

## 2. TRAINING SCRIPT vs. PAPER MISMATCHES

### 2.1 v3 Total Tokens — Paper vs. Script

| Source | Total Tokens |
|---|---|
| Paper (line 114) | 727,449,600 |
| Script (line 33) | 3,145,728,000 |
| Log header | 3,145,728,000 |

The paper's value (727M) is wrong. The script and log agree on 3.1B.

### 2.2 v4 Max Steps — Script vs. Actual Run

| Source | Max Steps |
|---|---|
| Script (line 37) | 3000 |
| Log header | Total steps: 11,900 |
| Actual final step | 9,400 (log ends at step 9400) |

The script says `--max-iter 3000` but the run went to step 9,400. The log header says "Total steps: 11,900" which is calculated from total_tokens/tokens_per_step, not the actual run length.

### 2.3 v4 `--seq-len-cap 1024` — Not Mentioned in Paper

The v4 script uses `--seq-len-cap 1024`, but the paper claims both variants use seq_len=4096. The seq-len-cap affects the effective training sequence length. This is a significant hyperparameter difference that the paper ignores.

### 2.4 v4 `--window 128` and `--act gelu` — Not Mentioned in Paper

The v4 script overrides the default SWA window (128) and activation function (gelu, vs default relu2). These architectural hyperparameters affect model behavior and are not documented in the paper.

### 2.5 v3 `--weight-decay 0.1` — Not in Paper Table

The paper's hyperparameter table omits weight decay. v3 uses `--weight-decay 0.1`, which is a significant regularization hyperparameter.

### 2.6 SimCoT LR — Paper Doesn't State It

The paper's table shows "None" for SimCoT + LS learning rate. The actual script uses `--lr 3e-05`. The paper also claims SimCoT + LS has "None" for label smoothing, but the script uses `--label-smoothing 0.05`.

### 2.7 SimCoT Grad Clip — Paper Omits It

The SimCoT script uses `--grad-clip 1.0`, but the paper table shows "N/A" for SimCoT.

---

## 3. MISSING SECTIONS

### 3.1 No Model Architecture Diagram

The paper includes a text-based ASCII diagram but no actual architecture diagram showing data flow, tensor shapes, or component connections. A proper diagram should show:
- Input embedding → SWA blocks → GRU → readout → logits
- Tensor shapes at each stage: [B, T, d_model] → [B, T, d_model] → [B, d_mem] → [B, d_model] → [B, vocab]
- Residual connections (the readout has a residual from h_last)

### 3.2 No Loss Function Specification

The paper never specifies the loss function. The code uses standard cross-entropy on the last token position (`tgt[:, -1]`). The v4 run has label smoothing=0.0 in the script (confirmed), but the SimCoT + LS run uses 0.05. The paper's table says "None" for all runs.

### 3.3 No Evaluation Methodology

There is no description of:
- What the evaluation dataset is (train split? validation split? same data?)
- How validation loss is computed
- What ICL probes measure (and why all scores are 0.000)
- What the "5-axis score" formula means and why it's meaningful
- Any zero-shot/few-shot benchmark results

### 3.4 No Error Analysis

The paper contains zero discussion of:
- Training failures or divergence
- The val loss oscillation pattern (especially in v4: 0.0616 → 1.9645 → 5.7200 → 2.7870 → 5.4360)
- Why v4's val loss drops to 0.0616 then explodes to 5.7200
- The repeated loss=0.0000 events in v4 (steps 1400, 4000) — these indicate gradient collapse or data issues
- Why all ICL probes return 0.000 accuracy

### 3.5 No Reproducibility Section

Despite claiming reproduction steps in Appendix B, the paper:
- Doesn't specify the random seed (logs show seed=0, but this isn't stated)
- Doesn't specify the exact data split used for validation
- Doesn't specify the hardware (CPU vs GPU — logs show CPU training)
- Doesn't provide the `--seq-len-cap`, `--window`, or `--act` parameters for v4

### 3.6 No Related Work on Latent Token Models

The paper mentions SimCoT, Lotus, AMX v0, and Coconut but doesn't discuss:
- The original latent token paper (Coconut/Hao et al., arXiv:2412.06769)
- Other structured memory architectures (e.g., memory networks, neural Turing machines)
- Sliding window attention literature
- Chain-of-thought reasoning literature

### 3.7 No Ablation Study

The paper presents v3 and v4 as "speed vs intelligence trade-off" but doesn't explain what architectural or hyperparameter changes distinguish them. The actual differences are:
- v3: LR=2e-05, grad-clip=2.0, weight-decay=0.1, no window/act overrides
- v4: LR=1e-05, grad-clip=0.0, window=128, act=gelu, seq-len-cap=1024

These are hyperparameter differences, not architectural changes. The paper should clarify this.

### 3.8 No Theoretical Analysis

The paper makes no attempt to analyze:
- Why removing the encoder/decoder split improves performance
- Why the GRU design choice matters
- Theoretical bounds on the single-path vs dual-path architecture
- Connection to existing theory on structured state spaces or RNNs

---

## 4. HYPERPARAMETER JUSTIFICATION

The paper lists hyperparameters but provides almost no justification for choices:

| Hyperparameter | Paper's "Justification" | Actual Reason |
|---|---|---|
| LR=2e-05 (v3) | "Best balance of speed and intelligence" | Trial and error |
| LR=1e-05 (v4) | "Ultra-low LR for maximum stability" | Trial and error |
| No grad clip (v4) | "Let gradients flow" | Trial and error |
| seq-len-cap=1024 (v4) | Not mentioned | Not justified |
| window=128 (v4) | Not mentioned | Not justified |
| act=gelu (v4) | Not mentioned | Not justified |
| batch_size=64 (v3) | Not mentioned | Not justified |
| weight-decay=0.1 (v3) | Not mentioned | Not justified |

The paper should either provide ablation results justifying these choices or acknowledge them as empirical selections.

---

## 5. COMPARISON FAIRNESS

### 5.1 Different Training Durations

| Model | Steps Run | Tokens Seen |
|---|---|---|
| FastSimCoT-v3 | 3,000 | 49,152,000 |
| FastSimCoT-v4 | 9,400 | 154,009,600 |
| SimCoT + LS | ~1,500 (partial) | ~24,576,000 |

The models are compared after vastly different amounts of training. v4 gets 3× more training than v3 and 6× more than SimCoT. This makes val loss comparisons unfair — SimCoT may simply not have been trained long enough.

### 5.2 Different Hyperparameter Budgets

- v3 has grad clipping and weight decay (regularization)
- v4 has no grad clipping, different window size, different activation
- SimCoT has grad clipping and label smoothing
- The comparison doesn't control for these differences

### 5.3 Different Evaluation Points

The paper compares v3's best val loss (at step 1500) against v4's best val loss (at step 6200) against SimCoT's best val loss (at step 800). Each model is evaluated at a different training stage.

---

## 6. STYLE AND TONE ISSUES

### 6.1 Marketing Language

| Phrase | Issue |
|---|---|
| "outperforms the original AMX v0 model by approximately 1000x in composite intelligence" | Vague, inflated, uses "intelligence" as if it's a measurable quantity |
| "achieves 185,000 tokens per second throughput" | Presented as a headline number without context (CPU? GPU? batch size?) |
| "proves that complex dual-path designs are not necessary" | Overstated conclusion from a single architecture variant |
| "significant improvements" | Vague — which improvements, by how much? |

### 6.2 Passive Voice

| Phrase | Suggested Active |
|---|---|
| "FastSimCoT simplifies SimCoT by removing..." | "We simplified SimCoT by removing..." |
| "The GRU cell uses three separate projections" | "We designed the GRU with three separate projections" |
| "Training uses the littlelearner-chat/math.parquet dataset" | "We trained on the littlelearner-chat/math.parquet dataset" |

### 6.3 Jargon Without Definition

- "composite intelligence" — never defined
- "5-axis score" — formula is `(train_tok/s × infer_tok/s)^0.5` but not explained in paper
- "L3 cache usage" — never measured or defined
- "mode collapse" — claimed for AMX v0 but never explained

### 6.4 Ambiguous Attribution

The paper attributes architecture to "0xgang / couchetard" as authors but doesn't clarify their respective contributions.

---

## 7. NOVELTY CLAIMS

The paper claims FastSimCoT is novel, but the contributions are incremental modifications of existing components:

| Claimed Novelty | Actual Source |
|---|---|
| Single-path SWA blocks | Adapted from SimCoT's encoder blocks |
| Lean GRU with separate gate projections | Same GRU pattern as SimCoT (just cleaner implementation) |
| Efficient readout with residual connections | Standard pattern in transformer architectures |
| Removing encoder/decoder split | Architectural simplification, not a new idea |

The paper should more clearly distinguish between:
1. **Architectural changes** (removing dual-path, simplifying GRU)
2. **Implementation improvements** (separate gate projections to avoid bugs)
3. **Empirical findings** (these specific hyperparameters work well on this data)

The novelty is primarily empirical (these hyperparameters work) rather than architectural.

---

## 8. RECOMMENDED PAPER STRUCTURE FOR REWRITE

```
FastSimCoT: A Simplified Structured Memory Architecture for Reasoning

Abstract (150-200 words)
  - Problem: dual-path architectures are parameter-heavy and slow
  - Solution: single-path SWA + GRU memory
  - Key results: [actual numbers only]

1. Introduction
  1.1 Background: structured memory in LLMs
  1.2 The dual-path bottleneck
  1.3 Our approach: single-path simplification
  1.4 Contributions (clear, measurable)

2. Related Work
  2.1 Latent token models (Coconut, LOTUS)
  2.2 Structured memory / RNN-in-transformer approaches
  2.3 SimCoT and prior work
  2.4 Sliding window attention

3. Method
  3.1 Architecture overview (with diagram)
  3.2 Embedding and tokenization
  3.3 Sliding window attention blocks
  3.4 GRU memory cell (with equations)
  3.5 Readout layer with residual connection
  3.6 Loss function
  3.7 Parameter count (verified against stored_params())

4. Experimental Setup
  4.1 Dataset: LittleCurriculum-Chat math split
  4.2 Tokenizer: unicode, vocab=16,384
  4.3 Hardware: CPU (specify)
  4.4 Training procedure (seed, eval protocol)
  4.5 Baselines and comparison models

5. Results
  5.1 Training dynamics (actual val loss curves)
  5.2 Throughput comparison
  5.3 Parameter efficiency
  5.4 Composite scores (5-axis)
  5.5 ICL probe results (acknowledge zero scores)

6. Analysis
  6.1 Hyperparameter ablation (v3 vs v4)
  6.2 Speed vs. training extent trade-off
  6.3 Why single-path works (or doesn't)
  6.4 Failure modes and error analysis

7. Discussion
  7.1 Limitations (short training, no benchmarks, zero ICL)
  7.2 What we learned
  7.3 What remains unknown

8. Conclusion

Appendix
  A. Full hyperparameter table
  B. Reproduction instructions (exact commands)
  C. Additional training curves
  D. Model file references
```

---

## 9. CHECKLIST FOR REWRITE

### Must Fix (Factual Errors)
- [ ] v3 val loss: 0.0003 → 2.0197
- [ ] v3 checkpoint data: remove fabricated steps 5000-30000
- [ ] SimCoT + LS val loss: 0.0655 → 1.9960
- [ ] SimCoT throughput: 48k → ~40k
- [ ] AMX v0 data: remove or add log evidence
- [ ] "Score 0.75+": remove (no score metric exists)
- [ ] "1000x improvement": remove or replace with 5-axis scores
- [ ] "50% L3 cache reduction": remove (unmeasured)
- [ ] Parameter count breakdown: fix arithmetic
- [ ] v3 total tokens: 727M → 3.1B
- [ ] SimCoT LR: "None" → 3e-05
- [ ] SimCoT label smoothing: "None" → 0.05

### Must Add (Missing Content)
- [ ] Architecture diagram (tensor shapes, data flow)
- [ ] Loss function specification
- [ ] Evaluation methodology
- [ ] Error analysis (oscillation, collapse, zero ICL)
- [ ] Hyperparameter justification (ablation or honest admission)
- [ ] Related work on latent token models
- [ ] Training duration fairness discussion
- [ ] Hardware specification
- [ ] Random seed specification
- [ ] Data split specification

### Must Improve (Style)
- [ ] Replace marketing language with precise claims
- [ ] Convert passive voice to active
- [ ] Define all jargon terms
- [ ] Clarify novelty vs. incremental changes
- [ ] Ensure all numbers are traceable to log data
- [ ] Remove unsupported comparative claims
