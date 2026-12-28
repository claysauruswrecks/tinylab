---
source_url: https://github.com/karpathy/nanochat
ingested: 2026-10-06
sha256: placeholder
sha256: 393ae7b9351dcf08768cd4e789d8d9cf61bd090820778ceee7c55b9aee579e26
---
# Nanochat — Time to GPT-2, Autoresearch, and Related Agentic Training Research

**Primary repo:** Karpathy, nanochat, 2025. https://github.com/karpathy/nanochat  
**Leaderboard:** https://github.com/karpathy/nanochat/blob/master/dev/LEADERBOARD.md  
**README:** https://github.com/karpathy/nanochat/blob/master/README.md  
**Autoresearch:** https://github.com/karpathy/autoresearch  
**Release thread:** https://x.com/karpathy/status/1977755427569111362  
**Discussion:** https://github.com/karpathy/nanochat/discussions/1  
**Cite as:** Karpathy, nanochat, 2025, https://github.com/karpathy/nanochat  

## What the project is

nanochat is Karpathy's minimal full-stack ChatGPT clone: tokenizer, pretraining, midtraining, SFT, optional RL, eval, and a chat UI, in one hackable repo. The research focus that produced the record is the pretraining speedrun, not the chat UI.

**Design constraint:** Depth is the single complexity dial. Width, heads, and many hyperparameters are derived from depth. A change is only leaderboard-eligible if it generalizes across depths so a miniseries can still be swept. Odd depths are avoided because of sizing math.

**Related earlier repo (pretraining only):** https://github.com/karpathy/nanoGPT

## Metric: time to GPT-2

**Primary number:** Wall-clock `total_training_time` on one 8×H100 node until DCLM CORE exceeds the original GPT-2 (1.6B) score of 0.256525. Evaluation, sampling, and logging are excluded.

**Secondary number:** Validation bits per byte (`val_bpb`). Vocabulary-size invariant, lower noise than CORE, but not comparable across dataset changes. Prefer it inside a fixed data distribution.

**CORE:** Centered ensemble from DataComp-LM over ~22 in-context tasks (ARC, MMLU, and related). Paper and code: https://github.com/mlfoundations/dclm. Note the September 2025 baseline-bug fix: CORE v1 and CORE v2 are not directly comparable; nanochat's published threshold 0.256525 is the number used on the leaderboard, so match that definition rather than a later rescaling.

**Historical baseline:** GPT-2, 32 TPU v3, 168 hours, ~$43,000 in 2019. Karpathy's January 2026 post frames the first public beat (3.04 h, ~$73) as roughly a 600× cost drop.

**Cost sketch:** ~$3/GPU-hour implies ~$24/hour for the node, so 1.65 h is about $40, and spot can be lower.

## Leaderboard, what actually moved it

| Run | Date | Time (h) | val_bpb | CORE | What changed | Commit |
|---|---|---|---|---|---|---|
| 0 | 2019 | 168 | — | 0.2565 | OpenAI GPT-2 | — |
| 1 | 2026-01-29 | 3.04 | 0.74833 | 0.2585 | d24 baseline, slightly overtrained | 348fbb3 |
| 2 | 2026-02-02 | 2.91 | 0.74504 | 0.2578 | d26, undertrained, fp8 | a67eba3 |
| 3 | 2026-02-05 | 2.76 | 0.74645 | 0.2602 | total batch 1M tokens | 2c062aa |
| 4 | 2026-03-04 | 2.02 | 0.71854 | 0.2571 | FineWeb-Edu → NVIDIA ClimbMix | 324e69c |
| 5 | 2026-03-09 | 1.80 | 0.71808 | 0.2690 | autoresearch round 1 | 6ed7d1d |
| 6 | 2026-03-14 | 1.65 | 0.71800 | 0.2626 | autoresearch round 2, ratio 8 | a825e63 |

**Largest single jump was data, not architecture:** ClimbMix cut 2.76 h to 2.02 h (~27%). Autoresearch then took 2.02 → 1.80 (~11%) and 1.80 → 1.65.

