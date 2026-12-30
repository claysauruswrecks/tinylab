# Phase 2 Falsification Execution Plan (K18, K14, K24, K23, K17, K31, K33)

> **For Hermes:** Execute per the `falsification-battery` skill — serial SDD, one module at a
> time through build → probe → smoke → full → verdict → register → commit. Master spec:
> `.hermes/plans/hermes_cpu_falsification_plan.md` §6 (line refs below). Anti-bug checklist:
> master plan §9 — run per module before trusting any verdict.

**Goal:** Build, run and verdict the 7 surviving Phase-2 tests (mechanism refinements) at full
scale; register in `run_all.py`; rebuild `summary.json`; research log; commit.

**Architecture:** Each test is a self-contained `falsification/kNN_slug.py` module using
`harness.finish()` (the only exit), externalized thresholds JSON with verdict-neutral keys, and
the shared C harness (`cm/cm_harness.c`) where the spec calls for memory-side arms. Verdicts are
signed-gain rules from the master plan §6, collected by `rebuild_summary.py`.

**Tech Stack:** Python 3 (project `.venv`), torch (12 threads via `setup_threading(12)` before
`import torch`), C harness (`cc -O2`), numpy probes.

---

## Current context (verified 2026-12-29)

- Phase 0 complete (`bdc7c035`): board PASS 3 / KILL 6 / INCONCLUSIVE 1 / baseline 1 / errors 0.
- Phase 1 complete (`16ef5cb4`): PASS 5 (K11, K12, K13, K21, K22) / KILL 2 (K19, K20) / errors 0.
- Full board after rebuild: **PASS 8 / KILL 8 / INCONCLUSIVE 1 / baseline 1 / errors 0** (18 tests).
- Stop rule fired at K4-big (memory-only 1.8904 beats hybrid 2.9220 by 1.0315 bpb):
  **K25, K28, K30, K34 pruned** (Phase-0 research log). K34 already removed from
  `PHASES["Phase 1"]`; **K30 is still in `PHASES["Phase 2"]` — registration leak, fix first.**
- The §7.1 second stop rule ("if K19 is KILL, K25/K30/K34 use the scalar gate") is moot for
  Phase 2 — all three are already pruned.
- Infrastructure ready: `harness.py` (finish/decide/paired_gain/SEEDS/EXIT), `cm_harness.c`
  (organs, CAP/DECAY, dump/load, GROWLOG, NTMAX 13, dual/match2 flags present),
  `quantization.py` (`quantize_nearest`, `quantize_stochastic`, `quantize_error_feedback`,
  `mean_center_keys_for_quantization`), k19 `--save-ckpt` (the only module with it).
- Phase-1 lessons baked into every task below: thresholds JSON with verdict-neutral keys
  (`target_gain`/`kill_gain` style); no verdict literals in module assignment RHS (the editing
  redactor); smoke runs write isolated `results/<name>_smoke.json`; `finish()` is the only exit;
  `run_all.py` strips suite flags from `sys.argv` (fixed in `16ef5cb4`).

## Scope and order (§7.1, K30 pruned)

**K18 → K14 → K24 → K23 → K17 → K31 → K33.** Budget ≈ 7.3 CPU-h full runs
(K18 2.0 · K14 1.5 · K24 0.75 · K23 1.5 · K17 0.75 · K31 0.3 · K33 0.5), plus build/probe/smoke
overhead. C-harness tests (K24, K31) are single-threaded and may run alongside torch tests (§7.3).

## Per-module protocol (applies to Tasks 1–7)

1. Read the master-plan spec section + every referenced source file (plan-verification:
   read source before patching; recompute numeric claims from source formulas).
2. Implement `falsification/kNN_slug.py`: `main()`, module constants `SEEDS`/`TRAIN_BYTES`/
   `TEST_BYTES`, printed `VERDICT:` line, §4.6 JSON fields, `harness.finish()` as only exit.
   Add `falsification/kNN_thresholds.json` with verdict-neutral keys.
3. `py_compile` (ground truth) + scrub scan (no `***` bytes, no verdict literals in RHS).
4. Unit probes for the harness invariants that apply (§9: overlap < 0.01, mixing/causal,
   context alignment, signed gain, matched budgets ±2%, state hygiene) → `ALL_UNIT_OK`.
5. Smoke: `--smoke` → isolated `results/<name>_smoke.json`; verify the verdict path end-to-end.
6. Full run at spec sizes (1 MiB / 3 seeds for neural; full stream for memory tests) →
   canonical `results/<name>.json`.
7. Register in `run_all.py` `TESTS`; run via `run_all.py --only NN`; confirm exit code matches
   the verdict.
8. §9 checklist pass over the JSON before trusting the verdict.
9. Commit module + thresholds + results + `run_all.py` change (frequent commits).

