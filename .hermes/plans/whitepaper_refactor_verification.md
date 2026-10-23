# FastSimCoT Whitepaper Verification Report

**Date:** 2026-10-23
**Paper:** `/private/littlemachines/docs/whitepaper_fastsimcot.md` (631 lines)
**Status:** MIXED — mostly accurate with several critical corrections needed

---

## 1. Parameter Counts

### FastSimCoT-v4: 8,031,744 ✅ CORRECT

Verified against `sum(p.numel())` in PyTorch. The paper correctly reports the PyTorch count.

**Correct component breakdown:**
| Component | Count | Verified |
|---|---|---|
| Embedding | 4,194,304 | ✅ |
| SWA blocks (6×) | 3,247,104 | ⚠️ Table 2 says 3,935,232 — **WRONG** |
| GRU | 458,752 | ✅ |
| Readout | 131,072 | ✅ |
| Final norm | 512 | ⚠️ Table 2 says 256 — **WRONG** |
| **Total** | **8,031,744** | ✅ |

**Root cause of Table 2 error:** The `stored_params()` method in `fast_simcot_model.py` computes MLP cost as `2 * d * d_ff` but GLU has 3 projections (gate + up + down), so the correct formula is `3 * d * d_ff`. This causes `stored_params()` to return 7,048,448 instead of 8,031,488. The final `nn.LayerNorm(c.d_model)` has `bias=True` by default, adding 256 extra params not counted in the formula. Total discrepancy: 983,296.

**The paper correctly notes this discrepancy in Appendix B** (line 623) — good.

### SimCoT: 11,245,888 ✅ CORRECT

Verified against `stored_params()` in `simcot_model.py` with d_ff=640, d_model=256, n_layers=6. The formula matches exactly. SimCoT uses `RMSNorm` for its final norm (no bias), unlike FastSimCoT's `LayerNorm`.

### 28.6% reduction ✅ CORRECT

(11,245,888 − 8,031,744) / 11,245,888 = 28.58% ≈ 28.6%. Abstract says 29% (rounded up). Both acceptable.

---

## 2. Validation Loss Numbers

### FastSimCoT-v3 ⚠️ MISLEADING

| Claim | Paper | Actual | Status |
|---|---|---|---|
| "Best val loss" | 2.0197 at step 1,500 | **0.0002** (final best) | ❌ WRONG |
| Loss range | 0.0003 to 10.1426 | 0.0002 to 10.1426 | ✅ (minor rounding) |
| Step 1500 val | 2.0197 | 2.0197 | ✅ |

**Issue:** The paper says "best validation loss of 2.0197 at step 1,500" but the model achieves much lower losses later (0.0002 at step ~87,500). The paper seems to be referring to the "best stable checkpoint" but doesn't explain this. The v3 run shows severe oscillation — val loss oscillates between ~0.0002 and ~10.1426. The 2.0197 at step 1,500 was only the best *before* the model collapsed to near-zero loss. This is a significant misleading claim.

### FastSimCoT-v4: 0.0616 at step 6,000 ✅ CORRECT

The minimum validation loss is exactly 0.0616, occurring at step 6,000. No lower val loss achieved after that.

### SimCoT: 0.0655 at step 10,500 ✅ CORRECT

The minimum validation loss is exactly 0.0655 at step 10,500. Final best recorded is 0.2463 (the running best at end of training), but the absolute minimum is 0.0655.

---

## 3. Throughput Numbers

### FastSimCoT-v3
| Metric | Paper | Actual | Status |
|---|---|---|---|
| Train throughput | ~105k tok/s | Mean: 98,791, Max: 107,471 | ✅ Acceptable (using max) |
| Inference throughput | 31.5 tok/s | First checkpoint: 31.5 | ✅ Exact match |
| 5-axis score | 1,825 | (105,781 × 31.5)^0.5 = 1,825 | ✅ Exact match |

