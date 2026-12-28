---
source_url: local ingest (no URL recorded)
ingested: 2026-09-23
sha256: 66ad35e55b570a0e4ba5da5e3ab31b222d98324c1e2b371e505a9f88dda50080
---
I’ll pull a few missing paper IDs, implementation notes, and canonical links so the wiki page is complete enough to implement from.# LLM Wiki: Sparse RL Updates, BF16 Absorption, and Why RL Learning Rates Stay Tiny

**Audience:** Hermes agents implementing LLM post-training research (GRPO/PPO/RLVR infra, precision, sparse sync).  
**Status:** synthesis as of 2026-09-30.  
**Scope:** why most LLM weights look unchanged during RL, the BF16 rounding mechanism, why RL LRs are structurally small, low-dimensional update geometry, and implementable systems consequences.

---

## 1. Purpose and how to use this page

Use this page when an agent needs to:

- measure whether RL is “updating the model”
- decide FP32 master / BF16 / FP16 / FP8 policy for trainer vs rollout
- implement lossless sparse weight sync (trainer → rollout)
- choose or justify an RL learning rate
- distinguish *sparse coordinates* from *low-rank directions*
- avoid mixing three different “sparsity” claims

**Do not collapse these into one fact:**

| Claim | Granularity | Typical number | Cause |
|---|---|---|---|
| Checkpoint sparsity | start-of-RL vs end-of-RL, tolerance ~1e-5 | 70–95% of params unchanged | on-policy small shift + small LR + KL/clip |
| Per-step BF16 invisibility | after optimizer step + BF16 cast | ~99% of params bitwise unchanged | update < BF16 ulp |
| Rank-1 dominance | SVD of \(\Delta W\) | top-1 singular component recovers ~99% of reasoning gain | RL credit is low-dimensional |

They can all be true at once.

---

## 2. Source thread (the question this literature answers)

Primary posts:

- https://x.com/Orange41324306/status/2104000769121034411  
  Claim: “most weights not updated during RL” is hidden by BF16 rounding.
- https://x.com/Orange41324306/status/2104816175901491245  
  Revised claim: it is an LR problem. RL LR ≪ pretrain/SFT LR, so Adam steps fall below the BF16 floor. The deeper question is *why RL LR must be that small*.
- Author note in-thread: optimizer already keeps FP32 masters; small universal FP32 drift is expected even when BF16 weights look frozen.  
  https://x.com/Orange41324306/status/2104039897359331379  
  https://x.com/Orange41324306/status/2105021988578513181
- Author traces small steps to TRPO: https://x.com/Orange41324306/status/2104831869976219883
- Pushback:
  - Ashwinee Panda: “no, there’s more to it” — https://x.com/PandaAshwinee/status/2104834476220227754
  - `@ar0cket1`: end-of-pretrain LR already ≈ RL LR; RL updates are lower-noise and low-dimensional — https://x.com/ar0cket1/status/2104859157224722912
  - `@TheSeriousProg`: RL loss is a moving proxy; SFT loss valley is stationary — https://x.com/TheSeriousProg/status/2104886207822065940
  - `@NickZhou523786`: batch size may matter — https://x.com/NickZhou523786/status/2104853390924906898
  - `@yyht_albert`: “you need fp32” — https://x.com/yyht_albert/status/2104840938564800943

Author account: https://x.com/Orange41324306 (RL infra / pretrain research).

---

## 3. Phenomenon A — RL fine-tunes a sparse subnetwork

### 3.1 Canonical paper

**Mukherjee, Yuan, Hakkani-Tür, Peng.** *Reinforcement Learning Finetunes Small Subnetworks in Large Language Models.*  
arXiv:2505.11711 (16 May 2025; v2 18 Dec 2025).  
https://arxiv.org/abs/2505.11711  
https://arxiv.org/html/2505.11711v2  
https://huggingface.co/papers/2505.11711

Findings agents should treat as default priors:

- Across PPO, GRPO, ORPO, KTO, DPO, SimPO, PRIME and 10 model families, RL updates only **5–30%** of parameters.
- SFT on comparable setups leaves only **5–15%** unchanged (i.e. SFT is dense).
- The updated set overlaps across seeds / data / algorithms more than chance.
- Training *only* that subnetwork recovers full RL accuracy and yields a model nearly identical to full FT.
- Sparsity is **not** “last layers only.” Almost every matrix is sparsely updated. LayerNorms are often fully frozen.
- Updates are **sparse but full-rank** (>99% matrix rank used). This is *not* LoRA.

