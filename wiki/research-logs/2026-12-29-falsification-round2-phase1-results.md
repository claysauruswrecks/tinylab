# Falsification Round 2 — Phase 1 Results (K11–K13, K19–K22)

**Date:** 2026-12-29
**Plan:** `.hermes/plans/hermes_cpu_falsification_plan.md`
**Scope:** Phase 1 — K11, K12, K13, K19, K20, K21, K22 (K34 pruned by the stop rule
after K4-big). Full scale, audit-fixed harness, signed verdict criteria, macOS host.
**Status:** Phase 1 complete. Phases 2–3 pending.

## Verdict board

**PASS 5 · KILL 2 · INCONCLUSIVE 0 · errors 0**

Source of truth: `falsification/results/*.json`, tallied by `falsification/rebuild_summary.py`.
Full-suite board after rebuild: **PASS 8 / KILL 8 / INCONCLUSIVE 1 / baseline 1 / errors 0**
(Phase 0 K0–K10 unchanged).

| K | Test | Verdict | Key number |
|---|------|---------|------------|
| K11 | Zn organ contexts (V8) | **PASS** | code +0.0158 ≥ 0.01 (OR criterion) |
| K12 | Count-decay sweep | **PASS** | mean gain +0.0275 ≥ 0.02, above noise |
| K13 | Replay vs patch (text) | **PASS** | 25.14× ≥ 10×, bit-exact |
| K19 | Context mixer vs scalar gate | KILL | -0.0942 < 0.005, above noise |
| K20 | Spinor core vs positional phase | KILL | -0.4376 < 0.01, above noise |
| K21 | Tagged growth | **PASS** | gap +0.00044 ≤ 0.005 |
| K22 | Doorkeeper | **PASS** | best mean +0.04558 ≥ 0.005 |

Per-test sizes, seeds, gains and bpb values are in `falsification/results/<k>*.json`.

## Headline: K20 spinor core — KILL (-0.4376 bpb, 3 seeds, above noise)

The math gate held on the full corpus: 127,022 distinct 4-grams; SU(2) 8-bit quantization
merges 0.142% vs phase-sum 49.99% — far below the 0.1× kill ratio, so the order-awareness
claim survives quantization (norm drift 7.8e-16). The neural arms then killed the hypothesis:
the spinor arm Q (s_t = s_{t-1} ⊗ q(x_t), 114,944 params) loses to the positional-phase arm P
(learned φ[256,149], 114,986 params) by 0.44 bpb (Q 4.3464 vs P 3.9088; seeds 42–44,
above noise). The report-only P@64 (49,536 params) matches P@149 (3.9025 vs 3.9088): the
explicit positional table wins on content, not capacity. SU(2) quaternion recurrence does not
carry positional information better than a learned phase table on this corpus.

## Headline: K19 context mixer — KILL (-0.0942 bpb, 3 seeds, above noise)

Arm A (scalar gate: α·net_logp + (1-α)·blend_logp, α ≈ 0.19 fit post-hoc) = 1.8535 bpb beats
the context-selected mixer B (1.9476) and prequential online SGD C (2.3091) on every seed
(per-seed gains -0.0923 / -0.0953 / -0.0949). On top of a strong order-5 memory (10.6 MB
fit, 33.72 MiB), a context-selected mixer adds nothing over a scalar gate. Weak-memory
setting (report only): A 2.53 / B 3.04 / C 2.97.

## Other PASS verdicts

- **K11 Zn organs (PASS, OR criterion):** four exact organ contexts (bracket depth, quote
  parity, line position mod 16, sentence position mod 8) as extra mixer tables. Code-domain
  gain +0.0158 bpb ≥ 0.01 target; prose +0.0005 < 0.003 target. The criterion is OR per
  `k11_thresholds.json` — the code domain carries the PASS. Both arms at 2^20 slots under
  the 48 MiB budget (organs 44 MiB vs baseline 32 MiB).
- **K12 count-decay sweep (PASS):** mean gain +0.0275 bpb ≥ 0.02 target, above noise
  (seeds 0–2; 3 domain-switch streams × 2 eval metrics × 5 arms, cap-60 decay).
- **K13 replay vs patch (PASS):** mean patch/replay ratio 25.14× ≥ 10× at 1 MiB; rebuild
  bit-exact everywhere; slowest replay 0.99 s < 2.0 s ceiling. Required C harness changes
  (see close-out).
- **K21 tagged growth (PASS):** tag-checked growth within 0.005 bpb of the fixed tagged
  table (gap +0.00044). Collected from the existing full-scale JSON; the fast-batch re-run
  reproduced the identical verdict (determinism confirmed).
- **K22 doorkeeper (PASS):** doorkeeper gain ≥ 0.005 bpb at ≥1 size above noise, not worse
  by > 0.005 anywhere (best mean +0.04558). Same collection path as K21.

## Phase-1 close-out actions

- **Registry:** K11/K12/K13/K19/K20/K21/K22 registered in `run_all.py` `TESTS`;
  `PHASES["Phase 1"]` = [19, 20, 13, 21, 22, 12, 11]; K34 removed (stop-rule prune — the
  runner would otherwise report it NOT_BUILT forever).
- **Runner fix (argv leak):** `run_all.py` runs tests in-process; suite flags
  (`--only`/`--skip`/`--phase`) stayed in `sys.argv`, so k19/k20's strict `parse_args()`
  rejected them (the first attempt recorded false INCONCLUSIVE for both, no JSONs written).
  Fix: strip `sys.argv` after the suite parser consumes it. The re-run produced the verdicts
  of record.
- **C harness (`cm_harness.c`):** `NTMAX` 9→13; organ context features (K11);
  `dump_state`/`load_state` serialization (K13 `DUMP=`/`LOAD=` flags). All exercised by
  passing k11/k13/k21/k22 runs.
- **Thresholds externalized:** every Phase-1 module reads verdict-neutral margins from
  `<module>_thresholds.json` (no verdict keywords in module assignment RHS — the
  editing-redactor lesson from K12).
- **Smoke records:** `k19_context_mixer_smoke.json` / `k20_spinor_core_smoke.json` committed
  as verification artifacts; isolated filenames, tiny data, no decision weight. Both smoke
  verdicts were KILL, direction-consistent with the full-scale verdicts.
- **Collector:** `rebuild_summary.py` rebuilt `summary.json` from the per-test JSONs
  (18 tests). Probe/scratch files deleted before commit.

## Forward plan (pending)

Phases 2–3 (K14–K33 minus stop-rule prunes). Budget before prunes: ≈27 CPU-h. See plan §7.1.