---

### Task 0: Fix the Phase-2 registration leak (K30)

**Objective:** Remove stop-rule-pruned K30 from `PHASES["Phase 2"]` so the runner never
reports it.

**Files:** Modify `falsification/run_all.py` (PHASES, ~L63).

**Steps:**
1. Read `run_all.py` main/selection logic; confirm `--only 30` after removal cannot crash
   (unknown-id path must report, not KeyError).
2. Patch: `"Phase 2": [18, 14, 24, 23, 17, 31, 33]` (drop 30).
3. Verify: `py_compile`; `run_all.py --only 30` behaves (skip/report); `--help` intact.
4. Note for the research log: `PHASES["Phase 3"]` still lists pruned K25/K28 — leave for
   Phase-3 planning (membership may be revisited after Phase-2 verdicts); do not fix here.
5. Commit: `fix: drop stop-rule-pruned K30 from Phase 2 list`.

### Task 1: K18 — J9+V6 split fast weights + shear gate (~2 h CPU)

**Spec:** master plan L420–437. **File:** `falsification/k18_fast_weight_split.py`.

- Built on the **fixed K8 harness** (`k8_rotational_fast_weight.py`: normalised keys, β gate,
  gradients through state, out-of-place updates — §9.16).
- Arms at equal params (±2 %): 2 delta heads / 2 rotation heads / split (1+1) /
  shear-gated `y = g·y_rot + (1−g)·y_delta`, `g = σ(a·(1−κ̂)+b)`,
  `κ̂ = 1 − σ_min/σ_max` of the delta state (SVD every 16 steps, no grad).
  J9's "swap them" dropped (both heads see the same inputs) — record in JSON.
- Data: 1 MiB / 64 KiB, 3 seeds; also a 4×-length run.
- Verdict: J9 gain = best_uniform − split (**PASS ≥ 0.01, KILL < 0.003**);
  V6 gain = min(pure) − gated (**PASS ≥ 0.005, KILL < 0.002**). JSON carries two sub-verdicts;
  exit PASS if either passes, KILL if both kill, else INCONCLUSIVE.
- Reference C10: delta recall 1.000 vs rotation 0.752 at K=64; rotation wins only when the
  true map is a rotation.
- Thresholds: `k18_thresholds.json` = `{j9_target_gain: 0.01, j9_kill_gain: 0.003,
  v6_target_gain: 0.005, v6_kill_gain: 0.002}`.
- Probes: K8 harness asserts; per-arm param counts; 4×-length degradation metric; shear gate
  sanity (κ̂ on a known-rotation vs known-shear state).

### Task 2: K14 — V2 int8 weights + 4-bit error feedback (~1.5 h)

**Spec:** master plan L438–460. **File:** `falsification/k14_int8_error_feedback.py`.
Reuse `quantization.py::quantize_error_feedback` as the reference (read it first; patch only
on a confirmed bug).

- Arms (K4 net, 952,064 params; Adam with fp32 moments in all arms): fp32 master / int8
  nearest rounding (expected to stall — the Q1 "0.502" analogue) / int8 stochastic / int8 + EF
  4-bit residual.
- EF scheme (spec code): scale `s = absmax/127` fixed at init; `z = s·q + delta + r`;
  `q = clamp(round(z/s), ±127)`; `r = clamp(z − s·q, ±s/2)` snapped to the `s/16` grid.
- Data: one online pass over 2 MiB (prequential bpb over the last 20 %) + held-out 64 KiB.
  3 seeds.
- Verdict: `gap = bpb_EF − bpb_fp32` (positive = EF worse; document the sign in the JSON).
  **PASS ≤ 0.02; KILL > 0.05**; INCONCLUSIVE in between.
- Also log: share of codes changing per step (Q1 saw 2–4 %), optimiser + weight bytes per arm.
  Do NOT claim the "2–3× less optimiser memory" part (8-bit moments out of scope).
- Thresholds: `k14_thresholds.json` = `{ef_gap_target: 0.02, ef_gap_kill: 0.05}`.
- Probes: EF round-trip (residual bounded ±s/2, grid step s/16); nearest-round stall repro;
  code-change-share logging.

### Task 3: K24 — J8 phase reservoir as mixer input (~0.75 h, C work)

**Spec:** master plan L461–472. **File:** `falsification/k24_reservoir_mixer_input.py`;
**C code in `cm_harness.c` behind `RESERVOIR=1`.**

- Arms: cm harness at 32 MiB vs the same with a reservoir input.
- Reservoir: 128 oscillators, int8 Z₂₅₆ phases, cos/sin from a 256-entry LUT, ω log-spaced,
  γ ∈ [0.9, 0.999]. Readout: per-bit logistic over [cos φ, sin φ, bias], weights chosen by the
  partial byte (like the mixer), trained online. Readout weights (255 × 257 floats ≈ 262 KB)
  come **out of the table budget** (§9.12 byte accounting).