**Withdrawn lookalike (do not cite as independent confirmation):**  
Balashov, arXiv:2507.17107, withdrawn. https://arxiv.org/abs/2507.17107

### 3.2 What this is *not*

Mukherjee measures net change after a full RL stage with a numerical tolerance. It does **not** prove that per-step gradients are sparse. Later work shows the opposite: gradients are dense; visibility after BF16 is sparse.

### 3.3 Implementation recipe: measure checkpoint sparsity

```python
# Compare SFT-init vs RL-final in the same dtype used for inference (usually BF16).
# Also compare FP32 master copies if they exist.
tol = 1e-5
unchanged = (delta.abs() <= tol).float().mean()
```

Report both:

1. fraction with `|Δw| <= tol` (Mukherjee-style)
2. fraction with BF16 bits identical (Miahi-style)
3. fraction with FP32 master bits identical

If (2) is ~99% and (3) is much lower, you are looking at absorption, not a dead optimizer.

---

## 4. Phenomenon B — per-step BF16 update absorption

### 4.1 Canonical paper

**Miahi, Belilovsky.** *Understanding and Exploiting Weight Update Sparsity for Communication-Efficient Distributed RL.*  
arXiv:2602.03839 (3 Feb 2026; v2 19 May 2026).  
https://arxiv.org/abs/2602.03839  
https://arxiv.org/html/2602.03839v2  
Blog/PULSELoCo: https://templarresearch.substack.com/p/introducing-pulseloco-more-than-100x

Core mechanism:

- Mixed-precision LLM training keeps **FP32 master weights** + Adam moments.
- The next trainer/rollout forward usually consumes **BF16 weights**.
- A one-step update is *compute-visible* only if it changes the BF16 encoding.

BF16 has 8 exponent bits and **7 mantissa bits**. Relative spacing at magnitude \(|w|\) is about

\[
\mathrm{ulp}(w) \approx \frac{|w|}{2^{7}} = \frac{|w|}{128}
\]

Round-to-nearest absorbs updates smaller than half an ulp, i.e. roughly

\[
|\Delta w| \lesssim \frac{|w|}{256}
\]

AdamW step size scales as \(\eta \cdot \hat{m}/\sqrt{\hat{v}}\). At RL rates \(\eta \sim 3\times 10^{-6}\), most coordinates satisfy \(|\Delta w| < |w|/256\). Result: **~99% per-step BF16 sparsity**, stable across Qwen / Llama / Gemma and 0.5B–7B, std only 0.2–0.4% over 400 steps.

Critical experimental facts from that paper:

- Gradients are ~99% *nonzero*. Sparsity is not “dead grads.”
- Sparsity is a property of the **cast after the optimizer step**.
- Raising \(\eta\) makes more weights visible; RL becomes unstable above ~\(5\times 10^{-6}\) in their GRPO setting.
- Multi-step (\(k \le 8\)) comparisons stay >98% sparse — relevant for async RL / DiLoCo windows.
- ~96% of weights can be *permanently* invisible on a single step from magnitude alone (\(|w| \gg 256\eta\)).

This is the formal version of Orange’s first tweet.

### 4.2 Sister systems paper

**Hu, Zhao, Zhu, Zhang, Zhang, Yin, Zhao.** *SparseRL-Sync: Lossless Weight Synchronization with ~100× Less Communication.*  
arXiv:2605.07330 (8 May 2026).  
https://arxiv.org/abs/2605.07330  
https://ar5iv.labs.arxiv.org/html/2605.07330  
https://huggingface.co/papers/2605.07330

Measured BF16-changed fraction ~0.60–0.70% across DAPO / GRPO / GSPO / async / agentic RL. FP32-changed fraction is *high* (~99%), which again separates “master moved” from “BF16 visible.” Tensor-level inactivity is only ~5–6%: sparsity is **element-wise inside tensors**, not whole-layer freeze.

Reported comms: raw sparse \((I,V)\) 32–54× smaller than full BF16; 60–101× after lossless index/value compression, 8B–671B, dense and MoE.

