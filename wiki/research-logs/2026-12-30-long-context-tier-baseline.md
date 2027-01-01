---
title: "Long-Context Tier Baseline — K4-big at 16k / 128k / 1m"
created: 2027-01-01
updated: 2027-01-01
type: research-log
tags: [falsification, long-context, k4-big, baseline, issue-17, tiers]
sources:
  - falsification/results/k4_big_hybrid__16k.json
  - falsification/results/k4_big_hybrid__128k.json
  - falsification/results/k4_big_hybrid__1m.json
  - falsification/results/k4_big_hybrid.json
  - falsification/results/k19_context_mixer_smoke.json
  - falsification/results/k20_spinor_core_smoke.json
state: current
---

# Long-Context Tier Baseline — K4-big (issue #17)

Baseline run of the K4-big strong-memory hybrid across the long-context tiers
introduced by issue #17. This log records the falsification verdict at each
tier, the measured resource envelope, and the smoke bit-identity check that
proves the #17 changes are additive.

Design plan: `.hermes/plans/2026-12-30_110026-longctx-tier-design.md` (rev 3,
N1–N5 folded in). Implementation branch: `feat/issue-17-longctx-tiers-impl`.

## Setup

- **Hardware:** Apple M4 Max, 16 logical cores, 48 GiB RAM.
- **Threads:** torch 12 (`torch_threads: 12`).
- **Protocol:** `quality_continued_training` — trains **AT** the tier length with
  the smoke recipe and an explicit budget (`windows × EPOCHS` steps). Length-
  extrapolation mode is **deferred**: it needs smoke checkpoints, which K4-big
  does not save (slice 3c recorded the decision).
- **Corpus:** `gutenberg_inbook`, `corpus_sha256 087414f9a611f785…`,
  book_ids [100, 2600, 2701, 1342]. Train bytes 1,048,576 (1 MiB) for every tier.
- **Seeds:** 42, 43, 44. `n_eval: 4`.
- **git_commit:** `4e1ca615` (branch head at run time).
- **Runner:** `uv run python -u falsification/k4_big_hybrid.py --tier 16k,128k,1m`,
  logged to file. The multi-tier ladder spawns one child per tier; a dead child
  is recorded, not fatal.

### Tier geometry (plan §2.4 rule 6)

| Tier | seq_len | training windows | optimizer steps | train tokens | test bytes | overlap32 |
|------|---------|------------------|-----------------|--------------|------------|-----------|
| 16k  | 16,384    | 63 | 756 | 12,386,304 | 65,537  | 0.0027 |
| 128k | 131,072   | 7  | 84  | 11,010,048 | 524,289 | 0.0006 |
| 1m   | 1,048,576 | 0  | 0   | 0          | —       | —       |

Windows = `(train_bytes − 1) // seq_len`. At 1m the declared 1 MiB train budget
yields **0** windows, so the quality protocol cannot train at that tier.

## Results

| Tier | memory-only bpb | mean net bpb | mean hybrid bpb | mean improvement | verdict |
|------|-----------------|--------------|-----------------|------------------|---------|
| 16k  | 2.3334 | 3.1250 | 3.2054 | **−0.8720** | KILL |
| 128k | 2.7109 | 4.7814 | 4.6967 | **−1.9858** | KILL |
| 1m   | —      | —      | —      | —           | INCONCLUSIVE (0-window guard) |

**Production verdict (16k + 128k): KILL.** The combine rule is "KILL if either
tier KILLs, PASS only if both PASS, else INCONCLUSIVE." The 1m tier is reported
separately as a bonus and does not change the production verdict.

The hybrid does **not** beat the best single (memory-only) at any tier — the
expected falsification outcome, consistent with the smoke KILL.

### Per-seed (16k)

| Seed | net bpb | hybrid bpb | best single | improvement |
|------|---------|------------|-------------|-------------|
| 42 | 3.0837 | 3.2089 | 2.3334 | −0.8755 |
| 43 | 3.1193 | 3.2272 | 2.3334 | −0.8938 |
| 44 | 3.1721 | 3.1802 | 2.3334 | −0.8468 |

### Per-seed (128k)

| Seed | net bpb | hybrid bpb | best single | improvement |
|------|---------|------------|-------------|-------------|
| 42 | 4.8460 | 4.7092 | 2.7109 | −1.9983 |
| 43 | 4.7702 | 4.7011 | 2.7109 | −1.9902 |
| 44 | 4.7281 | 4.6799 | 2.7109 | −1.9690 |

## Resource envelope (measured baseline, §2.6 rule 4)

| Tier | peak RSS | elapsed | tier_status | finish() exit |
|------|----------|---------|-------------|---------------|
| 16k  | 2317 MiB | 285.5 s | ok | 1 (KILL) |
| 128k | 7377 MiB | 488.1 s | ok | 1 (KILL) |
| 1m   | 306 MiB  | 0.0 s   | untrained (guard) | 3 (INCONCLUSIVE) |

