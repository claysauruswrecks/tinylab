# Falsification Round 2 — Phase 0 Results (K0–K10)

**Date:** 2026-12-29
**Plan:** `.hermes/plans/hermes_cpu_falsification_plan.md`
**Scope:** Phase 0 re-runs (K0–K10) under the audit-fixed harness — 3 seeds, signed verdict
criteria, run on the macOS host (not Docker).
**Status:** Phase 0 complete. Forward plan (K11–K34 minus stop-rule prunes) pending.

## Verdict board

**PASS 3 · KILL 6 · INCONCLUSIVE 1 · baseline 1 · errors 0**

Source of truth: `falsification/results/*.json`, tallied by `falsification/rebuild_summary.py`.

| K | Test | Verdict |
|---|------|---------|
| K0 | Memory baseline | *(baseline — no verdict)* |
| K1 | Count-cap decay | KILL |
| K2 | Replay vs patch | KILL |
| K3 | Integer phase | **PASS** |
| K4 | Hybrid — K4-big | KILL (stop rule fired) |
| K5 | Surprise routing | KILL |
| K6 | Kerr channels | **PASS** |
| K7 | Z256 phases | **PASS** |
| K8 | Rotational FWT | INCONCLUSIVE |
| K9 | Spectral genome | KILL |
| K10 | Resonance pruning | KILL |

Per-test sizes, seeds, gaps and bpb values are in `falsification/results/<k>*.json`.

## Headline: K4-big stop rule (plan §7.1)

K4-big = HashNGram order-5 memory on the full 10.4 MB training split + a 1 MiB net
(`falsification/results/k4_big_hybrid.json`, 3 seeds):

- memory_only: **1.8904 bpb**
- net_only: 2.9440 bpb
- hybrid: 2.9220 bpb
- mean_improvement (hybrid − best single): **−1.0315** ≤ 0 → **KILL**

The strong memory already beats the hybrid, so the net adds nothing. Per the plan's stop
rule, **K25, K28, K30 and K34 are skipped** and the memory-only result is written up. A
strong hashed-n-gram memory sees all the text; spending CPU on the net is not justified.

Weak-vs-strong contrast (the real finding): the weak-memory K4 (256 KiB, archived at
`falsification/legacy/k4_hybrid.json`) showed the hybrid *helping* (+0.363 bpb). The
strong-memory K4-big shows it *hurting* (−1.0315). As memory gets stronger, the net
contributes less.

## cm harness faithfulness (plan §8)

`python -m falsification.cm.cm` → **PASS**:

- expected last-10% = 1.7659, got 1.76609 (delta 0.00019 ≤ 0.002 tolerance)
- tables = 32.00 MiB (exact), compiled with Apple clang 17.0.0

The C harness (`falsification/cm/cm_harness.c`) is a faithful copy of the §13 C1 reference.

## Phase 0 close-out actions

- `run_all.py` `TESTS[4]` repointed `k4_hybrid` → `k4_big_hybrid` (the harness-native §11
  operating point that produces the K4 verdict). `k4_hybrid.py` is retained in
  `falsification/` as the library module `k4_big_hybrid` imports from (`HybridModel`,
  `NetOnly`, `create_standard_model`, `train_and_eval`).
- Superseded weak-memory result archived: `results/k4_hybrid.json` → `legacy/k4_hybrid.json`,
  so `results/` keeps exactly one K4 verdict.
- New `falsification/rebuild_summary.py` rebuilds `summary.json` from the per-test verdict
  JSONs. `run_all.py` can only rebuild it by re-running every test (~90 min for K4-big
  alone), which is disproportionate for a status refresh. `summary.json` now reflects the
  true board; it had been stale (6 passed / 5 killed / 0 inconclusive).
- All 11 Phase-0 modules import cleanly; `k4_hybrid.py` is byte-identical to HEAD.

## Forward plan (pending)

Phase 1–3 (K11–K34) minus the stop-rule prunes (K25 / K28 / K30 / K34), plus the
memory-only write-up. See plan §7.1. Budget before prunes: Phase 1 ≈ 6 CPU-h;
Phases 2–3 ≈ 27 CPU-h.