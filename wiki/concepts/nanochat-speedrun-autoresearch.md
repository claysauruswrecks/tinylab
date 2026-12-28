---
title: Nanochat Speedrun and Autoresearch
created: 2026-10-06
updated: 2026-10-06
type: concept
tags: [speedrun, autoresearch, agent-research, training-optimization, depth-dial, proxy-transfer, climbmix, modded-nanogpt]
sources: [raw/articles/nanochat-time-to-gpt2-autoresearch.md]
related: [autoresearch, modded-nanogpt, llm-c, banded-swa, qk-norm, fp8-training, context-language-models, test-time-compute]
state: current
---
---
# Nanochat Speedrun and Autoresearch

Karpathy's nanochat achieves time-to-GPT-2 in 1.65 hours on 8×H100 (vs 168 hours for original GPT-2 on 32 TPU v3), a ~600× cost drop. Autoresearch agents contributed the largest remaining gains after data (ClimbMix) was switched in. The search methodology echoes [[context-language-models]] (model-controlled operations) and the [[banded-swa]] / [[qk-norm]] lineage (small architectural tweaks with large throughput gains).

## What it is

nanochat is Karpathy's minimal full-stack ChatGPT clone: tokenizer, pretraining, midtraining, SFT, optional RL, eval, and chat UI. The research focus is the pretraining speedrun.

**Design constraint:** Depth is the single complexity dial. Width, heads, and many hyperparameters are derived from depth. Changes must generalize across depths. Odd depths avoided due to sizing math.

## Metric: time to GPT-2

**Primary:** Wall-clock `total_training_time` on 8×H100 until DCLM CORE exceeds GPT-2 (1.6B) score of 0.256525. Eval, sampling, logging excluded.

**Secondary:** Validation bits per byte (`val_bpb`). Vocabulary-size invariant, lower noise than CORE, but not comparable across dataset changes.

**CORE:** Centered ensemble from DataComp-LM over ~22 in-context tasks (ARC, MMLU, related). Note: CORE v1 and v2 not directly comparable after September 2025 bug fix.

**Cost:** Original GPT-2: 168 hours, ~$43,000 (2019). Karpathy's 1.65 h record: ~$40 (spot can be lower).

## Leaderboard progression

| Run | Date | Time (h) | CORE | What changed |
|---|---|---|---|---|
| 0 | 2019 | 168 | 0.2565 | OpenAI GPT-2 |
| 1 | 2026-01-29 | 3.04 | 0.2585 | d24 baseline |
| 2 | 2026-02-02 | 2.91 | 0.2578 | d26, undertrained, fp8 |
| 3 | 2026-02-05 | 2.76 | 0.2602 | total batch 1M tokens |
| 4 | 2026-03-04 | 2.02 | 0.2571 | FineWeb-Edu → ClimbMix |
| 5 | 2026-03-09 | 1.80 | 0.2690 | autoresearch round 1 |
| 6 | 2026-03-14 | 1.65 | 0.2626 | autoresearch round 2 |

**Largest jump was data:** ClimbMix cut 2.76→2.02h (~27%). Autoresearch: 2.02→1.80 (~11%), 1.80→1.65.

## Autoresearch protocol

**Loop (fixed by design):**

1. Human edits only `program.md` (research brief).
2. Agent may edit only `train.py` (architecture, optimizer, init, schedule).
3. `prepare.py` is immutable: data, tokenizer, dataloader, eval.
4. Each trial: hard 5-minute wall-clock train, excluding startup/compile.
5. Score is `val_bpb`. Keep if better, else revert.
6. Log to `results.tsv` (do not commit).
7. ~12 trials/hour, ~100 overnight on one GPU.

**Production transfer (private, not public 5-minute toy):**

- Depth 12 for ~2 days, ~650–700 edits.
- ~20 changes improved val loss, all additive.
- Transferred to depth 24 → became Run 5 (2.02h → 1.80h).

**Key findings from round 1:**

|- Parameterless QK-norm lacked scaler; agent added multipliers → see [[qk-norm]]
- Value embeddings wanted missing regularization
- Banded attention window too conservative → see [[banded-swa]]
- AdamW betas wrong relative to stack
- Weight-decay schedule and initialization under-tuned

**Round 2:** "backout" and "smear" (early fusion of context across tokens, bigram-style input). Smear required inference changes; correctness checked by unit test of `Engine` vs `GPT.generate()`.

**Transfer rule:** Search on cheap proxy (d12, 5 min, `val_bpb`), confirm stack of kept diffs on leaderboard model (d24, CORE, multi-seed) before claiming record. Do not promote proxy win that fails depth transfer.

## Architectural ingredients (inherited or survived search)

| Flash Attention 3 with window for alternating/banded patterns → see [[banded-swa]]
| Muon optimizer (tried to delete in favor of AdamW, could not) — Muon is a standard optimizer in this stack
- Residual/skip pathways gated by learnable scalars
- Value embeddings with regularization
- fp8 linear layers via torchao, tensorwise scaling
- Larger total batch for larger depth
- QK-norm with learned scale
- Rotary embeddings, ReLU², zero-init projections
- Target param:data ratio as duration knob

**Scaling laws inside codebase:** Chinchilla-style exponent ~0.5, but optimal tokens/param nearer 8 than 20.

## Data: ClimbMix / Nemotron-CLIMB

**The data swap is the highest-leverage public change.**

**Method:** Embed and cluster web data, score clusters with ad and educational-value classifiers, drop low-score groups, mix with weights found by proxy model + predictor. ClimbMix: compact ~400B-token mixture. Equal-token budget beats several larger raw dumps in 1B scaling plot.

**License:** CC BY-NC 4.0 — check before commercial use.

**Shard order matters:** Default order is an unlucky shuffle and barely clears CORE. Fix seed and report spread when tuning data.

## Prior lineage: modded-nanogpt

**Different target, same culture.** modded-nanogpt optimizes small-model FineWeb CE. nanochat optimizes CORE on ~GPT-2-XL-capability model with chat stack and different dataset.

**Techniques that migrated:** Muon, RoPE, QK-norm, ReLU², zero-init projections, pad embeddings, careful batch and schedule.

**A modded-nanogpt win is a hypothesis generator** — exactly how round 2 was prompted.

## Raven RSI (September 2026)

Not a nanochat leaderboard entry. Useful as a second agent protocol.

**Claim:** 7 rounds, 172 nanochat training runs, zero crashes, `val_bpb` down 5.8% at fixed 20-minute single-GPU budget. Same harness ran dam-break CFD loop and FEA bisection.

**Control loop:** Write → Check → Assemble → Preflight → Install, with rollback on failure. Eval criterion not editable by agent.

**Treat the 5.8% as proxy-budget result.** Does not move 1.65h CORE number until repeated at d24 on 8×H100 with multi-seed CORE.

## Failure modes

- **Goodharting CORE:** Karpathy flagged mild suspicion of ClimbMix
- **Proxy overfit:** 5-minute d12 win that dies at d24 is not a result
- **Non-determinism:** One seed is not a record
- **Dataset-relative `val_bpb`:** Do not compare FineWeb-Edu bpb to ClimbMix bpb
- **Inference drift:** Smear-class changes need engine-vs-generate test
- **Stalled public board:** Absence of new row is not evidence search is exhausted

## Related

- [[compositional-tokenization-supertokens]] — position-count reduction as an alternative throughput lever; same val_bpb accounting (bytes-per-position + bpb cost)
- [[nanoswe-speedrun-swebench]] — nanoswe is a nanochat fork applied to SWE-bench Verified speedrunning ($1000 / 192 B200-h track, 25.5% pass@1)