`finish() exit` is the SystemExit code the child raised: 1 = KILL, 3 =
INCONCLUSIVE/untrained. The `run_all` worker catches it, so every child's
**process** exit code is 0 and the verdict is read from the written JSON, not
from the exit code (plan §2.6 rule 5).

These measured values are the reference for any future `--time-budget-s` /
`--rss-limit-bytes` defaults. Note: those CLI flags do **not** exist yet — the
current `k4_big_hybrid.py` exposes only `--tier`; the tiers finished naturally
without an explicit cap. Adding capped-run flags is a possible follow-up (it
would also bound the `run_phase_in_child` default of `timeout_s=None`).

## Smoke bit-identity (before/after)

The #17 changes are **additive**: each falsification script whitelists its tiers
and the ladder child sets `FALSIFICATION_TIER` per phase, so the smoke path never
executes tier code. To prove it, the smoke tier was re-run at the merge-base
(`8504a4d6`) and at this branch (`68e99316`) and the result files compared
field-by-field.

| Test | metric | before — merge-base `8504a4d6` | after — branch `68e99316` | identity |
|------|--------|-------------------------------|---------------------------|----------|
| K4-big | `mean_improvement` | −1.0315389989544055 · KILL | −1.0315389989544055 · KILL | bit-identical |
| K19 context-mixer | `mean_net_bpb` | 2.9303584835106435 · KILL | 2.9303584835106435 · KILL | bit-identical |
| K20 spinor-core | `mean_bpb_Q` | 4.5412 · INCONCLUSIVE | 4.5412 · INCONCLUSIVE | bit-identical |

Field-level check (all fields except timing / provenance stamp):

- **K4-big** — every verdict field bit-identical (`mean_improvement`,
  `mean_net_bpb`, `mean_hybrid_bpb`, `memory_only_bpb`, `overlap_fraction`
  0.0021, `corpus_sha256`, and per-seed improvement / net / hybrid / gate α for
  seeds 42/43/44). It also matches the committed `e0f6a38` baseline, so the
  three-way identity merge-base == branch == committed holds.
- **K19** — `mean_net_bpb`, `mean_bpb_A`, `mean_gate_alpha`, `verdict`,
  `overlap_fraction` and `corpus_sha256` bit-identical. `mean_bpb_B` /
  `mean_bpb_C` and `mean_gain` drift by ≤5e-8: float accumulation noise, since
  the #17 diff to `k19_context_mixer.py` is a pure tier guard that never runs at
  smoke and does not touch the arm math.
- **K20** — all verdict fields bit-identical (`mean_bpb_Q` / `P149` / `P64`,
  `mean_gain`, `verdict`, `floor`); only the two `arm_train_s` timing leaves
  differ.

**Why the committed K19/K20 baselines moved.** The committed `95d98f5a` baselines
(K19 net 3.2543 · KILL, K20 bpb_Q 4.5058 · gain −0.0636 · KILL) predate
`d0b19589` (the issue-#7 in-book split) and the floor gate added after it. Under
the current protocol K19 scores net 2.9304 · KILL and K20 scores bpb_Q 4.5412 ·
gain +0.0496 · INCONCLUSIVE (floor 3.5481, needs ≥ 0.3). The merge-base runs
reproduce the branch numbers exactly, so this drift is **master-side, not #17**.
This PR re-baselines `k19_context_mixer_smoke.json` and
`k20_spinor_core_smoke.json` to the current numbers; `k4_big_hybrid.json` is left
as committed, because its verdict math is already current and a re-run would only
re-stamp timing / provenance.

## Notes and caveats

- **1m tier** correctly refuses to fabricate a quality number: 0 training
  windows at seq_len 1,048,576 for the declared 1 MiB train budget (plan §2.4
  rule 6 guard). It is recorded `INCONCLUSIVE` / `tier_status: untrained`, not a
  verdict.
- **Length-extrapolation deferred** — training at smoke length and evaluating at
  tier length needs smoke checkpoints, which K4-big does not save.
- **128k stop rule** triggered (`stop_rule_triggered: true`).
- **Decode quality** stays INCONCLUSIVE until issue #18 merges (default-path
  decode timing is recorded as baseline stamped with the `infer.py` blob SHA,
  per N5).
- **Pre-existing master breakage** (38 SSD/LoGo failures + 1 collection error
  from `3ba9ba8b`) is unrelated to #17 and out of scope; the falsification
  blast radius is green (135 tests).

## Reproduce

```bash
uv run python -u falsification/k4_big_hybrid.py --tier 16k,128k,1m
```

Writes `falsification/results/k4_big_hybrid__{16k,128k,1m}.json`. The smoke
tier (`--tier smoke`) writes the tracked `k4_big_hybrid.json` and must stay
bit-identical.