**Run 4 launch shape (still the template for 5 and 6):**

```bash
OMP_NUM_THREADS=1 torchrun --standalone --nproc_per_node=8 -m scripts.base_train -- \
  --depth=24 \
  --run=d24-climbmix \
  --model-tag=d24-climbmix \
  --sample-every=-1 \
  --save-every=-1 \
  --core-metric-max-per-task=-1 \
  --core-metric-every=999999 \
  --target-param-data-ratio=9.5 \
  --device-batch-size=16 \
  --fp8
```

Run 5 only changed `--target-param-data-ratio=8.7`. Run 6 used `8`. Compute-optimal ratio in this codebase is cited around 10.5 tokens/param; the speedrun deliberately undertrains a deeper model (or, unsuccessfully in round 2, overtrains a shallower d22). Five-run mean on Run 6: CORE 0.262634, 99 minutes each. CORE is noisy (Run 4 max−min spread was 0.016 on seven seeds), so do not ship a record from one seed.

**Qualification rules if an agent is to open a PR:**

- CORE ≥ 0.256525 on 8×H100.
- `total_training_time` strictly below current SOTA.
- Report `val_bpb`.
- Change must be principled across depths, not a one-off overfit, and not gratuitous code bloat.
- Include short hash from `git log -1 --format="%h"`.

## Autoresearch protocol (the part to reimplement)

Public repo: https://github.com/karpathy/autoresearch

**Loop, fixed by design:**

1. Human edits only `program.md` (the research brief).
2. Agent may edit only `train.py` (architecture, optimizer, init, schedule).
3. `prepare.py` is immutable: data, tokenizer, dataloader, eval.
4. Each trial is a hard 5-minute wall-clock train (`uv run train.py`), excluding startup/compile.
5. Score is `val_bpb`. Keep if better, else revert.
6. Log to `results.tsv` (do not commit).
7. ~12 trials/hour, ~100 overnight on one GPU.

**Karpathy's production transfer (not the public 5-minute toy):**

- Private autoresearch on depth 12 for ~2 days, ~650–700 edits.
- ~20 changes improved val loss and were additive.
- They transferred to depth 24 and became Run 5 (2.02 h → 1.80 h).
- Thread: https://x.com/karpathy/status/2031135152349524125
- Commit: https://github.com/karpathy/nanochat/commit/6ed7d1d82cee16c2e26f45d559ad3338447a6c1b
- Round 2 was explicitly told to read modded-nanogpt; that became Run 6.

**Findings from round 1 (implementable, not folklore):**

- Parameterless QK-norm lacked a scaler; attention was too diffuse. Agent added multipliers.
- Value embeddings wanted regularization that was missing.
- Banded attention window was too conservative.
- AdamW betas were wrong relative to the rest of the stack.
- Weight-decay schedule and initialization were under-tuned.

**Round 2 notes from LEADERBOARD.md:** "backout" and "smear" (early fusion of context across tokens, a bigram-style input so the model can focus on higher n-grams sooner). Smear required inference changes; correctness was checked by a unit test of `Engine` vs `GPT.generate()`. He calls smear heavier and bloated, but it paid for itself in wall clock.

**Transfer rule an agent should copy:** Search on a cheap proxy (d12, 5 minutes, `val_bpb`), then confirm the stack of kept diffs on the leaderboard model (d24, CORE, multi-seed) before claiming a record. Do not promote a proxy win that fails the depth transfer.

## Architectural ingredients already in the stack

From the January 2026 writeup and the leaderboard commits, the things that worked out of the box or survived agent search:

- Flash Attention 3, with window size for alternating/banded patterns.
- Muon optimizer (he tried to delete it in favor of AdamW and could not).
- Residual / skip pathways gated by learnable scalars.
- Value embeddings, later with regularization.
- fp8 linear layers via torchao, tensorwise scaling; gates stay higher precision. Flag `--fp8`.
- Larger total batch for larger depth (0.5M tuned for d12; d26 preferred ~1M tokens).
- QK-norm with a learned scale.
- Rotary embeddings, ReLU², zero-init projections — inherited from the modded-nanogpt lineage.
- Target param:data ratio as the duration knob, not a hand-set step count.