### 4.3 Implementation: compute-visible mask

```text
w_fp32 <- optimizer.step()
w_bf16_new <- cast_bf16(w_fp32)
visible <- (w_bf16_new.view(uint16) != w_bf16_old.view(uint16))
send only (index, w_bf16_new[index])   # values, not deltas
w_bf16_old <- w_bf16_new
```

Rules that matter in production:

- Send **new BF16 values**, not FP32–FP32 deltas. Additive deltas accumulate float drift across hops.
- Keep an FP32 error buffer if you sparsify trainer–trainer pseudo-gradients (PULSELoCo).
- Reconstruct by assignment, not `w += delta`.
- Bit-identical reconstruction is the acceptance test: rollout logprobs must match a full-sync control.

PULSE names:

- **PULSESync**: trainer → inference, lossless BF16 patches, >100× on commodity links.
- **PULSELoCo**: trainer → trainer DiLoCo-style, error-feedback, >17× vs DiLoCo and >100× vs DDP in their 7B / H=8 setting.

---

## 5. Phenomenon C — rank-1 / low-dimensional RL dynamics

**Cai, Cao, Xu, Yao, Huang, Tan, Zhang, Sun, Liu, Fang.** *On Predictability of Reinforcement Learning Dynamics for Large Language Models.*  
arXiv:2510.00553 (ICLR 2026).  
https://arxiv.org/abs/2510.00553  
https://www.arxiv.org/pdf/2510.00553

Claims:

- For \(\Delta W\) of each projection, the rank-1 SVD component recovers **~99.17%** of reasoning gains on average, across 13 models (7B–32B) and 10 algorithms (PPO, RLOO, GRPO, Dr.GRPO, DAPO, …).
- Property holds at intermediate checkpoints, not only at the end.
- SFT and distillation do **not** concentrate this hard; they need many more singular directions.
- Interpretation: \(\Delta y^{(1)} = \alpha \sigma_1 u_1 \langle v_1, h \rangle\) — a single key–value steering direction.

Related LoRA/stability note (not the same claim):  
Rottman et al., *Connecting Low-Rank Adapters and Policy Stability in GRPO Fine-Tuning*, MERL TR2026-092.  
https://www.merl.com/publications/docs/TR2026-092.pdf  
Low-rank adapters bound policy KL even without an explicit KL term.

**Agent implication:** sparse *support* (few coordinates change in BF16) and low *rank* (few useful directions) are compatible. Do not implement “just LoRA because updates are sparse.” Mukherjee already found the sparse support is full-rank inside the active matrices. LoRA is a *constraint*, not a measurement of \(\Delta W\).

If implementing a research probe:

1. Form \(\Delta W = W_{\text{RL}} - W_{\text{init}}\) per matrix.
2. SVD; keep top-1 or top-1%.
3. Evaluate \(W_{\text{init}} + U_k S_k V_k^\top\) on MATH-500 / AIME / GPQA.
4. Compare to SFT \(\Delta W\) on the same backbone.

---

## 6. Why RL learning rates are small

This is the “more essential problem” in the 29 Sep 2026 post.

### 6.1 Typical LR ladder (order of magnitude, not a law)

| Stage | Typical peak LR | Notes |
|---|---|---|
| Pretrain from scratch | \(1\times 10^{-4}\) – \(3\times 10^{-4}\) | large batch, stationary CE |
| Late pretrain / decay tail | often \(\sim 10^{-5}\) or lower | `@ar0cket1` point: already near RL |
| SFT full FT | \(1\times 10^{-5}\) – \(2\times 10^{-5}\) | smaller because data ≪ pretrain |
| SFT LoRA | \(1\times 10^{-4}\) – \(3\times 10^{-4}\) | adapters only |
| RL policy (PPO/GRPO) | \(5\times 10^{-7}\) – \(5\times 10^{-6}\) | see below |
| RL value / critic | often 2–5× policy LR | if a critic exists |

Documented examples:

- InstructGPT PPO LR sweep: 2.55e-6 to 2.55e-5; **all runs > 8.05e-6 diverged** without pretrain mix. 175B used 2.55e-6 and 3.74e-6.  
  https://arxiv.org/abs/2203.02155  
  https://arxiv.org/html/2203.02155