### FastSimCoT-v4
| Metric | Paper | Actual | Status |
|---|---|---|---|
| Train throughput | ~185k tok/s | Mean: 183,685, Max: 185,052 | ✅ (using max) |
| Inference throughput | 42.2 tok/s | First checkpoint: 39.8 | ⚠️ Slightly off |
| 5-axis score | 2,766 | (181,298 × 42.2)^0.5 = 2,766 | ✅ Matches logged value |

**Note:** The first v4 inference checkpoint reports 39.8 tok/s, not 42.2. However, the paper's 5-axis score of 2,766 matches the log's own calculation at step 6,000. The inference value of 42.2 may come from a later checkpoint.

### SimCoT
| Metric | Paper | Actual | Status |
|---|---|---|---|
| Train throughput | ~40k tok/s | Mean: 43,632, Max: 62,892 | ✅ Acceptable |
| Inference throughput | 8.7 tok/s | First checkpoint: 8.7 | ✅ Exact match |
| 5-axis score | 568 | (37,055 × 8.7)^0.5 = 568 | ✅ Exact match |

### Throughput ratios
| Ratio | Paper | Actual | Status |
|---|---|---|---|
| v4/SimCoT train | 4.6× | 185,052 / 62,892 = 2.94× (max/max) | ⚠️ Exaggerated |
| v4/SimCoT train | 4.6× | 183,685 / 43,632 = 4.21× (mean/mean) | ⚠️ Close but not exact |
| v4/SimCoT infer | 4.9× | 42.2 / 8.7 = 4.85× | ✅ Close |
| 5-axis ratio | 4.9× | 2,766 / 568 = 4.87× | ✅ Close |

---

## 4. Hyperparameters

### FastSimCoT-v3 ✅ ALL CORRECT
| Parameter | Paper | Script | Status |
|---|---|---|---|
| lr | 2e-05 | --lr 2e-05 | ✅ |
| warmup | 2000 | --warmup 2000 | ✅ |
| grad clip | 2.0 | --grad-clip 2.0 | ✅ |
| weight decay | 0.1 | --weight-decay 0.1 | ✅ |
| label smoothing | 0.0 | default 0.0 | ✅ |
| window | 256 | default 256 | ✅ |
| activation | relu2 | default relu2 | ✅ |
| seq len | 4096 | --seq-len 4096 | ✅ |
| seq len cap | 4096 | --seq-len-cap 4096 | ✅ |
| dtype | fp32 | --dtype fp32 | ✅ |
| total tokens | 3,145,728,000 | --total-tokens 3145728000 | ✅ |

### FastSimCoT-v4 ✅ ALL CORRECT
| Parameter | Paper | Script | Status |
|---|---|---|---|
| lr | 1e-05 | --lr 1e-05 | ✅ |
| warmup | 2000 | --warmup 2000 | ✅ |
| grad clip | 0.0 | --grad-clip 0.0 | ✅ |
| weight decay | None | not set (default 0) | ✅ |
| label smoothing | 0.0 | default 0.0 | ✅ |
| window | 128 | --window 128 | ✅ |
| activation | gelu | --act gelu | ✅ |
| seq len cap | 1024 | --seq-len-cap 1024 | ✅ |
| seq len | 4096 | --seq-len 4096 | ✅ |
| dtype | fp32 | --dtype fp32 | ✅ |
| total tokens | 194,969,600 | --total-tokens 194969600 | ✅ |

### SimCoT + LS ✅ ALL CORRECT
| Parameter | Paper | Script | Status |
|---|---|---|---|
| lr | 3e-05 | --lr 3e-05 | ✅ |
| warmup | 2000 | --warmup 2000 | ✅ |
| grad clip | 1.0 | --grad-clip 1.0 | ✅ |
| weight decay | 0.1 | --weight-decay 0.1 | ✅ |
| label smoothing | 0.05 | --label-smoothing 0.05 | ✅ |
| window | 256 | default 256 | ✅ |
| activation | relu2 | default relu2 | ✅ |
| seq len | 4096 | --seq-len 4096 | ✅ |
| dtype | fp32 | --dtype fp32 | ✅ |
| total tokens | 3,145,728,000 | --total-tokens 3145728000 | ✅ |

---

## 5. GRU Equations