**Miniseries post (scaling laws inside this codebase, Chinchilla-style exponent ~0.5, but optimal tokens/param nearer 8 than 20):** https://x.com/karpathy/status/2009037707918626874 and https://github.com/karpathy/nanochat/discussions/420

## Data: ClimbMix / Nemotron-CLIMB

The data swap is the highest-leverage public change.

**Paper:** Nemotron-CLIMB, arXiv:2504.13161, NeurIPS 2025. https://arxiv.org/abs/2504.13161  
**Dataset card:** https://huggingface.co/datasets/nvidia/Nemotron-ClimbMix  
**nanochat packaging:** `BASE_URL` in `nanochat/dataset.py` points at https://huggingface.co/datasets/karpathy/climbmix-400b-shuffle  
**Upgrade note:** Download shards, retrain tokenizer. FineWeb, DCLM, and Olmo were regressions in his trials; ClimbMix was not.  
**Annotated fork for mixture experiments:** https://huggingface.co/datasets/ddudek/nanochat-climbmix-annotated and https://github.com/karpathy/nanochat/discussions/696  
**NVIDIA pointer:** autoresearch+nanochat data path is this work: https://x.com/PavloMolchanov/status/2057888434312839247

**Method, short:** Embed and cluster web data, score clusters with ad and educational-value classifiers, drop low-score groups, mix the rest with weights found by a small proxy model plus a predictor. ClimbMix is the compact ~400B-token mixture. Equal-token budget beats several larger raw dumps in their 1B scaling plot. License on the NVIDIA release is CC BY-NC 4.0 — check before a commercial frontier run.

Shard order is not neutral. Run 4 notes the default order is an unlucky shuffle and still only barely clears CORE. If an agent tunes data, fix the seed and report the spread.

## Prior speedrun lineage: modded-nanogpt

nanochat's leaderboard is explicitly inspired by this repo. Different target, same culture.

**Repo:** https://github.com/KellerJordan/modded-nanogpt  
**Task:** 8×H100, GPT-2-small class, FineWeb val cross-entropy ≤ 3.28 (the llm.c reproduction target).  
**Baseline:** llm.c, 45 minutes, 2024-05-28. https://github.com/karpathy/llm.c  
**By late August 2026:** Public record table had fallen to well under a minute (record 92 at 0.665 minutes on 2026-08-30 in the ai-discovery-data scrape of the README). Survey: https://tecunningham.github.io/ai-discovery-data/algorithms-nanogpt.html

**Techniques that migrated:** Muon, RoPE, QK-norm, ReLU², zero-init projections, pad embeddings, careful batch and schedule.

**Do not conflate the two leaderboards.** modded-nanogpt optimizes a small-model FineWeb CE. nanochat optimizes CORE on a ~GPT-2-XL-capability model with a chat stack and a different dataset. A modded-nanogpt win is a hypothesis generator, which is exactly how round 2 was prompted.

A September 2026 NanoGPT (not nanochat) sparse-embedding record around 40 seconds is a different track again: https://x.com/classiclarryd/status/2104809524121215285 context in prior search. Unbounded embedding tables are outside nanochat's "principled across depths" rule unless the agent can justify them.

## September 2026 RSI chatter: Raven

Not a nanochat leaderboard entry. Useful as a second agent protocol.

**Repo:** https://github.com/EverMind-AI/Raven  
**Site:** https://raven.evermind.ai/  
**Launch post:** https://x.com/LongTermMemoryE/status/2104745468119146913  
**Claim:** 7 rounds, 172 nanochat training runs, zero crashes, `val_bpb` down 5.8% at a fixed 20-minute single-GPU budget. Same harness also ran a dam-break CFD loop and an FEA bisection.  
**Control loop they advertise:** Write → Check → Assemble → Preflight → Install, with rollback on failure. The eval criterion is not editable by the agent.  
**Host plus specialist harnesses** (Research, Code, Design, Oncall) and external agents (Claude Code, Codex) in one task graph.