- Data: full stream, 3 rotations.
- Verdict: **PASS ≥ 0.01; KILL < 0.003.**
- Reference C9 (300 KB, numpy): last byte + phases 3.308 vs last byte only 3.521, but it loses
  to order-2 counts (3.011) — expect a small gain.
- Thresholds: `k24_thresholds.json` = `{res_target_gain: 0.01, res_kill_gain: 0.003}`.
- Probes: LUT cos/sin exactness (int8 Z₂₅₆ → 256-entry table); online readout gradient flow;
  budget accounting assert (tables + readout ≤ 32 MiB); C-vs-numpy spot check.
- Close-out: full `cm_harness.c` diff review before commit (shared file).

### Task 4: K23 — J13 sideways growth (~1.5 h, C work)

**Spec:** master plan L473–482. **File:** `falsification/k23_sideways_growth.py`.
**Depends on K21/K22** growth + tag code (both PASS — reuse the `cm_harness.c` grow/tags paths).

- Hypothesis: shadow-test 16 candidate context shapes, add up to 6 during the stream (each new
  mixer weight zero-initialised) beats the fixed 8-table model by ≥ 0.01 bpb at equal final
  memory.
- Candidates: skips of 1–3 bytes, sparse masks, a word bigram, column position + last byte,
  and similar (16 total).
- Shadow mode: every 1 MiB each candidate runs in a small table and feeds a shadow mixer whose
  output is unused; keep the shape with the largest shadow log-loss gain if > 0.002 bit/byte.
- Control: fixed model with the hindsight-best 6 shapes (separates "right shapes" from
  "growing online").
- Verdict: **PASS ≥ 0.01; KILL < 0.005.**
- **Pitfall (assert!):** zero-init means adding a shape must not change the next prediction —
  assert identical p for the byte right after each addition (§9.15).
- Thresholds: `k23_thresholds.json` = `{grow_target_gain: 0.01, grow_kill_gain: 0.005,
  shadow_min_gain: 0.002}`.
- Probes: zero-init invariant (critical); shadow-gain selection; growth accounting (≤ 6 adds).

### Task 5: K17 — V5+V4 DC centre + spiral codes (~0.75 h)

**Spec:** master plan L494–507. **File:** `falsification/k17_dc_center_spiral_codes.py`.
Reuse `quantization.py::mean_center_keys_for_quantization`.