- “Secrets of RLHF Part I: PPO”: policy 5e-7, critic 1.65e-6.  
  https://arxiv.org/abs/2307.04964  
  https://arxiv.org/html/2307.04964v2
- VinePPO / many reasoning PPO recipes: 1e-6.  
  https://arxiv.org/abs/2410.01679
- DeepSeek-R1-Zero Nature methods (reported in secondary writeups): **3e-6**, KL 0.001, 16 samples/question.  
  GRPO origin: DeepSeekMath https://arxiv.org/abs/2402.03300  
  R1: https://www.nature.com/articles/s41586-025-09422-z
- Miahi GRPO analysis: 3e-6 standard, 1e-6 in the grail deployment; destabilizes above ~5e-6.

SFT-vs-pretrain LR intuition (data scale, overwrite risk):  
https://howaiworks.ai/glossary/supervised-fine-tuning  
https://yeasy.gitbook.io/llm_internals/di-er-bu-fen-xun-lian-pian/08_alignment/summary

### 6.2 Algorithmic reason: trust regions, not “Adam likes 1e-6”

**TRPO.** Schulman, Levine, Moritz, Jordan, Abbeel. ICML 2015.  
https://arxiv.org/abs/1502.05477  
Spinning Up notes: https://github.com/openai/spinningup/blob/master/docs/algorithms/trpo.rst

A small Euclidean step in \(\theta\) can be a huge step in \(\pi(\cdot|s)\). TRPO constrains

\[
\mathbb{E}_s\big[D_{\mathrm{KL}}(\pi_{\theta_{\mathrm{old}}}(\cdot|s)\|\pi_\theta(\cdot|s))\big] \le \delta
\]

and takes a natural-gradient step with backtracking line search. That is the ancestral reason Orange said “可以追溯到 TRPO.”

**PPO** replaces the hard KL constraint with ratio clipping.  
https://arxiv.org/abs/1707.06347

**GRPO** keeps the clip, drops the critic, uses group-relative advantages.  
https://arxiv.org/abs/2402.03300

Modern attempts to put the trust region back explicitly:

- TROLL — token-level differentiable KL projection instead of clip.  
  https://arxiv.org/abs/2510.03817  
  https://huggingface.co/papers/2510.03817
- “It’s Not You, It’s Clipping” (PSPO / soft trust region).  
  https://arxiv.org/html/2509.21282v1
- Position-aware trust regions for RLVR.  
  https://arxiv.org/pdf/2606.10968

### 6.3 Optimization-landscape reasons (the “more to it”)

These are complementary to TRPO, and they answer Panda / `@ar0cket1` / `@TheSeriousProg`:

1. **Non-stationary loss.** Each step changes the policy that generates the next batch and the advantage estimator. SFT CE does not move the data distribution under you.
2. **High-variance policy gradients**, only partially tamed by group baselines / RLOO / GAE.
3. **On-policy-ness.** Importance ratios blow up if \(\pi\) walks far from \(\pi_{\mathrm{old}}\). Clip zeros the helpful side of that.
4. **KL-to-reference** (when used) is an extra spring back to SFT.
5. **Reward hacking / proxy drift.** Large LR overfits the current RM or verifier shortcut.
6. **Low-dimensional credit.** If useful \(\Delta W\) lives in one singular direction, a large isotropic Adam step wastes budget on destructive directions.
7. **Batch size.** Effective noise scale is \(\eta / \sqrt{B_{\mathrm{eff}}}\). RL “batches” are expensive rollouts, so people keep \(\eta\) tiny instead of scaling \(B\) like pretrain.

### 6.4 What *not* to conclude

- “End of pretrain LR ≈ RL LR, therefore LR is irrelevant.” Wrong comparison target. The relevant contrast is **SFT vs RL at the same model**, where Mukherjee still sees dense vs sparse updates.
- “Small LR is only a precision artifact.” FP32 masters still move. Stability fails when you raise \(\eta\) even with FP32 opt state.
- “Therefore raise LR and switch to FP32 weights.” InstructGPT already saw divergence above ~8e-6.

Research that *should* be run (still under-explored):

- SFT at RL LR: does SFT become “sparse-looking” in BF16? Orange’s prediction: yes for visibility; Mukherjee still expects larger *net* SFT movement over a full epoch.
- RL at SFT LR with a hard KL trust region (TROLL-style) instead of tiny \(\eta\).
- Same \(\eta\), vary only clip \(\varepsilon\), KL \(\beta\), group size, and batch.