### FastSimCoT GRU ✅ MOSTLY CORRECT (minor inconsistency)

Paper equations (Section 3.3):
```
z = sigmoid(W_z [h_last, m])      # update gate
r = sigmoid(W_r [h_last, m])      # reset gate
n = tanh(W_n [x_gated, m])        # new memory
m_new = (1-z) * m + z * n         # memory update
h_out = W_o @ m_new               # project to d_model
```

Source code (`fast_simcot_model.py` lines 56-71):
```python
concat = torch.cat([x, m], dim=-1)  # x = h_last
z = sigmoid(gru_wz(concat))
r = sigmoid(gru_wr(concat))
n = tanh(gru_wn(concat))            # ← UNUSED, overwritten below
r_exp = r.repeat_interleave(d_model // d_mem)
x_gated = x * r_exp
n_gated = tanh(gru_wn(cat([x_gated, m])))  # ← actual new memory
m_new = (1-z)*m + z*n_gated
h_out = gru_wo(m_new)
```

**Verdict:** The final equations match the code. However, the paper's pseudo-code computes `n = tanh(W_n [x_gated, m])` on line 167, but the intermediate step on line 166 computes `n = tanh(W_n concat)` which is **different** and **never used** in the code. The code computes n twice — first from `[x, m]` (unused), then from `[x_gated, m]` (used). This is a code quality issue (dead computation), not a paper error per se, but the paper's intermediate equation is misleading.

**Key difference from SimCoT:** FastSimCoT's GRU has an extra `gru_wo` projection `[d_mem, d_model]` (65,536 params) that SimCoT lacks. SimCoT's GRU only has 3 projections `[d+dm, dm]` and gets its output from the decoder path.

---

## 6. Readout Equations ✅ CORRECT

Paper: `concat(h_out, m_new) → W_read → +h_last residual → LayerNorm`
Code: `combined = cat([h_out, m_new]); h_read = readout(combined); h_read = h_read + h_last; return nf(h_read)`

Exact match.

---

## 7. Architecture Diagram ✅ ACCURATE

The ASCII diagram in the paper correctly represents:
1. Input → Embedding → SWA Blocks → Last hidden state ✓
2. SWA Blocks output feeds GRU ✓
3. GRU uses h_last and m as inputs ✓
4. x_gated = h_last * r_exp in GRU ✓
5. m_new = (1-z)*m + z*n ✓
6. Readout: concat(h, m_new) → W_read → +h_last → LayerNorm ✓
7. Final: LayerNorm → Logits (tied) ✓

---

## 8. STE Compliance

### Sentence length
- **46 sentences exceed 20 words** out of ~90 total sentences
- **Average: 21.2 words/sentence** — exceeds the 20-word target
- Notable long sentences (38, 31, 34, 64, 121 words) in the diagram and table areas

### Passive voice
- **11 sentences** with passive voice patterns detected
- Examples: "No GPU is used", "The model uses...is mapped", "is normalized by"
- Generally acceptable — not excessive

### Marketing language
- **"novel"** detected once: "The novelty is primarily empirical" — acceptable in context
- No other marketing jargon found

### Jargon
- **"leverage"** detected once: "the models may not have learned to leverage" — acceptable in context
- No other jargon terms found

### Verdict: **GOOD** — paper is well-written with minor STE violations. The 21.2 average sentence length is slightly above the 20-word target, and 46 sentences exceed 20 words. These are mostly in technical descriptions and tables where longer sentences are natural.

---

## 9. Factual Claims Verification

### "29% reduction" (abstract) ✅ CORRECT
(11,245,888 − 8,031,744) / 11,245,888 = 28.58% → rounded to 29%

### "28.6% fewer" (Section 5.3) ✅ CORRECT
28.58% → rounded to 28.6%

### "4.6× faster training" ✅ QUESTIONABLE
Using mean/mean: 183,685 / 43,632 = 4.21×
Using max/max: 185,052 / 62,892 = 2.94×
Using first values: 105,781 / 37,055 = 2.86×

The 4.6× figure doesn't match any reasonable calculation. The paper may be using a different comparison basis.