- (a) DC centre: self-contained 2-layer attention byte model (T = 1,024), arms fp32 / int4 /
  int4-centred KV. K16 (Phase 3) is not built → **train the attention model in-module** (spec:
  "use the attention model trained for K16 if it exists" — it does not; "don't patch
  `tinylab/model`"). Verdict (a): recovered share ≥ 50 % **PASS**; < 10 % **KILL**; int4 loss
  < 0.005 → INCONCLUSIVE (nothing to recover).
- (b) Spiral codes: trained K7/K3 `seq_backbone` state (train a small backbone in-module per
  the K7 pattern), quantised per step: fp / square 3+3 bits / golden-twisted polar / Vogel
  spiral, all 6 bits per pair, after per-channel RMS normalisation. 64-point golden/Vogel
  codebook per complex state pair. Verdict (b): spiral − fp ≤ 0.01 and square − spiral ≥ 0.005
  **PASS**; all codes within 0.005 of each other **KILL**.
- Reference: E2 (2.75× lower attention error); E1 (MSE square 0.113, golden 0.077, Vogel 0.078).
- Thresholds: `k17_thresholds.json` = `{a_recover_target: 0.5, a_recover_kill: 0.1,
  a_min_loss: 0.005, b_spiral_target: 0.01, b_square_gap: 0.005, b_kill_band: 0.005}`.
- Probes: centring removes DC (mean ≈ 0 after); codebook coverage/orthogonality; per-step
  quantisation determinism.

### Task 6: K31 — J3+J11 rescues (optional, ~0.3 h, C flags)

**Spec:** master plan L508–516. **File:** `falsification/k31_dual_rate_match_rescue.py`.

- (a) second, fast rate only in orders 0–2 (`DUAL_ORDERS=0-2`); (b) two match pointers (most
  recent + longest) from **one** match table (`MATCH2_ONE_TABLE=1`). vs plain, at 4 and 32 MiB,
  equal memory.
- `cm_harness.c` already carries dual/match2 flags (Phase-1 diff review) — **verify their
  semantics match the spec** before wiring; extend only if they differ.
- Verdict: **PASS ≥ 0.005 at either size** (§13-K10 go rule); otherwise **KILL** (leave dead).
- Optional per spec — run last; if skipped, record NOT_RUN in the research log.
- Thresholds: `k31_thresholds.json` = `{rescue_target_gain: 0.005}`.
- Probes: flag semantics vs spec; equal-memory accounting.

### Task 7: K33 — post-training spectroscopy (~0.5 h)

**Spec:** master plan L517–527. **File:** `falsification/k33_spectroscopy_replacement.py`.

- Method: for each `nn.Linear` in the K4-big net, fit the best circulant (average along wrapped
  diagonals) plus a rank-16 SVD of the residual; replace greedily, cheapest Δbpb first (measured
  on a validation slice from train), until cumulative Δbpb reaches 0.01. Report the replaced
  share of stored params and test bpb.
- Net: **train the K4-big net in-module** (seed 42; `k4_big` has no `--save-ckpt` and ckpts are
  gitignored) — log the checkpoint sha256 in the JSON.
- Verdict: **PASS** if share ≥ 30 % at test Δbpb ≤ 0.01; **KILL** if share < 10 %; INCONCLUSIVE
  in between.
- Pitfall: rectangular matrices need a block-circulant fit; log which matrices were replaced.
- Context: K9 killed the genome trained from scratch; this is the post-hoc version.
- Thresholds: `k33_thresholds.json` = `{spec_share_target: 0.3, spec_share_kill: 0.1,
  spec_dbpb_cap: 0.01}`.
- Probes: circulant fit correctness (wrapped-diagonal average vs brute force on a small
  matrix); rank-16 residual orthogonality; greedy replacement monotonicity.

### Task 8: Close-out

1. `rebuild_summary.py` → `summary.json` (expect 25 tests: 18 + 7).
2. Research log `wiki/research-logs/2026-12-29-falsification-round2-phase2-results.md` with §8
   front matter (`title`, `created`, `updated`, `type: research-log`, `tags`, `sources`) +
   results table (test, covers, verdict, mean gain ± std, seeds) + flags + the Phase-3 PHASES
   leak note (K25/K28) + coverage-map delta.
3. `index.md` entry + `log.md` entry.
4. §8 consistency check: every verdict in `summary.json` matches the test's own JSON.
5. Final commit: `phase 2 complete: K18-K33 verdicts + close-out`.
6. Porting confirmation runs (4 MiB, 2 seeds, §4.4) are deferred to the porting decision —
   note in the log.

---

## Files likely to change

- `falsification/run_all.py` — Task 0 + per-module `TESTS` entries.
- New modules: `falsification/k18_fast_weight_split.py`, `k14_int8_error_feedback.py`,
  `k24_reservoir_mixer_input.py`, `k23_sideways_growth.py`, `k17_dc_center_spiral_codes.py`,
  `k31_dual_rate_match_rescue.py`, `k33_spectroscopy_replacement.py` (+ 7 thresholds JSONs).
- `falsification/cm/cm_harness.c` — K24 `RESERVOIR=1`, K23 shadow shapes, K31 flag verification
  (full diff review before each commit — shared file).
- `falsification/quantization.py` — read-only reuse; patch only on a confirmed bug.
- `falsification/results/k18..k33*.json` + `summary.json`.
- `wiki/research-logs/2026-12-29-falsification-round2-phase2-results.md`, `wiki/index.md`,
  `wiki/log.md`.

## Tests / validation

- Per module: `py_compile` → probes `ALL_UNIT_OK` → smoke verdict (isolated JSON) → full
  verdict (canonical JSON) → §9 checklist over the JSON → `run_all.py --only NN` exit code
  matches the verdict.
- Close-out: `rebuild_summary.py` consistency check (§8's cross-check script).

## Risks, tradeoffs, open questions

1. **C harness changes (K24/K23/K31):** `cm_harness.c` is shared — full diff review before
   each commit (Phase-1 lesson). K31's dual/match2 flags may already exist; verify semantics.
2. **K17(a) attention model:** K16 is not built; the module trains its own per spec. Note the
   substitution in the JSON (not "the K16 model").
3. **K33 net:** in-module K4-big training (~10–15 min extra inside a 0.5 h budget — tight but
   acceptable; the verdict is share-based on a single net, so 1 seed suffices; log it).
4. **Phase-3 PHASES leak:** pruned K25/K28 still listed — deferred to Phase-3 planning on
   purpose; recorded in the research log.
5. **K31 optional:** run last; if budget runs out, record NOT_RUN (do not register a verdict).
6. **Budget:** ≈ 7.3 CPU-h of full runs + build overhead. Serial SDD; C tests (K24/K31) may
   overlap torch runs (§7.3 permits three C tests concurrently).