---

## 7. Adjacent precision problem: train–inference mismatch

This is a *different* BF16 failure mode. Do not merge it with update absorption.

Absorption: small \(\Delta w\) never changes the BF16 weight used in the next forward.  
Mismatch: even with identical weights, trainer kernel and inference engine assign different token logprobs, so PPO/GRPO importance ratios are off-policy.

### 7.1 FP16 as a fix for mismatch

**Qi, Liu, Zhou, Pang, Du, Lee, Lin.** *Defeating the Training-Inference Mismatch via FP16.*  
arXiv:2510.26788 (30 Oct 2025).  
https://arxiv.org/abs/2510.26788  
https://arxiv.org/html/2510.26788  
https://huggingface.co/papers/2510.26788  
Code: https://github.com/sail-sg/Precision-RL  
verl integration commit: https://github.com/verl-project/verl/commit/efc7fa749f433cd39eb47209dcf85bc2c6e1e5b4

Why FP16 helps here: 10 mantissa bits vs BF16’s 7 (~8× tighter relative precision). BF16’s selling point (wide exponent, good for pretrain) is the wrong trade for on-policy RL logprob identity.

Unsloth notes and extra caveats (vLLM cascade attention bugs on older A100 stacks):  
https://docs.unsloth.ai/get-started/reinforcement-learning-rl-guide/fp16-vs-bf16-for-rl

### 7.2 Importance-sampling repairs that keep BF16

**Yu, Zhao, Li, Yang, Jenkins, Zhang, Killian.** *Rethinking Training-Inference Mismatch in LLM Reinforcement Learning.*  
arXiv:2609.32444.  
https://huggingface.co/papers/2609.32444  
https://github.com/kzhao5/CIS-RL

Calibrated importance sampling in log-odds space; tighter caps on high-confidence tokens.

### 7.3 FP8 stacks (throughput, not “make more weights move”)

- FP8-RL: https://arxiv.org/abs/2601.18150  
- verl FP8 docs: https://github.com/verl-project/verl/blob/main/docs/low_precision/fp8.md  
- SkyRL + FlashRL quantized rollouts: https://github.com/NovaSky-AI/SkyRL  
- SkyRL FP8 news writeup: https://blockchain.news/news/skyrl-fp8-reinforcement-learning-efficiency

Requirement shared with sparse sync: **on-policy weight identity** between trainer and rollout (OPWS / bit-identical patches / consistent scales). If you FP8-quantize trainer and rollout independently, you recreate mismatch.

### 7.4 Pretrain BF16 issues (usually out of scope for RL infra)

FlashAttention BF16 softmax symmetry breakage late in pretrain:  
https://arxiv.org/abs/2609.34272

Only relevant if an agent is debugging exploding grads in long pretrain, not post-train RL sparsity.

---

## 8. Implementation playbook for research agents

### 8.1 Default measurement harness (run on every RL job)

Log every N steps:

1. `frac_visible_bf16` — bitwise BF16 change vs previous step  
2. `frac_moved_fp32` — FP32 master change vs previous step  
3. `median |Δw_fp32| / ulp_bf16(w)` — how far below/above the floor  
4. `grad_density` — fraction of nonzero grads (expect ~1)  
5. `top1_energy = σ_1^2 / ||ΔW||_F^2` on a few large matrices  
6. `kl_train_vs_rollout` — mean |logπ_train − logπ_rollout| on the current batch  
7. policy LR, clip fraction, grad norm, entropy

Alerts:

- `frac_visible_bf16` collapsing to 0 while reward is still moving: absorption + FP32 accumulation, expected.
- `kl_train_vs_rollout` rising with sequence length: mismatch, not absorption. Try FP16 or CIS.
- `frac_moved_fp32` also ~0: optimizer not stepping (true freeze, bad LR, or zero advantages).

### 8.2 Recommended numeric policy for LLM RL (2026)

Conservative default that matches published stable recipes:

- AdamW, policy \(\eta \in [1\times 10^{-6}, 3\times 10^{-6}]\)
- FP32 master weights + FP32 optimizer state (**always**)
- BF16 or FP16 compute; if train/rollout KL gap is the failure mode, prefer **FP16 for the RL phase only**
- Do not copy pretrain “BF16-only, no master” tricks into RL
- Grad clip 1.0
- Keep clip \(\varepsilon\) and/or KL \(\beta\) as the *policy-space* step limiter; do not “fix slowness” by jumping to 1e-5

When implementing sparse sync:

- Gate on BF16 visibility, not on FP32 |Δw| > ε
- Payload = indices + new BF16 values
- Bucket by tensor to cut launch overhead (SparseRL-Sync)
- For MoE, expect experts to update every step at tensor level even if elements are 99% sparse

### 8.3 Experiments worth implementing

| ID | Question | Method | Success criterion |
|---|---|---|---|
| E1 | Is invisibility LR×BF16? | sweep \(\eta \in \{1e-6,3e-6,1e-5\}\) at fixed clip; log visible fraction | visibility rises with \(\eta\); instability past ~5e-6 |
| E2 | Does SFT at RL LR look sparse in BF16? | SFT one epoch at 3e-6 vs 2e-5 | tests Orange’s parenthetical |
| E3 | Subnetwork sufficiency | freeze params unchanged after run A; retrain | Mukherjee replication |
| E4 | Rank-1 sufficiency | apply only top singular component of \(\Delta W\) | Cai replication |
| E5 | Sparse sync fidelity | PULSESync vs full broadcast | bit-identical BF16 + matched eval |
| E6 | Trust-region vs tiny LR | TROLL or hard KL at higher \(\eta\) | can \(\eta\) rise without collapse? |
| E7 | Precision vs absorption | same \(\eta\), BF16 vs FP16 weights | FP16 should raise per-step visibility and shrink train/infer KL |

### 8.4 Pitfalls

- Comparing BF16 checkpoints and announcing “RL doesn’t train.” Check FP32 masters.
- Using `|Δw| > 0` in FP32 as the sync mask. You will send ~99% of the model and gain nothing.
- Sending float deltas through several async workers. Use values.
- Treating DPO/SimPO checkpoint sparsity as proof of the same BF16 absorption story. Preference methods can be sparse at checkpoint level for different reasons (no rollout loop).
- Citing the withdrawn Balashov preprint instead of Mukherjee.
- Assuming LoRA is “what RL already does.” Measurements say sparse-and-full-rank.

---

## 9. Concept map (for wiki linking)

```text
TRPO (2015) ──clip proxy──► PPO (2017) ──no critic──► GRPO (2024)
     │                         │
     │ small policy-space step │
     ▼                         ▼
 tiny η (1e-6..3e-6) ──► Adam Δw < |w|/256 ──► BF16 absorption (~99%/step)
     │                                              │
     │                                              ├─ PULSE / SparseRL-Sync
     │                                              └─ “weights look frozen”
     ├─ Mukherjee checkpoint sparsity (70–95% net)
     ├─ Cai rank-1 dominance (~99% gain in σ1)
     └─ Qi FP16 mismatch (different BF16 bug)
```

---

## 10. Bibliography (exhaustive reflinks)

### Primary empirical / systems papers

- Mukherjee, Yuan, Hakkani-Tür, Peng — RL subnetwork sparsity  
  https://arxiv.org/abs/2505.11711  
  https://arxiv.org/html/2505.11711v2  
  https://huggingface.co/papers/2505.11711
- Miahi, Belilovsky — BF16 absorption + PULSE  
  https://arxiv.org/abs/2602.03839  
  https://arxiv.org/html/2602.03839v2  
  https://templarresearch.substack.com/p/introducing-pulseloco-more-than-100x
- Hu et al. — SparseRL-Sync  
  https://arxiv.org/abs/2605.07330  
  https://ar5iv.labs.arxiv.org/html/2605.07330  
  https://huggingface.co/papers/2605.07330
- Cai et al. — rank-1 RL dynamics  
  https://arxiv.org/abs/2510.00553  
  https://www.arxiv.org/pdf/2510.00553
- Qi et al. — FP16 vs BF16 train/infer mismatch  
  https://arxiv.org/abs/2510.26788  
  https://arxiv.org/html/2510.26788  
  https://huggingface.co/papers/2510.26788  
  https://github.com/sail-sg/Precision-RL