Treat the 5.8% as a proxy-budget result. It does not move the 1.65 h CORE number until someone repeats the kept diffs at d24 on 8×H100 with multi-seed CORE.

## Implementation checklist for a frontier research agent

1. Pin the metric. Inside a data distribution, optimize `val_bpb`. For a public claim, optimize multi-seed CORE ≥ 0.256525 and wall-clock on 8×H100, excluding eval.
2. Keep the search surface small. One editable file, immutable data/eval, fixed time budget. That is the autoresearch invariant.
3. Search at d12 or smaller for 5–20 minutes. Promote only diffs that still win at d24.
4. Stack, do not replace. Round 1's ~20 changes were additive. Maintain a git branch per kept trial.
5. Data before architecture if the mixture is not already ClimbMix-class.
6. Inherit the known winners before searching: FA3, Muon, scalar-gated residuals, value embeddings + decay, fp8 linears, QK-norm scale, depth-dependent batch, ratio knob. Re-deriving these wastes the budget.
7. If prompting the agent with external inspiration, point it at modded-nanogpt the way round 2 did, and require a unit test when inference changes (smear).
8. Multi-seed the promotion run. CORE moved by 0.016 across seeds on Run 4.
9. Reject changes that only work at one depth or that bloat inference without a wall-clock win.
10. Log every trial: commit, `val_bpb`, wall time, seed, and whether it was kept. `results.tsv` pattern.
11. For RSI harnesses, freeze the grader. Raven's useful constraint is that the agent cannot edit the score.
12. License check before shipping ClimbMix-derived weights (CC BY-NC 4.0 on the NVIDIA release).

## Failure modes

- **Goodharting CORE or a small val set.** Karpathy flagged mild suspicion of ClimbMix; he still merged because the paper's filtering story was coherent and other dumps regressed.
- **Proxy overfit.** A 5-minute d12 win that dies at d24 is not a result.
- **Non-determinism.** One seed is not a record.
- **Dataset-relative `val_bpb`.** Do not compare FineWeb-Edu bpb to ClimbMix bpb.
- **Inference drift.** Smear-class changes need an engine-vs-generate test.
- **Stalled public board.** As of early October 2026 the nanochat table has not moved past 14 March 2026. Absence of a new row is not evidence the search is exhausted; it is evidence nobody has cleared the transfer bar in public.

## Reference list

- nanochat: https://github.com/karpathy/nanochat
- Leaderboard: https://github.com/karpathy/nanochat/blob/master/dev/LEADERBOARD.md
- Run 6 commit: https://github.com/karpathy/nanochat/commit/1b1cc3c599908330bbe620c79e0ad00a87ff07c7
- Run 5 commit: https://github.com/karpathy/nanochat/commit/6ed7d1d82cee16c2e26f45d559ad3338447a6c1b
- Autoresearch: https://github.com/karpathy/autoresearch
- Autoresearch result thread: https://x.com/karpathy/status/2031135152349524125
- ClimbMix switch thread: https://x.com/karpathy/status/2029701092347630069
- First public <<$100 beat: https://x.com/karpathy/status/2017703360393318587
- Miniseries v1: https://x.com/karpathy/status/2009037707918626874
- Nemotron-CLIMB: https://arxiv.org/abs/2504.13161
- ClimbMix data: https://huggingface.co/datasets/nvidia/Nemotron-ClimbMix
- Shuffled packaging: https://huggingface.co/datasets/karpathy/climbmix-400b-shuffle
- DCLM: https://github.com/mlfoundations/dclm
- modded-nanogpt: https://github.com/KellerJordan/modded-nanogpt
- llm.c baseline: https://github.com/karpathy/llm.c
- Raven: https://github.com/EverMind-AI/Raven
- Raven launch: https://x.com/LongTermMemoryE/status/2104745468119146913
- Chinchilla (the scaling-law reference nanochat compares against): Hoffmann et al., arXiv:2203.15556

## See Also

- [[architecture-search-methodology]]
- [[sliding-window-attention]]
- [[banded-swa]]