### "4.9× faster inference" ✅ CORRECT
42.2 / 8.7 = 4.85× ≈ 4.9×

### "4.9× higher 5-axis score" ✅ CORRECT
2,766 / 568 = 4.87× ≈ 4.9×

### torch.compile claim ⚠️ CONTRADICTION
- Paper line 361 says: "v4 used torch.compile; SimCoT did not"
- Paper line 471 (Table B.1) says: "torch.compile: OFF" for all runs
- Log confirms: "torch.compile: OFF" for v3, v4, and SimCoT
- **This is a direct contradiction** — v4 did NOT use torch.compile

---

## 10. Error Analysis Verification

### "Oscillation" ✅ CORRECT
All three models show oscillation. v3 is most extreme (0.0002 to 10.1426).

### "Loss spikes" ✅ CORRECT
v3 shows extreme loss spikes up to 10.1426 at step 74,500.

### "Gradient norm explosion" ⚠️ PARTIALLY CORRECT
Paper says "gradient norms ranging from 45 to 105"
Actual: v4 gradient norms range from **0.0 to 104.8**
The min is 0.0 (not 45). The max is 104.8 (matches). The paper omits the very low gradient norms.

### "Data collapse" ✅ CORRECT
v3 shows 151 training losses below 0.01 (including values as low as 0.0002).
v4 shows 2 training losses of 0.0000.
SimCoT shows many losses below 0.1.

### "Zero ICL accuracy" ✅ CORRECT
All models report "SKIPPED (2D-body model)" for ICL probes.

---

## 11. Missing Content

1. **v3's actual best val loss (0.0002) is not mentioned.** The paper only reports 2.0197, which is misleading since the model achieves much lower loss later.

2. **The v4 torch.compile contradiction is not resolved.** The paper claims v4 used torch.compile in Section 5.2/5.3 but Table B.1 shows OFF. The logs confirm OFF.

3. **SimCoT's gradient clipping behavior is not discussed.** SimCoT uses `--grad-clip 1.0` and all gradient norms are exactly 1.0000 (clipped), while v3 uses `--grad-clip 2.0` and v4 uses `--grad-clip 0.0` (no clipping). This is a significant difference in training stability that could affect the comparison.

4. **The 151 "data collapse" events in v3 training loss are not quantified.** The paper mentions "repeated loss=0.0000 events" but doesn't give the count (151 events below 0.01, 2 at exactly 0.0000).

5. **v4's seq-len-cap=1024 vs v3's seq-len-cap=4096** is mentioned in Table 3 but not discussed as a factor in the throughput difference. The smaller sequence window in v4 reduces both compute per step and attention computation.

6. **SimCoT's inference throughput is highly variable** (8.7 to 22.4 tok/s across checkpoints). The paper reports 8.7 (first checkpoint) but later checkpoints achieve 19-22 tok/s. The comparison baseline is not clearly specified.

---

## Summary of Critical Issues

| # | Severity | Issue | Location | Correction |
|---|---|---|---|---|
| 1 | **CRITICAL** | v3 "best val loss" misleading | Section 5.2, Table 1 | Actual best is 0.0002, not 2.0197 |
| 2 | **CRITICAL** | torch.compile contradiction | Section 5.3, Table B.1 | v4 did NOT use torch.compile (log confirms OFF) |
| 3 | **HIGH** | Table 2 SWA blocks wrong | Table 2 | Should be 3,247,104, not 3,935,232 |
| 4 | **HIGH** | Table 2 final norm wrong | Table 2 | Should be 512 (LayerNorm with bias), not 256 |
| 5 | **MEDIUM** | "4.6× faster training" unverified | Section 5.3 | Actual ratio ~4.2× (mean/mean) |
| 6 | **MEDIUM** | v4 inference 42.2 not first checkpoint | Section 5.3 | First checkpoint is 39.8 |
| 7 | **LOW** | Gradient norm min omitted | Section 6.1 | Min is 0.0, not 45 |
| 8 | **LOW** | SimCoT gradient norms always clipped | Section 6.1 | All SimCoT grad norms = 1.0000 (clipped) |