- Qiu et al. — FP8-RL stack  
  https://arxiv.org/abs/2601.18150
- Yu / Zhao et al. — calibrated IS for mismatch  
  https://huggingface.co/papers/2609.32444  
  https://github.com/kzhao5/CIS-RL

### Algorithms and trust regions

- TRPO — https://arxiv.org/abs/1502.05477  
  https://github.com/openai/spinningup/blob/master/docs/algorithms/trpo.rst
- PPO — https://arxiv.org/abs/1707.06347
- InstructGPT / RLHF — https://arxiv.org/abs/2203.02155  
  https://arxiv.org/html/2203.02155
- DeepSeekMath / GRPO — https://arxiv.org/abs/2402.03300
- DeepSeek-R1 Nature — https://www.nature.com/articles/s41586-025-09422-z
- Secrets of RLHF I: PPO — https://arxiv.org/abs/2307.04964
- VinePPO — https://arxiv.org/abs/2410.01679
- TROLL — https://arxiv.org/abs/2510.03817  
  https://huggingface.co/papers/2510.03817
- PSPO / soft trust region — https://arxiv.org/html/2509.21282v1
- Beyond uniform token-level trust region — https://arxiv.org/pdf/2606.10968
- LoRA and GRPO stability — https://www.merl.com/publications/docs/TR2026-092.pdf

### Infra, docs, precision engineering

- SkyRL — https://github.com/NovaSky-AI/SkyRL
- verl FP8 docs — https://github.com/verl-project/verl/blob/main/docs/low_precision/fp8.md
- verl FP16 mismatch commit — https://github.com/verl-project/verl/commit/efc7fa749f433cd39eb47209dcf85bc2c6e1e5b4
- Unsloth FP16 vs BF16 for RL — https://docs.unsloth.ai/get-started/reinforcement-learning-rl-guide/fp16-vs-bf16-for-rl
- LLM Internals alignment notes (LR ladder, memory)  
  https://yeasy.gitbook.io/llm_internals/di-er-bu-fen-xun-lian-pian/08_alignment/8.2_rlhf  
  https://yeasy.gitbook.io/llm_internals/di-er-bu-fen-xun-lian-pian/08_alignment/summary
- SFT LR rationale — https://howaiworks.ai/glossary/supervised-fine-tuning
- FlashAttention BF16 late-training grads — https://arxiv.org/abs/2609.34272

### Do not treat as independent evidence

- Balashov 2507.17107 (withdrawn) — https://arxiv.org/abs/2507.17107

### Source discussion

- https://x.com/Orange41324306/status/2104000769121034411
- https://x.com/Orange41324306/status/2104816175901491245
- https://x.com/Orange41324306/status/2104039897359331379
- https://x.com/Orange41324306/status/2104831869976219883
- https://x.com/PandaAshwinee/status/2104834476220227754
- https://x.com/ar0cket1/status/2104859157224722912
- https://x.com/TheSeriousProg/status/2104886207822065940
- https://x.com/NickZhou523786/status/2104853390924906898
- https://x.com/yyht_albert/status/2104840938564800943
- https://x.com/zhu_hanqing666/status/2104858535993766307
- https://x.com/QPHutu/status/2104104158009991591

---

## 11. One-paragraph ingest summary

RL post-training of LLMs produces large behavioral gains from small parameter motion. After a full run, 70–95% of weights are unchanged within ordinary tolerances (Mukherjee). After a single Adam step cast to BF16, ~99% of weights are bitwise unchanged because typical RL LRs (\(1\)–\(3\times 10^{-6}\)) put most updates below \(|w|/256\) (Miahi; SparseRL-Sync). Gradients are dense; the invisibility is a cast. FP32 masters still accumulate. Separately, the useful part of \(\Delta W\) is extremely low-rank (Cai). The small LR is not an accident of BF16: it is inherited from TRPO/PPO trust-region logic plus a non-stationary on-policy objective that diverges if you copy SFT LRs (InstructGPT already diverged above ~8e-6). Implementers should keep FP32 masters, measure BF16 visibility and train/rollout KL separately, sync only compute-visible BF16 values, and treat FP16 as a mismatch fix rather than an absorption fix.
## See Also

- [[architecture-search-methodology]]
- [[yarn-rope-extension]]
- [[no-positional-encoding]]
